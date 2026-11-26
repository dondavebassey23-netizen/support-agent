# hashlib and hmac do the signature maths
import hashlib
import hmac

# httpx sends the HTTP request to WhatsApp
import httpx

# our settings
from app.core.config import settings

# WhatsApp text messages are at most 4096 characters
MAX_TEXT_LENGTH = 4096


# check that a webhook request really came from Meta
def verify_signature(body: bytes, header: str | None, app_secret: str) -> bool:
    # fail closed: no secret configured, or no usable header, means reject
    if not app_secret or not header or not header.startswith("sha256="):
        return False
    # compute the signature we expect from the raw body and our app secret
    expected = hmac.new(app_secret.encode(), body, hashlib.sha256).hexdigest()
    # take the hex part of the header Meta sent
    received = header.removeprefix("sha256=")
    # compare in constant time (as bytes so odd characters cannot crash it)
    return hmac.compare_digest(expected.encode(), received.encode())


# send a text message to a customer; returns WhatsApp's message id (None in dry-run mode)
def send_text(phone_number_id: str, to: str, body: str) -> str | None:
    # dry-run mode skips the real send so you can test without Meta
    if settings.whatsapp_dry_run:
        return None
    # the Graph API address for sending from this business number
    url = f"https://graph.facebook.com/{settings.whatsapp_graph_version}/{phone_number_id}/messages"
    # the access token goes in a header, never in the URL
    headers = {"Authorization": f"Bearer {settings.whatsapp_access_token}"}
    # the message in the format WhatsApp expects
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": body[:MAX_TEXT_LENGTH]},
    }
    # send it, giving up after 15 seconds
    response = httpx.post(url, headers=headers, json=payload, timeout=15.0)
    # raise an error for any 4xx or 5xx answer
    response.raise_for_status()
    # read the message id WhatsApp gives back
    messages = response.json().get("messages") or []
    # return it (or None if missing)
    return messages[0].get("id") if messages else None