# logging records problems without printing customer messages
import logging

# uuid is the type of ids
import uuid

# IntegrityError is raised when a unique rule is broken
from sqlalchemy.exc import IntegrityError

# Session is the type of the database session
from sqlalchemy.orm import Session

# database functions and the payload schema
from app.repositories import business_repo, conversation_repo
from app.schemas.whatsapp import WaMessage, WaWebhook

# logger for this file
logger = logging.getLogger(__name__)

# WhatsApp text messages are at most 4096 characters
MAX_BODY_LENGTH = 4096


# turn a WhatsApp message into plain text we can store
def extract_text(message: WaMessage) -> str:
    # normal text messages carry their text
    if message.type == "text" and message.text is not None:
        # cut it to the maximum length
        return message.text.body[:MAX_BODY_LENGTH]
    # other types (image, audio, ...) are stored as a placeholder for now
    return f"[{message.type} message]"


# save every incoming message; returns the ids of conversations that got new customer messages
def process_webhook_payload(db: Session, payload: WaWebhook) -> list[uuid.UUID]:
    # a dict keeps the order and removes duplicates
    conversation_ids: dict[uuid.UUID, None] = {}
    # walk through every entry and change
    for entry in payload.entry:
        for change in entry.changes:
            # skip events without data or without messages (delivery status updates)
            if change.value is None or not change.value.messages:
                continue
            value = change.value
            # find which business received these messages
            business = business_repo.get_business_by_phone_number_id(
                db, value.metadata.phone_number_id
            )
            # ignore numbers that no business has registered
            if business is None:
                logger.warning("webhook for unknown phone_number_id")
                continue
            # map each customer's wa_id to their profile name
            names = {c.wa_id: (c.profile.name if c.profile else None) for c in value.contacts}
            # save each message
            for message in value.messages:
                try:
                    # skip messages Meta delivered twice
                    if conversation_repo.message_exists(db, message.id):
                        continue
                    # customer numbers are stored in +countrycode format
                    customer_phone = "+" + message.from_
                    # find or create the conversation
                    conversation = conversation_repo.get_or_create_conversation(
                        db, business.id, customer_phone, names.get(message.from_)
                    )
                    # remember the id before the commit expires the object
                    conversation_id = conversation.id
                    # save the message
                    conversation_repo.add_message(
                        db, conversation, "customer", extract_text(message), message.id
                    )
                    # write everything for this message in one transaction
                    db.commit()
                    # this conversation needs a reply
                    conversation_ids[conversation_id] = None
                except IntegrityError:
                    # a parallel request saved the same data first, so undo and move on
                    db.rollback()
    # return the conversations to answer
    return list(conversation_ids)