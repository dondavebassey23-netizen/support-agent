# re is Python's regular expression module
import re


# turn a phone number into the +234... format or raise an error
def normalize_phone(value: str) -> str:
    # remove spaces, dashes and brackets
    cleaned = re.sub(r"[\s\-()]", "", value)
    # 08031234567 becomes +2348031234567
    if re.fullmatch(r"0\d{10}", cleaned):
        cleaned = "+234" + cleaned[1:]
    # 2348031234567 becomes +2348031234567
    elif re.fullmatch(r"234\d{10}", cleaned):
        cleaned = "+" + cleaned
    # the final number must be a + followed by 10 to 15 digits
    if not re.fullmatch(r"\+\d{10,15}", cleaned):
        raise ValueError("Invalid phone number")
    # return the clean number
    return cleaned