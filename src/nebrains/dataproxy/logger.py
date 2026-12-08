# Backwards-compatible shim: the dataproxy modules historically imported
# ``logger`` from here. Logging is now centralised in nebrains.log.
from ..log import get_logger

logger = get_logger("dataproxy")
