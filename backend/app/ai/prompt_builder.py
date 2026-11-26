# Decimal is the exact number type for money
from decimal import Decimal

# Path finds the prompt file next to this code
from pathlib import Path

# the fixed rules, loaded once when the app starts
BASE_PROMPT = (Path(__file__).parent / "prompts" / "system_prompt.md").read_text(encoding="utf-8")

# readable names for the language codes saved on a business
LANGUAGE_NAMES = {
    "en": "English",
    "pcm": "Nigerian Pidgin",
    "yo": "Yoruba",
    "ha": "Hausa",
    "ig": "Igbo",
}


# turn 15000.00 into ₦15,000 and 1500.50 into ₦1,500.50
def format_naira(amount: Decimal) -> str:
    # format with commas and 2 decimals, then drop ".00" for whole amounts
    return "₦" + f"{amount:,.2f}".removesuffix(".00")


# remove angle brackets so owner text cannot fake the data tags
def _clean(text: str | None) -> str:
    # empty text becomes an empty string
    if not text:
        return ""
    # strip the brackets and surrounding spaces
    return text.replace("<", "").replace(">", "").strip()


# build the full system prompt for one business
def build_system_prompt(business, products, faqs, zones) -> str:
    # look up the readable default language
    language = LANGUAGE_NAMES.get(business.default_language, "English")
    # start the data block with the business basics
    lines = [
        "<business_data>",
        f"Business name: {_clean(business.name)}",
        f"Default language: {language}",
        "",
        "Products:",
    ]
    # list every product with price and stock
    if products:
        for product in products:
            # say clearly when something is unavailable
            stock = "in stock" if product.in_stock else "OUT OF STOCK"
            # add the description only if there is one
            description = f" | {_clean(product.description)}" if product.description else ""
            lines.append(f"- {_clean(product.name)} | {format_naira(product.price)} | {stock}{description}")
    else:
        lines.append("- (none added yet)")
    # list the delivery areas and fees
    lines += ["", "Delivery areas and fees:"]
    if zones:
        for zone in zones:
            # a fee of 0 means free delivery
            fee = "free" if zone.fee == 0 else format_naira(zone.fee)
            lines.append(f"- {_clean(zone.area)}: {fee}")
    else:
        lines.append("- (none added yet)")
    # list the questions and answers the owner wrote
    lines += ["", "FAQs:"]
    if faqs:
        for faq in faqs:
            lines.append(f"Q: {_clean(faq.question)}")
            lines.append(f"A: {_clean(faq.answer)}")
    else:
        lines.append("- (none added yet)")
    # close the data block
    lines.append("</business_data>")
    # rules first, data after
    return BASE_PROMPT + "\n\n" + "\n".join(lines)


# turn saved messages into the list format the Claude API expects
def build_messages(history) -> list[dict]:
    # the result list
    merged: list[dict] = []
    for message in history:
        # customers are "user"; the bot and the owner are "assistant"
        role = "user" if message.role == "customer" else "assistant"
        # the API needs alternating roles, so join back-to-back messages from the same side
        if merged and merged[-1]["role"] == role:
            merged[-1]["content"] += "\n" + message.body
        else:
            merged.append({"role": role, "content": message.body})
    # the conversation must start with a customer message
    while merged and merged[0]["role"] != "user":
        merged.pop(0)
    # return the finished list
    return merged