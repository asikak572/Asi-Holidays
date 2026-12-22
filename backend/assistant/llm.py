from django.conf import settings


class ProviderNotConfigured(Exception):
    pass


class ChatProvider:
    """Any model implements chat().

    messages: list of {"role": "system"|"user"|"assistant"|"tool", "content": str,
                       optional "tool_calls": [...], optional "name": str}
    tools:    list of tool specs (see tools.TOOL_SPECS)
    returns:  {"content": str, "tool_calls": [{"name": str, "arguments": dict}]}
    """

    def chat(self, messages, tools):
        raise NotImplementedError


def get_provider():
    name = (getattr(settings, "ASSISTANT_PROVIDER", "") or "none").lower()
    if name == "none":
        raise ProviderNotConfigured("No assistant provider is configured.")
    if name == "ollama":
        from .ollama import OllamaProvider
        return OllamaProvider()
    raise ProviderNotConfigured(f"Unknown assistant provider: {name}")
