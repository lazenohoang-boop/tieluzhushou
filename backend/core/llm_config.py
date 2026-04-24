import os

from dotenv import load_dotenv


# Make the repository `.env` the source of truth for local development.
# This avoids stale shell-level variables (for example MODEL=qwen3-max)
# silently overriding the values the user just edited in `.env`.
load_dotenv(override=True)


def _first_env(*names: str, default: str | None = None) -> str | None:
    for name in names:
        value = os.getenv(name)
        if value:
            return value
    return default


LLM_API_KEY = _first_env("LLM_API_KEY", "ARK_API_KEY")
LLM_BASE_URL = _first_env("LLM_BASE_URL", "BASE_URL")
MODEL_NAME = _first_env("MODEL", "OLMS_MODEL")
OLMS_MODEL_NAME = _first_env("OLMS_MODEL", "MODEL")
GRADE_MODEL_NAME = _first_env("GRADE_MODEL", "MODEL", "OLMS_MODEL", default="gpt-4.1")
EMBEDDING_MODEL_NAME = _first_env("EMBEDDER", "OLMS_MODEL", "MODEL")
EMBEDDING_API_KEY = _first_env("EMBEDDING_API_KEY", "LLM_API_KEY", "ARK_API_KEY")
EMBEDDING_BASE_URL = _first_env("EMBEDDING_BASE_URL", "LLM_BASE_URL", "BASE_URL")
