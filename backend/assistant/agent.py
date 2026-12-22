import json
import logging

from .llm import ProviderNotConfigured, get_provider
from .prompts import SYSTEM_PROMPT
from .quick import popular_packages, quick_answer
from .tools import TOOL_SPECS, run_tool

logger = logging.getLogger(__name__)

MAX_TOOL_STEPS = 3
FALLBACK = "Sorry, I couldn't finish that. Would you like me to connect you with our team?"


def run_chat(history):
    """history: [{"role": "user"|"assistant", "content": str}, ...] ending with a user message."""
    quick = quick_answer(history[-1]["content"])
    if quick:
        return quick

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
    try:
        provider = get_provider()
        for _ in range(MAX_TOOL_STEPS):
            reply = provider.chat(messages, TOOL_SPECS)
            calls = reply.get("tool_calls") or []
            if not calls:
                return (reply.get("content") or "").strip() or FALLBACK

            messages.append({"role": "assistant", "content": reply.get("content") or "", "tool_calls": calls})
            for call in calls:
                result = run_tool(call.get("name", ""), call.get("arguments") or {})
                messages.append({"role": "tool", "name": call.get("name", ""), "content": json.dumps(result, default=str)})
        return FALLBACK
    except ProviderNotConfigured:
        return popular_packages()
    except Exception:
        logger.exception("Assistant model call failed")
        return popular_packages()
