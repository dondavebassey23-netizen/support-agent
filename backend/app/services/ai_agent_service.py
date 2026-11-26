# dataclass makes a small result container
from dataclasses import dataclass

# lru_cache lets us create the Claude client only once
from functools import lru_cache

# logging records problems without printing customer messages
import logging

# the official Claude SDK
import anthropic

# Session is the type of the database session
from sqlalchemy.orm import Session

# prompt helpers and the escalation tool
from app.ai.prompt_builder import build_messages, build_system_prompt
from app.ai.tools import ESCALATE_TOOL

# settings
from app.core.config import settings

# the table models
from app.models.business import Business
from app.models.message import Message

# database functions for the business data
from app.repositories import delivery_zone_repo, faq_repo, product_repo

# logger for this file
logger = logging.getLogger(__name__)

# WhatsApp text messages are at most 4096 characters
MAX_REPLY_LENGTH = 4096

# used if Claude escalates but forgets to write a message
FALLBACK_HANDOFF = "Let me connect you with the owner. They will reply to you soon."


# the answer we get back from this service
@dataclass
class ReplyResult:
    # the text to send to the customer
    text: str
    # True if the owner should take over
    escalate: bool


# create the Claude client once and reuse it
@lru_cache
def _client() -> anthropic.Anthropic:
    # 30 second timeout, retry twice on temporary errors
    return anthropic.Anthropic(api_key=settings.anthropic_api_key, timeout=30.0, max_retries=2)


# ask Claude for the next reply; returns None if no reply should be sent
def generate_reply(db: Session, business: Business, history: list[Message]) -> ReplyResult | None:
    # no API key means we cannot call Claude
    if not settings.anthropic_api_key:
        logger.error("ANTHROPIC_API_KEY is not set")
        return None
    # load the business data Claude may use (capped to keep prompts small)
    products = product_repo.list_products(db, business.id, 100, 0)
    faqs = faq_repo.list_faqs(db, business.id, 50, 0)
    zones = delivery_zone_repo.list_zones(db, business.id, 50, 0)
    # build the system prompt and the message list
    system_prompt = build_system_prompt(business, products, faqs, zones)
    messages = build_messages(history)
    # Claude must be answering a customer message
    if not messages or messages[-1]["role"] != "user":
        return None
    try:
        # call Claude with the escalation tool available
        response = _client().messages.create(
            model=settings.anthropic_model,
            max_tokens=600,
            system=system_prompt,
            messages=messages,
            tools=[ESCALATE_TOOL],
        )
    except anthropic.APIError as error:
        # log only the error type, never the customer text
        logger.error("Claude call failed: %s", type(error).__name__)
        return None
    # join all text parts of the answer
    text = "".join(block.text for block in response.content if block.type == "text").strip()
    # did Claude ask to hand over to the owner?
    escalate = any(
        block.type == "tool_use" and block.name == "escalate_to_owner"
        for block in response.content
    )
    # make sure a handoff always tells the customer something
    if escalate and not text:
        text = FALLBACK_HANDOFF
    # nothing to send
    if not text:
        return None
    # return the capped text and the handoff flag
    return ReplyResult(text=text[:MAX_REPLY_LENGTH], escalate=escalate)