# DeltaBot

A modular Telegram utility bot built with Python, Aiogram 3, and Pillow. Ready for Railway deployment with Docker.

## Features (v1)
- Persian and English interface (translations are stored separately in `app/locales/`).
- Categorized inline-button navigation and Persian/English interface.
- Text/URL to QR code (PNG).
- Image conversion: PNG, JPG, WEBP, BMP, GIF, TIFF.
- App icon generation: square 512×512 PNG from uploaded raster images.
- App search shortcuts for Google Play, APKMirror, APKPure, Uptodown, F-Droid, and Aptoide.

## Run locally
1. Install Python 3.12+.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set `BOT_TOKEN`.
4. Run: `python -m app.main`.

## Deploy to Railway
1. Create a Railway project and deploy this GitHub repository.
2. Railway detects the `Dockerfile` automatically; `railway.toml` selects it explicitly.
3. Add `BOT_TOKEN` in the service's Variables.
4. Deploy. The service starts Telegram long polling.

Optional variables:
- `DEFAULT_LANGUAGE` (default: `fa`)
- `MAX_IMAGE_SIZE_MB` (default: `15`)

## Project layout
```
app/
  handlers/       # Feature handlers
  locales/        # User-facing translations (fa/en)
  config.py
  i18n.py
  keyboards.py
  states.py
  main.py
Dockerfile
railway.toml
requirements.txt
```

## Notes
- All user-facing messages live in locale JSON files, separate from application logic.
- Language preferences and conversation state currently use in-memory storage, so they reset when the service restarts. Persistent storage can be added in a later release.
- Never commit your real Telegram bot token.
