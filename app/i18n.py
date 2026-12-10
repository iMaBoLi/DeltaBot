import json
from pathlib import Path
from app.database import Session,LocaleOverride
from sqlalchemy import select
LOCALES_DIR=Path(__file__).parent/"locales"
SUPPORTED_LANGUAGES={"fa":"فارسی","en":"English"}
OVERRIDES={}
def load_locale(language):
    code=language if language in SUPPORTED_LANGUAGES else "fa"
    with (LOCALES_DIR/f"{code}.json").open(encoding="utf-8") as f: return json.load(f)
async def load_overrides():
    async with Session() as session:
        rows=(await session.scalars(select(LocaleOverride))).all()
        OVERRIDES.clear()
        for row in rows: OVERRIDES[(row.language,row.key)]=row.value
def t(language,key,**kwargs):
    code=language if language in SUPPORTED_LANGUAGES else "fa"
    value=OVERRIDES.get((code,key),load_locale(code).get(key,key))
    try: return value.format(**kwargs)
    except (KeyError,ValueError): return value
