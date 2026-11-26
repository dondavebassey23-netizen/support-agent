# hmac compares secrets safely
import hmac

# FastAPI tools
from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Query, Request, status

# PlainTextResponse returns the challenge as plain text
from fastapi.responses import PlainTextResponse

# ValidationError is raised when the body does not match the schema
from pydantic import ValidationError

# Session is the type of the database session
from sqlalchemy.orm import Session

# settings and database dependency
from app.core.config import settings
from app.db.session import get_db

# payload schema and business logic
from app.schemas.whatsapp import WaWebhook
from app.services import conversation_service, reply_service
from app.services.whatsapp_service import verify_signature

# group these routes under /webhooks
router = APIRouter(prefix="/webhooks", tags=["webhooks"])

# reject bodies larger than 1 MB
MAX_BODY_BYTES = 1_000_000


# dependency that reads the raw body and rejects it unless Meta's signature is valid
async def verified_body(
    request: Request,
    # the signature header Meta adds to every webhook call
    signature: str | None = Header(default=None, alias="X-Hub-Signature-256"),
) -> bytes:
    # reject oversized requests early using the declared length
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > MAX_BODY_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Too large")
    # read the raw body (the signature is computed over these exact bytes)
    body = await request.body()
    # reject bodies that turned out larger than the limit
    if len(body) > MAX_BODY_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Too large")
    # reject anything whose signature does not match
    if not verify_signature(body, signature, settings.whatsapp_app_secret):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid signature")
    # return the verified body
    return body


# Meta calls this once to check that the URL is ours
@router.get("/whatsapp")
def verify_webhook(
    # should be "subscribe"
    mode: str | None = Query(default=None, alias="hub.mode"),
    # the token you set in the Meta dashboard
    token: str | None = Query(default=None, alias="hub.verify_token"),
    # the code we must send back
    challenge: str | None = Query(default=None, alias="hub.challenge"),
):
    # fail closed if no verify token is configured on the server
    if not settings.whatsapp_verify_token or mode != "subscribe" or not token or not challenge:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    # compare the tokens in constant time
    if not hmac.compare_digest(token.encode(), settings.whatsapp_verify_token.encode()):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    # send the challenge back so Meta accepts the webhook
    return PlainTextResponse(challenge)


# Meta calls this for every incoming message and status update
@router.post("/whatsapp")
def receive_webhook(
    # lets us run the AI reply after the response has been sent
    background_tasks: BackgroundTasks,
    # the raw body, already signature-checked
    body: bytes = Depends(verified_body),
    db: Session = Depends(get_db),
):
    try:
        # parse the body into our schema
        payload = WaWebhook.model_validate_json(body)
    except ValidationError:
        # a signed body that we cannot read
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Bad payload")
    # save the messages and find which conversations need an answer
    conversation_ids = conversation_service.process_webhook_payload(db, payload)
    # schedule one reply task per conversation
    for conversation_id in conversation_ids:
        background_tasks.add_task(reply_service.reply_to_conversation, conversation_id)
    # reply quickly so Meta does not retry
    return {"status": "received"}