# the tool Claude calls when a human should take over the conversation
ESCALATE_TOOL = {
    # the tool name Claude uses
    "name": "escalate_to_owner",
    # tells Claude when to use it
    "description": (
        "Hand the conversation to the business owner. Use it when the customer is upset, "
        "wants to buy, asks for a refund or a price change, asks for a person, or asks "
        "something the business data cannot answer."
    ),
    # the information Claude must give when calling it
    "input_schema": {
        "type": "object",
        "properties": {
            "reason": {"type": "string", "description": "One short sentence explaining why."}
        },
        "required": ["reason"],
    },
}