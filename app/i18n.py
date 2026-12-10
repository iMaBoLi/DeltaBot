import json
from pathlib import Path

LOCALES_DIR = Path(__file__).parent / "locales"
SUPPORTED_LANGUAGES = {"fa": "فارسی", "en": "English"}


def load_locale(language: str) -> dict:
    code = language if language in SUPPORTED_LANGUAGES else "fa"
    with (LOCALES_DIR / f"{code}.json").open(encoding="utf-8") as file:
        return json.load(file)


def t(language: str, key: str, **kwargs) -> str:
    messages = load_locale(language)
    value = messages.get(key, key)
    return value.format(**kwargs)
