"""
Configuration module for Laravel Scaffold Generator
"""

from pathlib import Path
from datetime import datetime
import os
import yaml


# Project root directory where generated files will be written.
# Default: a `generated` folder next to this script.
# Override by setting the environment variable `LARAVEL_PROJECT_ROOT`.
env_root = os.getenv("LARAVEL_PROJECT_ROOT")
# Priority: environment variable -> scaffold_config.yaml -> default `generated` folder
if env_root:
    PROJECT_ROOT = Path(env_root).expanduser().resolve()
else:
    # Try to read scaffold_config.yaml next to this script (if present)
    cfg_path = Path(__file__).parent / "scaffold_config.yaml"
    PROJECT_ROOT = None
    if cfg_path.exists():
        try:
            with cfg_path.open(encoding='utf-8') as f:
                cfg = yaml.safe_load(f) or {}
            # Accept keys 'project_root' or 'output_dir'
            pr = cfg.get('project_root') or cfg.get('output_dir')
            if pr:
                PROJECT_ROOT = Path(pr).expanduser().resolve()
        except Exception:
            PROJECT_ROOT = None

    # Fallback to default generated folder
    if not PROJECT_ROOT:
        PROJECT_ROOT = (Path(__file__).parent / "generated").resolve()

# Ensure the directory exists so generators can write files there.
try:
    PROJECT_ROOT.mkdir(parents=True, exist_ok=True)
except Exception:
    # Fall back to current directory if creation fails
    PROJECT_ROOT = Path(__file__).parent.resolve()


def MIGRATION_TIMESTAMP() -> str:
    """
    Generate a migration timestamp in Laravel format: YYYY_MM_DD_HHMMSS

    Returns:
        str: Formatted timestamp for migration filenames
    """
    return datetime.now().strftime("%Y_%m_%d_%H%M%S")
