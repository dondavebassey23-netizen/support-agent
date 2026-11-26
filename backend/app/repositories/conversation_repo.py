# uuid is the type of ids
import uuid

# select builds database queries
from sqlalchemy import func, select

# Session is the type of the database session
from sqlalchemy.orm import Session

# the table models
from app.models.conversation import Conversation
from app.models.message import Message

# datetime tools for "messages in the last hour" checks
from datetime import datetime, timedelta, timezone

# find the conversation for this customer, or create it
def get_or_create_conversation(
    db: Session, business_id: uuid.UUID, customer_phone: str, customer_name: str | None
) -> Conversation:
    # look for an existing conversation
    conversation = db.scalar(
        select(Conversation).where(
            Conversation.business_id == business_id,
            Conversation.customer_phone == customer_phone,
        )
    )
    # create one if this is a new customer
    if conversation is None:
        conversation = Conversation(
            business_id=business_id,
            customer_phone=customer_phone,
            customer_name=customer_name,
        )
        # stage it and send it to the database so it gets an id
        db.add(conversation)
        db.flush()
    # keep the customer's name up to date
    elif customer_name and conversation.customer_name != customer_name:
        conversation.customer_name = customer_name
    # return the conversation
    return conversation


# check whether we already saved this WhatsApp message
def message_exists(db: Session, wa_message_id: str) -> bool:
    # look for a message with this WhatsApp id
    found = db.scalar(select(Message.id).where(Message.wa_message_id == wa_message_id))
    # True if one was found
    return found is not None


# add a message to a conversation (the caller commits)
def add_message(
    db: Session, conversation: Conversation, role: str, body: str, wa_message_id: str | None
) -> Message:
    # build the message
    message = Message(
        conversation_id=conversation.id,
        role=role,
        body=body,
        wa_message_id=wa_message_id,
    )
    # stage it for saving
    db.add(message)
    # mark the conversation as just active
    conversation.last_message_at = func.now()
    # return the message
    return message

# get the latest messages of a conversation, oldest first
def list_recent_messages(db: Session, conversation_id: uuid.UUID, limit: int) -> list[Message]:
    # newest first, limited to the last few
    stmt = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    # flip them so the oldest comes first
    return list(reversed(list(db.scalars(stmt))))


# count how many messages the customer sent recently (cost protection)
def count_recent_customer_messages(db: Session, conversation_id: uuid.UUID, hours: int) -> int:
    # the start of the time window
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    # count customer messages after that time
    stmt = select(func.count(Message.id)).where(
        Message.conversation_id == conversation_id,
        Message.role == "customer",
        Message.created_at > since,
    )
    # return the number (0 if none)
    return db.scalar(stmt) or 0


# check whether the customer sent something after a given time
def has_customer_message_since(db: Session, conversation_id: uuid.UUID, since: datetime) -> bool:
    # look for any customer message newer than that time
    stmt = (
        select(Message.id)
        .where(
            Message.conversation_id == conversation_id,
            Message.role == "customer",
            Message.created_at > since,
        )
        .limit(1)
    )
    # True if one was found
    return db.scalar(stmt) is not None