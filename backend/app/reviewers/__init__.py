from typing import Dict, Type
from app.models.schemas import ReviewerConfig
from .base import BaseReviewer, DEFAULT_REVIEWER_CONFIGS
from .security_reviewer import SecurityReviewer
from .bug_reviewer import BugReviewer
from .quality_reviewer import QualityReviewer
from .llm_client import LLMClient

REVIEWER_REGISTRY: Dict[str, Type[BaseReviewer]] = {
    "security": SecurityReviewer,
    "bug-detection": BugReviewer,
    "code-quality": QualityReviewer,
}


def create_reviewer(config: ReviewerConfig) -> BaseReviewer:
    cls = REVIEWER_REGISTRY.get(config.id, QualityReviewer)
    return cls(config)


__all__ = [
    "BaseReviewer",
    "SecurityReviewer",
    "BugReviewer",
    "QualityReviewer",
    "DEFAULT_REVIEWER_CONFIGS",
    "REVIEWER_REGISTRY",
    "create_reviewer",
    "LLMClient",
]
