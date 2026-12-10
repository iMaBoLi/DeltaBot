# DeltaBot

A Telegram utility bot built with Python, Aiogram 3, Pillow, and PostgreSQL. Ready for Railway deployment with Docker.

## Features
- Persian and English interface with inline-button navigation (no persistent reply keyboard).
- QR generation and image conversion.
- App icon export as ICO and 512×512 PNG.
- App search shortcuts for Google Play, APKMirror, APKPure, Uptodown, F-Droid, and Aptoide.
- PostgreSQL persistence for user profiles and activity events.
- Per-tool rolling 24-hour quotas and a configurable cooldown.
- Admin dashboard with usage statistics and current limit settings.

## Railway setup
1. Add a **PostgreSQL** database service to the Railway project.
2. In the bot service Variables, set `DATABASE_URL` to the PostgreSQL service reference, usually `${{Postgres.DATABASE_URL}}` (replace `Postgres` with the actual database service name if different).
3. Set `BOT_TOKEN`.
4. Set `ADMIN_IDS` to comma-separated numeric Telegram user IDs, for example `123456789,987654321`.
5. Deploy the bot service. The application creates its tables at startup.

## Environment variables
- `BOT_TOKEN` (required)
- `DATABASE_URL` (Railway PostgreSQL URL; local development falls back to SQLite)
- `ADMIN_IDS` (comma-separated Telegram numeric IDs)
- `DEFAULT_LANGUAGE` (default `fa`)
- `MAX_IMAGE_SIZE_MB` (default `15`)
- `COMMAND_COOLDOWN_SECONDS` (default `5`)
- `QR_DAILY_LIMIT` (default `10`)
- `IMAGE_DAILY_LIMIT` (default `10`)
- `APP_SEARCH_DAILY_LIMIT` (default `20`)

Quotas use a rolling 24-hour window. Admin IDs are exempt from cooldowns and quotas. Limits are read from environment variables at process startup.

## Activity data
The bot stores Telegram user ID, username, first/last name, first/last seen timestamps, incoming message text/captions, attachment metadata, callback actions, and tool usage events in PostgreSQL. Uploaded media binaries are processed in memory and are not stored in the database. Message text can contain personal information; configure database access and retention accordingly.

## Local run
1. Install Python 3.12+.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set `BOT_TOKEN`. For local use, SQLite is available by default.
4. Run: `python -m app.main`.

## Notes
- User-facing strings are stored in `app/locales/fa.json` and `app/locales/en.json`.
- Admin dashboard: send `/admin` after adding your numeric Telegram ID to `ADMIN_IDS`.
- Never commit real bot tokens or database credentials.
