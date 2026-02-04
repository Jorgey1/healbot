"""
Configuration management for HealBot.
Loads settings from environment variables with secure defaults.
"""

import os
from functools import lru_cache


class ConfigurationError(Exception):
    """Raised when required configuration is missing."""
    pass


@lru_cache()
def get_config():
    """
    Load and validate configuration from environment variables.
    Uses lru_cache to load once and reuse.
    """
    return Config()


class Config:
    """Application configuration loaded from environment variables."""

    def __init__(self):
        # Relevance.ai API Configuration
        self.relevance_project_id = os.environ.get("RELEVANCE_PROJECT_ID")
        self.relevance_api_key = os.environ.get("RELEVANCE_API_KEY")
        self.relevance_region = os.environ.get("RELEVANCE_REGION", "f1db6c")
        self.relevance_agent_id = os.environ.get("RELEVANCE_AGENT_ID")

        # Database Configuration
        self.database_path = os.environ.get("DATABASE_PATH", "healbot.db")

        # Application Configuration
        self.debug_mode = os.environ.get("DEBUG_MODE", "false").lower() == "true"

    @property
    def relevance_base_url(self) -> str:
        """Construct the Relevance.ai base URL."""
        return f"https://api-{self.relevance_region}.stack.tryrelevance.com/latest"

    @property
    def relevance_authorization_token(self) -> str:
        """Construct the authorization token for Relevance.ai."""
        if not self.relevance_project_id or not self.relevance_api_key:
            raise ConfigurationError(
                "Missing Relevance.ai credentials. Please set RELEVANCE_PROJECT_ID and RELEVANCE_API_KEY environment variables."
            )
        return f"{self.relevance_project_id}:{self.relevance_api_key}"

    def validate(self) -> None:
        """Validate that all required configuration is present."""
        missing = []

        if not self.relevance_project_id:
            missing.append("RELEVANCE_PROJECT_ID")
        if not self.relevance_api_key:
            missing.append("RELEVANCE_API_KEY")
        if not self.relevance_agent_id:
            missing.append("RELEVANCE_AGENT_ID")

        if missing:
            raise ConfigurationError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                "Please copy .env.example to .env and fill in your credentials."
            )
