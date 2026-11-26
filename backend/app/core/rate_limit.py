# Limiter counts requests, get_remote_address identifies the caller by IP
from slowapi import Limiter
from slowapi.util import get_remote_address

# one shared limiter used by the whole app
limiter = Limiter(key_func=get_remote_address)