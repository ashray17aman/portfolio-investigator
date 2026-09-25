from pathlib import Path
from dotenv import load_dotenv


def load_config():
    """Load local settings without overriding explicitly set environment variables."""
    load_dotenv(Path(__file__).resolve().parent / '.env', override=False)
