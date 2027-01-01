"""In-process Server-Sent Events bus for live fleet updates."""

import asyncio
import json
from collections.abc import AsyncIterator

_loop: asyncio.AbstractEventLoop | None = None
_subscribers: set[asyncio.Queue] = set()


def set_event_loop(loop: asyncio.AbstractEventLoop) -> None:
    """Remember the FastAPI event loop so sync routes can publish safely."""
    global _loop
    _loop = loop


def publish(event_type: str, **payload) -> None:
    """Notify SSE subscribers. Safe to call from request worker threads."""
    if _loop is None:
        return
    message = {"type": event_type, **payload}
    for queue in list(_subscribers):
        _loop.call_soon_threadsafe(_enqueue, queue, message)


def _enqueue(queue: asyncio.Queue, message: dict) -> None:
    try:
        queue.put_nowait(message)
    except asyncio.QueueFull:
        # Drop the event rather than blocking the rental request.
        return


async def event_stream() -> AsyncIterator[str]:
    """Yield SSE messages until the client disconnects."""
    queue: asyncio.Queue = asyncio.Queue(maxsize=32)
    _subscribers.add(queue)
    try:
        yield f"data: {json.dumps({'type': 'connected'})}\n\n"
        while True:
            try:
                message = await asyncio.wait_for(queue.get(), timeout=15)
                yield f"data: {json.dumps(message)}\n\n"
            except asyncio.TimeoutError:
                yield 'data: {"type": "heartbeat"}\n\n'
    finally:
        _subscribers.discard(queue)
