"""
Configuration loader for the application.
Loads settings from config.yaml and environment variables.
"""

import os
from pathlib import Path
from typing import Dict, Any

import yaml
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment and config file."""
    
    # Environment variables
    debug: bool = True
    environment: str = "development"
    
    # Paths
    base_dir: Path = Path(__file__).parent.parent.parent
    config_path: Path = base_dir / "configs" / "config.yaml"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def load_config() -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Returns:
        Dictionary with configuration settings
    """
    settings = Settings()
    
    if not settings.config_path.exists():
        raise FileNotFoundError(f"Config file not found: {settings.config_path}")
    
    with open(settings.config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Create directories if they don't exist
    for path_key in config.get('paths', {}).values():
        path = settings.base_dir / path_key
        path.mkdir(parents=True, exist_ok=True)
    
    return config


def get_config() -> Dict[str, Any]:
    """Get application configuration."""
    return load_config()


# Global config instance
CONFIG = get_config()