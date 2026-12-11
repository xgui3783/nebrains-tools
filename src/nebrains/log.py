"""Centralised logging for nebrains.

All nebrains logging goes through a single ``nebrains`` root logger. Use
:func:`get_logger` to obtain a namespaced child logger::

    from nebrains.log import get_logger
    logger = get_logger(__name__)

The root logger writes to stderr and its level is controlled by the
``NEBRAINS_TOOLS_LOG_LEVEL`` environment variable (default ``INFO``), e.g.
``NEBRAINS_TOOLS_LOG_LEVEL=DEBUG``.
"""

import logging

from nebrains.config import NEBRAINS_TOOLS_LOG_LEVEL

ROOT_NAME = "nebrains"
_configured = False


def _configure_root() -> logging.Logger:
    """Configure the root ``nebrains`` logger exactly once (idempotent)."""
    global _configured
    root = logging.getLogger(ROOT_NAME)
    if _configured:
        return root

    level_name = NEBRAINS_TOOLS_LOG_LEVEL.upper()
    root.setLevel(getattr(logging, level_name, logging.INFO))

    if not root.handlers:
        handler = logging.StreamHandler()  # defaults to stderr
        handler.setFormatter(
            logging.Formatter("[{name}:{levelname}] {message}", style="{")
        )
        root.addHandler(handler)

    # Don't double-emit through the Python root logger.
    root.propagate = False
    _configured = True
    return root


def get_logger(name: str = None) -> logging.Logger:
    """Return a logger namespaced under the ``nebrains`` root logger.

    ``name`` may be a bare suffix (``"dataproxy"``) or a dotted module name
    (``__name__``); either way it is attached beneath the ``nebrains`` root.
    """
    root = _configure_root()
    if not name or name == ROOT_NAME:
        return root
    if name.startswith(ROOT_NAME + "."):
        return logging.getLogger(name)
    return root.getChild(name)
