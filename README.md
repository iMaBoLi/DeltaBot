# DeltaBot

Telegram utility bot built with Python, Aiogram 3, Pillow, SQLAlchemy, and PostgreSQL.

## Features
- Private chats only; group and supergroup updates are ignored.
- Persian and English interface with inline keyboards only. `/start` removes any legacy persistent reply keyboard.
- Image conversion to PNG, JPG, WEBP, BMP, GIF, and TIFF.
- App icon generation inside image conversion: ICO plus 512×512 PNG.
- Real Google Play app search results displayed in chat with app title, developer, rating, installs, and direct links.
- Worldwide city weather lookup using Open-Meteo, with current conditions and a three-day forecast.
- PostgreSQL persistence for users, preferred language, activity, and usage events.
- Rolling 24-hour quotas, cooldowns, and an admin dashboard to edit limits and all localized text strings.

## Railway setup
1. Add a PostgreSQL service to the Railway project.
2. Set the bot service `DATABASE_URL` variable to the PostgreSQL service reference (for example, reference the Postgres service's `DATABASE_URL` variable; use its exact service name).
3. Set `BOT_TOKEN`.
4. Set `ADMIN_IDS` to your numeric Telegram user ID(s), comma-separated.
5. Deploy. Tables are created automatically at startup.

## Environment variables
`BOT_TOKEN`, `DATABASE_URL`, `ADMIN_IDS`, `DEFAULT_LANGUAGE`, `MAX_IMAGE_SIZE_MB`, `COMMAND_COOLDOWN_SECONDS`, `QR_DAILY_LIMIT`, `IMAGE_DAILY_LIMIT`, `APP_SEARCH_DAILY_LIMIT`, `WEATHER_DAILY_LIMIT`.

The admin panel can change cooldown and per-tool quotas at runtime. Database values override environment defaults. Admins are exempt from all quotas and cooldowns.

## Admin panel
Send `/admin` in a private chat. Statistics, runtime limits, and localized message overrides are available. To edit a message, send `fa:welcome | متن جدید` or `en:welcome | New text`. Keys are in `app/locales/fa.json` and `app/locales/en.json`; overrides are stored in PostgreSQL.

## Activity and privacy
The database stores Telegram numeric user ID, username, first/last name, preferred language, first/last seen timestamps, message text/captions, attachment metadata, callback actions, and tool usage events. Uploaded media bytes are processed in memory and are not stored in the database. Message text may contain personal information; restrict database access and define a retention policy.

## External services
- Google Play results use `google-play-scraper`.
- Worldwide geocoding and weather use Open-Meteo. No API key is required by this implementation.

## Local run
Python 3.12+, `pip install -r requirements.txt`, configure `.env`, then run `python -m app.main`.

Never commit real bot tokens or database credentials.
