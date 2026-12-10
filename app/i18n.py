import json
from pathlib import Path
from app.database import get_locale_override
LOCALES_DIR=Path(__file__).parent/"locales"
SUPPORTED_LANGUAGES={"fa":"فارسی","en":"English"}
def load_locale(language):
    code=language if language in SUPPORTED_LANGUAGES else "fa"
    with (LOCALES_DIR/f"{code}.json").open(encoding="utf-8") as f: return json.load(f)
def t(language,key,**kwargs):
    value=load_locale(language).get(key,key)
    try: return value.format(**kwargs)
    except (KeyError,ValueError): return value
async def at(language,key,**kwargs):
    override=await get_locale_override(language,key)
    value=override if override is not None else load_locale(language).get(key,key)
    try: return value.format(**kwargs)
    except (KeyError,ValueError): return value
