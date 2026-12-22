"""Handles of the running Durable Object. Used only on Cloudflare."""
state = None  # DurableObjectState
env = None    # bindings and secrets


def background(coroutine):
    """Let work finish after the answer was sent."""
    import asyncio
    state.waitUntil(asyncio.ensure_future(coroutine))
