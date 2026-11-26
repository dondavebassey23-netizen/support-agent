# logging records problems without printing customer messages
import logging

# threading protects the "in progress" set
import threading

# uuid is the type of ids
import uuid

# httpx errors happen when WhatsApp rejects or does not answer
import httpx

# select and func build database queries
from sqlalchemy import func, select

# Session is the type of the database session
from sqlalchemy.orm import Session

# settings and the session factory
from app.core.config import settings
from app.db.session import SessionLocal

# the table models
from app.models.business import Business
from app.models.conversation import Conversation

# database functions and services
from app.repositories import conversation_repo
from app.services import ai_agent_service, whatsapp_service

# logger for this file
logger = logging.getLogger(__name__)

# at most this many reply rounds per run (a round repeats if the customer wrote again meanwhile)
MAX_ROUNDS = 3

# conversations being answered right now (stops two tasks replying to the same chat)
_in_progress: set[uuid.UUID] = set()
# lock that protects the set above
_in_progress_lock = threading.Lock()


# mark a conversation as busy; returns False if it already is
def _claim(conversation_id: uuid.UUID) -> bool:
    # only one thread changes the set at a time
    with _in_progress_lock:
        # someone else is already answering this chat
        if conversation_id in _in_progress:
            return False
        # mark it busy
        _in_progress.add(conversation_id)
        return True


# mark a conversation as free again
def _release(conversation_id: uuid.UUID) -> None:
    # only one thread changes the set at a time
    with _in_progress_lock:
        _in_progress.discard(conversation_id)


# answer the latest customer message once; returns True if the customer wrote again meanwhile
def _reply_once(db: Session, conversation_id: uuid.UUID) -> bool:
    # note the time before reading anything
    started_at = db.scalar(select(func.clock_timestamp()))
    # load the conversation
    conversation = db.get(Conversation, conversation_id)
    # only the bot answers; "human" means the owner took over
    if conversation is None or conversation.status != "bot":
        return False
    # load the business and make sure the bot is switched on and linked to a WhatsApp number
    business = db.get(Business, conversation.business_id)
    if business is None or not business.bot_enabled or not business.whatsapp_phone_number_id:
        return False
    # read the recent history; there must be an unanswered customer message at the end
    history = conversation_repo.list_recent_messages(db, conversation.id, settings.bot_history_messages)
    if not history or history[-1].role != "customer":
        return False
    # stop answering a customer who floods the chat (protects your Claude bill)
    recent = conversation_repo.count_recent_customer_messages(db, conversation.id, hours=1)
    if recent > settings.bot_max_customer_messages_per_hour:
        logger.warning("customer over the hourly message limit")
        return False
    # ask Claude for the reply
    result = ai_agent_service.generate_reply(db, business, history)
    if result is None:
        return False
    # a handoff switches the chat to the owner even if sending fails
    if result.escalate:
        conversation.status = "human"
    try:
        # send the reply (the customer number is stored with +, WhatsApp wants digits only)
        wa_message_id = whatsapp_service.send_text(
            business.whatsapp_phone_number_id,
            conversation.customer_phone.lstrip("+"),
            result.text,
        )
    except httpx.HTTPError as error:
        # log only the error type, then keep the handoff flag if there was one
        logger.error("WhatsApp send failed: %s", type(error).__name__)
        db.commit()
        return False
    # save what we sent
    conversation_repo.add_message(db, conversation, "bot", result.text, wa_message_id)
    # write everything in one transaction
    db.commit()
    # go again only if the bot is still in charge and the customer wrote while we were busy
    return conversation.status == "bot" and conversation_repo.has_customer_message_since(
        db, conversation_id, started_at
    )


# entry point run in the background after the webhook answered Meta
def reply_to_conversation(conversation_id: uuid.UUID) -> None:
    # skip if another task is already answering this chat (it will pick up new messages)
    if not _claim(conversation_id):
        return
    try:
        # the request session is closed by now, so this task opens its own
        with SessionLocal() as db:
            # repeat while the customer keeps writing, up to the round limit
            for _ in range(MAX_ROUNDS):
                if not _reply_once(db, conversation_id):
                    break
    except Exception:
        # a background crash must never take the server down
        logger.exception("reply task failed")
    finally:
        # always free the conversation
        _release(conversation_id)