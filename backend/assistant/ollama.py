import json

import httpx
from django.conf import settings

from .llm import ChatProvider, ProviderNotConfigured


class OllamaProvider(ChatProvider):
    def __init__(self):
        base = getattr(settings, "OLLAMA_URL", "http://localhost:11434").rstrip("/")
        self.url = f"{base}/api/chat"
        self.model = getattr(settings, "OLLAMA_MODEL", "llama3.1:8b")
        self.timeout = getattr(settings, "OLLAMA_TIMEOUT", 45)

    def chat(self, messages, tools):
        payload = {
            "model": self.model,
            "messages": [self._to_ollama(m) for m in messages],
            "tools": [{"type": "function", "function": t} for t in tools],
            "stream": False,
            "options": {"temperature": 0.2},
        }
        try:
            r = httpx.post(self.url, json=payload, timeout=self.timeout)
            r.raise_for_status()
        except httpx.HTTPError as exc:
            raise ProviderNotConfigured(f"Ollama is not reachable: {exc}")

        msg = r.json().get("message", {})
        content = msg.get("content", "") or ""
        calls = []
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function", {})
            args = fn.get("arguments") or {}
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except ValueError:
                    args = {}
            calls.append({"name": fn.get("name", ""), "arguments": args})

        if not calls:
            # Some models write the tool call as JSON text instead of a real tool call.
            text_call = self._text_tool_call(content, {t["name"] for t in tools})
            if text_call:
                calls = [text_call]
                content = ""
        return {"content": content, "tool_calls": calls}

    @staticmethod
    def _text_tool_call(content, names):
        try:
            data = json.loads(content.strip())
        except (ValueError, AttributeError):
            return None
        if isinstance(data, dict) and data.get("name") in names:
            args = data.get("parameters") or data.get("arguments") or {}
            return {"name": data["name"], "arguments": args if isinstance(args, dict) else {}}
        return None

    @staticmethod
    def _to_ollama(m):
        out = {"role": m["role"], "content": m.get("content", "")}
        if m.get("tool_calls"):
            out["tool_calls"] = [
                {"function": {"name": c["name"], "arguments": c.get("arguments") or {}}}
                for c in m["tool_calls"]
            ]
        return out
