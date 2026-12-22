"""Handles of the running Durable Object. Used only on Cloudflare."""
state = None  # DurableObjectState
env = None    # bindings and secrets


def background(coroutine):
    """Let work finish after the answer was sent."""
    import asyncio
    state.waitUntil(asyncio.ensure_future(coroutine))


def as_bytes(buffer):
    """A JavaScript buffer arrives as a proxy or, inside lists, already as a memoryview."""
    return buffer.to_bytes() if hasattr(buffer, 'to_bytes') else bytes(buffer)
