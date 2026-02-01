"""
Configuration module.
"""

import os


class Config:
    """Application configuration."""

    # API settings
    API_BASE_URL: str = os.getenv("API_BASE_URL", "")
    API_KEY: str = os.getenv("API_KEY", "")

    # AWS settings
    AWS_REGION: str = os.getenv("AWS_REGION", "ap-northeast-1")


config = Config()
