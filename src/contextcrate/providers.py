from __future__ import annotations

from dataclasses import dataclass, field
from urllib.parse import urlparse


@dataclass(frozen=True, slots=True)
class ProviderSpec:
    key: str
    label: str
    domains: tuple[str, ...]
    mode: str
    turn_selectors: tuple[str, ...] = field(default_factory=tuple)
    user_selectors: tuple[str, ...] = field(default_factory=tuple)
    assistant_selectors: tuple[str, ...] = field(default_factory=tuple)
    message_selectors: tuple[str, ...] = field(default_factory=tuple)
    role_attributes: tuple[str, ...] = (
        "data-message-author-role",
        "data-author-role",
        "data-role",
        "data-testid",
        "data-test-id",
        "data-content",
        "data-message-role",
        "aria-label",
    )


PROVIDERS: tuple[ProviderSpec, ...] = (
    ProviderSpec(
        key="chatgpt",
        label="OpenAI ChatGPT",
        domains=("chatgpt.com", "chat.openai.com"),
        mode="messages",
        message_selectors=(
            "[data-message-author-role]",
            "[data-testid^='conversation-turn'] [data-message-author-role]",
            "[data-testid^='conversation-turn']",
            "article[data-testid]",
        ),
    ),
    ProviderSpec(
        key="gemini",
        label="Google Gemini",
        domains=("share.gemini.google", "gemini.google.com", "g.co"),
        mode="pairs",
        turn_selectors=(
            "share-turn-viewer",
            "[class*='turn-viewer']",
            "[data-test-id*='conversation-turn']",
            "[data-testid*='conversation-turn']",
        ),
        user_selectors=(
            "user-query",
            "query-text",
            ".user-query",
            ".query-text",
            "[class*='user-query']",
            "[class*='query-text']",
            "[data-test-id*='user-query']",
            "[data-testid*='user-query']",
        ),
        assistant_selectors=(
            "response-container",
            "model-response",
            ".response-container",
            ".model-response",
            "[class*='response-container']",
            "[class*='model-response']",
            "[data-test-id*='response']",
            "[data-testid*='response']",
        ),
    ),
    ProviderSpec(
        key="claude",
        label="Anthropic Claude",
        domains=("claude.ai",),
        mode="messages",
        message_selectors=(
            "[data-testid='user-message']",
            "[data-testid='assistant-message']",
            "[data-testid*='user-message']",
            "[data-testid*='assistant-message']",
            "[data-testid*='message']",
            "[class*='font-user-message']",
            "[class*='font-claude-message']",
            "article",
        ),
    ),
    ProviderSpec(
        key="perplexity",
        label="Perplexity",
        domains=("perplexity.ai", "www.perplexity.ai"),
        mode="pairs",
        turn_selectors=(
            "[data-testid*='thread']",
            "[data-testid*='turn']",
            "[class*='thread']",
            "[class*='conversation']",
        ),
        user_selectors=(
            "[data-testid*='query']",
            "[data-testid*='question']",
            "[class*='query']",
            "[class*='question']",
        ),
        assistant_selectors=(
            "[data-testid*='answer']",
            "[data-testid*='response']",
            "[class*='answer']",
            "[class*='prose']",
        ),
    ),
    ProviderSpec(
        key="copilot",
        label="Microsoft Copilot",
        domains=("copilot.microsoft.com",),
        mode="messages",
        message_selectors=(
            "[data-content='user-message']",
            "[data-content='ai-message']",
            "[data-testid*='user-message']",
            "[data-testid*='ai-message']",
            "[class*='message']",
            "article",
        ),
    ),
    ProviderSpec(
        key="grok",
        label="xAI Grok",
        domains=("grok.com", "x.com"),
        mode="messages",
        message_selectors=(
            "[data-testid*='message']",
            "[data-role='user']",
            "[data-role='assistant']",
            "[class*='message']",
            "article",
        ),
    ),
    ProviderSpec(
        key="deepseek",
        label="DeepSeek",
        domains=("chat.deepseek.com", "deepseek.com"),
        mode="messages",
        message_selectors=(
            "[data-role='user']",
            "[data-role='assistant']",
            "[data-testid*='message']",
            "[class*='message']",
        ),
    ),
    ProviderSpec(
        key="mistral",
        label="Mistral Le Chat",
        domains=("chat.mistral.ai", "mistral.ai"),
        mode="messages",
        message_selectors=(
            "[data-role='user']",
            "[data-role='assistant']",
            "[data-testid*='message']",
            "[class*='message']",
            "article",
        ),
    ),
    ProviderSpec(
        key="poe",
        label="Poe",
        domains=("poe.com",),
        mode="messages",
        message_selectors=(
            "[data-testid*='message']",
            "[class*='Message']",
            "[class*='message']",
            "article",
        ),
    ),
    ProviderSpec(
        key="meta",
        label="Meta AI",
        domains=("meta.ai", "www.meta.ai"),
        mode="messages",
        message_selectors=(
            "[data-testid*='message']",
            "[data-role='user']",
            "[data-role='assistant']",
            "[class*='message']",
        ),
    ),
    ProviderSpec(
        key="huggingchat",
        label="HuggingChat",
        domains=("huggingface.co",),
        mode="messages",
        message_selectors=(
            "[data-testid*='message']",
            "[data-role='user']",
            "[data-role='assistant']",
            "[class*='message']",
            "article",
        ),
    ),
)

GENERIC_PROVIDER = ProviderSpec(
    key="generic",
    label="Proveedor no reconocido",
    domains=(),
    mode="messages",
    message_selectors=(
        "[data-message-author-role]",
        "[data-author-role]",
        "[data-message-role]",
        "[data-role*='user']",
        "[data-role*='assistant']",
        "[data-testid*='message']",
        "[class*='message']",
        "[class*='conversation-turn']",
        "article",
    ),
)


def detect_provider(url: str) -> ProviderSpec:
    host = (urlparse(url).hostname or "").lower()
    for provider in PROVIDERS:
        if any(host == domain or host.endswith(f".{domain}") for domain in provider.domains):
            return provider
    return GENERIC_PROVIDER
