from rest_framework import status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .agent import run_chat
from .llm import ProviderNotConfigured

UNAVAILABLE = "The assistant is not available right now. Please send us an enquiry and we will reply on WhatsApp."


class AssistantChatView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "assistant"

    def post(self, request):
        raw = request.data.get("messages", [])
        if not isinstance(raw, list):
            return Response({"messages": ["Send a list of messages."]}, status=status.HTTP_400_BAD_REQUEST)

        history = []
        for m in raw[-20:]:
            if isinstance(m, dict) and m.get("role") in ("user", "assistant"):
                content = str(m.get("content", "")).strip()[:1000]
                if content:
                    history.append({"role": m["role"], "content": content})

        if not history or history[-1]["role"] != "user":
            return Response({"messages": ["Send a message first."]}, status=status.HTTP_400_BAD_REQUEST)

        try:
            reply = run_chat(history)
        except ProviderNotConfigured:
            reply = UNAVAILABLE
        return Response({"reply": reply})
