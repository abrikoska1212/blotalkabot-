import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import TG_TOKEN, SAVES_DIR
from handlers import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)
log = logging.getLogger(__name__)


async def main():
    os.makedirs(SAVES_DIR, exist_ok=True)

    from aiogram.client.session.aiohttp import AiohttpSession
    session = AiohttpSession(proxy="http://127.0.0.1:1080")
    bot = Bot(token=TG_TOKEN, session=session)
    dp  = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    log.info("🎮 Real Life RPG Bot — starting...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
