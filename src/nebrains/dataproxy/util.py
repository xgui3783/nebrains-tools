# Canonical implementation lives in nebrains.common; re-exported here so the
# existing ``from ..util import decode_jwt`` call site keeps working.
from ..common import decode_jwt  # noqa: F401
