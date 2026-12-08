import re

# Canonical implementation lives in nebrains.common; re-exported here so the
# existing ``from .common import decode_jwt`` call sites keep working.
from ..common import decode_jwt  # noqa: F401

def camel_to_snake(input: str):
    return re.sub(r'([A-Z]+)', r'_\1', input).lower()

NONE_SENTINEL = object()
