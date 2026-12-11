from pathlib import Path
import os

# ---------------------------------------------------------------------------
# Central configuration for nebrains-tools.
#
# Every value is driven by a ``NEBRAINS_TOOLS_*`` environment variable and the
# Python name mirrors the env var name. Add new configuration here rather than
# in per-subpackage modules.
# ---------------------------------------------------------------------------

# ---- Paths ----
NEBRAINS_TOOLS_USER_PATH = os.getenv(
    "NEBRAINS_TOOLS_USER_PATH", os.path.expanduser("~/.ebrains_util")
)

# ---- Client-credentials flow ----
NEBRAINS_TOOLS_CLIENT_ID = os.getenv("NEBRAINS_TOOLS_CLIENT_ID")
NEBRAINS_TOOLS_CLIENT_SECRET = os.getenv("NEBRAINS_TOOLS_CLIENT_SECRET")
NEBRAINS_TOOLS_REFRESH_TOKEN = os.getenv("NEBRAINS_TOOLS_REFRESH_TOKEN")
NEBRAINS_TOOLS_TOKEN_SCOPE = os.getenv("NEBRAINS_TOOLS_TOKEN_SCOPE")

# Service-account creds used by the client-credentials session.
NEBRAINS_TOOLS_CCFLOW_CLIENT_ID = os.getenv("NEBRAINS_TOOLS_CCFLOW_CLIENT_ID")
NEBRAINS_TOOLS_CCFLOW_CLIENT_SECRET = os.getenv("NEBRAINS_TOOLS_CCFLOW_CLIENT_SECRET")

# ---- Device flow ----
# Distinct from the client-credentials client id above.
NEBRAINS_TOOLS_DEVICE_CLIENT_ID = os.getenv("NEBRAINS_TOOLS_DEVICE_CLIENT_ID", "siibra")
NEBRAINS_TOOLS_POLLING_INTERVAL = float(os.getenv("NEBRAINS_TOOLS_POLLING_INTERVAL", "5"))
NEBRAINS_TOOLS_POLLING_MAX_RETRIES = int(os.getenv("NEBRAINS_TOOLS_POLLING_MAX_RETRIES", "12"))

# ---- Endpoints ----
NEBRAINS_TOOLS_AUTH_ENDPOINT = os.getenv(
    "NEBRAINS_TOOLS_AUTH_ENDPOINT", "https://iam.ebrains.eu/auth/realms/hbp"
)
NEBRAINS_TOOLS_WIKI_ENDPOINT = os.getenv(
    "NEBRAINS_TOOLS_WIKI_ENDPOINT", "https://wiki.ebrains.eu"
)
NEBRAINS_TOOLS_IDM_ENDPOINT = os.getenv(
    "NEBRAINS_TOOLS_IDM_ENDPOINT", "https://idm.ebrains.eu"
)
NEBRAINS_TOOLS_KG_ENDPOINT = os.getenv(
    "NEBRAINS_TOOLS_KG_ENDPOINT", "https://core.kg.ebrains.eu"
)
NEBRAINS_TOOLS_INGESTION_BASEURL = os.getenv(
    "NEBRAINS_TOOLS_INGESTION_BASEURL",
    "https://ingestion-service.apps.prod-jsccloud.ebrains.eu",
)

# ---- Knowledge Graph ----
NEBRAINS_TOOLS_KG_STAGE = os.getenv("NEBRAINS_TOOLS_KG_STAGE", "RELEASED")

# ---- Transfer ----
NEBRAINS_TOOLS_CHUNK_SIZE = int(os.getenv("NEBRAINS_TOOLS_CHUNK_SIZE", 1024 * 1024 * 16))

# ---- Logging ----
NEBRAINS_TOOLS_LOG_LEVEL = os.getenv("NEBRAINS_TOOLS_LOG_LEVEL", "INFO")

token_path = Path(NEBRAINS_TOOLS_USER_PATH) / "auth_token"


def get_auth_token():
    """Return the bearer token from ``NEBRAINS_TOOLS_AUTH_TOKEN``.

    Read lazily (rather than captured as a module constant) because the bucket
    CLI injects this value into the environment at runtime, after this module
    has already been imported. It is the single bearer token used both as the
    manual override in the auth resolution chain and as the live bucket/KG API
    token.
    """
    return os.getenv("NEBRAINS_TOOLS_AUTH_TOKEN")


# default 8mb
NEBRAINS_TOOLS_DL_CHUNKSIZE = int(os.getenv("NEBRAINS_TOOLS_DL_CHUNKSIZE", 1024*1024*4))