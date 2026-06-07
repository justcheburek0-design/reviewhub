"""Application event bus."""
from typing import Callable, Dict, List, Any
from loguru import logger

_listeners: Dict[str, List[Callable]] = {}

def on_event(event_name: str):
    def decorator(func: Callable):
        if event_name not in _listeners:
            _listeners[event_name] = []
        _listeners[event_name].append(func)
        return func
    return decorator

async def emit_event(event_name: str, data: Any = None):
    for handler in _listeners.get(event_name, []):
        try:
            result = handler(data)
            if hasattr(result, "__await__"):
                await result
        except Exception as e:
            logger.error(f"Event handler error for {event_name}: {e}")

@on_event("review.submitted")
async def on_review_submitted(data=None):
    logger.info(f"New review submitted: {data}")

@on_event("review.replied")
async def on_review_replied(data=None):
    logger.info(f"Review replied: {data}")

@on_event("user.registered")
async def on_user_registered(data=None):
    logger.info(f"New user registered: {data}")

@on_event("subscription.changed")
async def on_subscription_changed(data=None):
    logger.info(f"Subscription changed: {data}")
