import pytest
try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    def load_dotenv(*args, **kwargs):
        return None
from pathlib import Path

def pytest_configure(config):
    # Automatically loads the .env file from the root directory
    env_path = Path(__file__).resolve().parents[1] / ".env"
    load_dotenv(dotenv_path=env_path)
