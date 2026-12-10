import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from app.config import settings
from app.database import init_db,ActivityMiddleware
from app.i18n import load_overrides
from app.handlers.start import router as start_router
from app.handlers.tools import router as tools_router

async def main():
    logging.basicConfig(level=logging.INFO)
    await init_db()
    await load_overrides()
    bot=Bot(token=settings.bot_token,default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dispatcher=Dispatcher(storage=MemoryStorage())
    dispatcher.update.outer_middleware(ActivityMiddleware())
    dispatcher.include_router(start_router)
    dispatcher.include_router(tools_router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dispatcher.start_polling(bot)

if __name__=="__main__": asyncio.run(main())
