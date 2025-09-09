import os
from typing import List, Callable, Any, MutableMapping, Mapping, Union, Optional

import structlog

# Configure structlog once when module is imported
_is_development = os.getenv("ENVIRONMENT", "development").lower() in (
    "development",
    "dev",
)

_processors: List[
    Callable[
        [Any, str, MutableMapping[str, Any]],
        Union[Mapping[str, Any], str, bytes, bytearray, tuple],
    ]
] = [
    structlog.contextvars.merge_contextvars,
    structlog.processors.add_log_level,
    structlog.processors.StackInfoRenderer(),
    structlog.dev.set_exc_info,
    structlog.processors.TimeStamper(fmt="iso", utc=True),
]

# Use ConsoleRenderer for development, JSONRenderer for production
if _is_development:
    _processors.append(structlog.dev.ConsoleRenderer())
else:
    _processors.append(structlog.processors.JSONRenderer())

structlog.configure(
    processors=_processors,
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.WriteLoggerFactory(),
    cache_logger_on_first_use=True,
)


def get_logger(name: Optional[str] = None) -> structlog.stdlib.BoundLogger:
    """Get a configured structlog logger instance."""
    return structlog.get_logger(name)
