"""Shared utilities used across the nebrains subpackages."""

import json
from base64 import b64decode


def decode_jwt(jwt: str):
    """Decode a JWT without verifying its signature.

    Returns a ``(header, body)`` tuple of decoded JSON payloads. The signature
    segment is intentionally not returned; callers that need the raw signature
    can take ``jwt.split(".")[2]`` themselves.
    """
    header, body, *_rest = jwt.split(".")
    return (
        json.loads(b64decode(header.encode("utf-8") + b"====").decode("utf-8")),
        json.loads(b64decode(body.encode("utf-8") + b"====").decode("utf-8")),
    )
