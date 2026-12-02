from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar

CONTEXT_HEADERS = frozenset(
    {
        "x-md-global-userid",
        "x-md-global-language",
        "x-md-global-clientip",
        "x-md-global-platform",
        "traceparent",
        "tracestate",
    }
)
Metadata = tuple[tuple[str, str], ...]
_metadata: ContextVar[Metadata] = ContextVar("rpc_metadata", default=())


def current_metadata() -> Metadata:
    return _metadata.get()


@contextmanager
def request_context(headers: Iterable[tuple[str, str | bytes]]) -> Iterator[None]:
    accepted: dict[str, str] = {}
    for key, value in headers:
        if key not in CONTEXT_HEADERS:
            continue
        if key in accepted or not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid metadata: {key}")
        accepted[key] = value
    token = _metadata.set(tuple(accepted.items()))
    try:
        yield
    finally:
        _metadata.reset(token)
