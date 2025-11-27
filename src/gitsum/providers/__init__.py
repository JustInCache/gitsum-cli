"""LLM providers for Git Summarizer."""

from gitsum.providers.base import BaseProvider, SummaryStyle
from gitsum.providers.openai_provider import OpenAIProvider

__all__ = [
    "BaseProvider",
    "SummaryStyle",
    "OpenAIProvider",
]


def get_provider(provider_name: str, **kwargs) -> BaseProvider:
    """
    Get an LLM provider by name.

    Args:
        provider_name: Name of the provider ('openai', etc.)
        **kwargs: Additional arguments to pass to the provider

    Returns:
        An instance of the requested provider

    Raises:
        ValueError: If provider name is not recognized
    """
    providers = {
        "openai": OpenAIProvider,
    }
    
    provider_class = providers.get(provider_name.lower())
    if provider_class is None:
        available = ", ".join(providers.keys())
        raise ValueError(f"Unknown provider: {provider_name}. Available: {available}")
    
    return provider_class(**kwargs)

