# pydantic tools for schemas
from pydantic import BaseModel, ConfigDict, Field


# the customer's WhatsApp profile
class WaProfile(BaseModel):
    # the display name (may be missing)
    name: str | None = None


# one contact entry sent with a message
class WaContact(BaseModel):
    # the customer's WhatsApp id (their phone number without +)
    wa_id: str
    # their profile
    profile: WaProfile | None = None


# the text part of a message
class WaText(BaseModel):
    # the text the customer typed
    body: str


# one incoming message
class WaMessage(BaseModel):
    # allow filling "from_" by its alias "from" (from is a Python keyword)
    model_config = ConfigDict(populate_by_name=True)

    # WhatsApp's unique id for this message
    id: str
    # the sender's phone number without +
    from_: str = Field(alias="from")
    # message type: text, image, audio, and so on
    type: str
    # the text content (only present for text messages)
    text: WaText | None = None


# info about which business number received the message
class WaMetadata(BaseModel):
    # Meta's id for the receiving business phone number
    phone_number_id: str


# the main data of one change event
class WaValue(BaseModel):
    # which business number this event is for
    metadata: WaMetadata
    # the customer contacts
    contacts: list[WaContact] = []
    # the incoming messages (empty for delivery status events)
    messages: list[WaMessage] = []


# one change inside an entry
class WaChange(BaseModel):
    # the kind of change, for example "messages"
    field: str = ""
    # the event data
    value: WaValue | None = None


# one entry in the webhook body
class WaEntry(BaseModel):
    # the list of changes
    changes: list[WaChange] = []


# the whole webhook body
class WaWebhook(BaseModel):
    # should be "whatsapp_business_account"
    object: str = ""
    # the list of entries
    entry: list[WaEntry] = []