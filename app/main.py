import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.config import load_config
from app.database.repo import init_db
from app.handlers.admin import router as admin_router
from app.handlers.menu import router as menu_router
from app.handlers.shop import router as shop_router
from app.handlers.start import router as start_router


async def main():
    logging.basicConfig(level=logging.INFO)

    config = load_config()

    bot = Bot(
        token=config.bot.token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    dp = Dispatcher()

    dp.include_router(start_router)
    dp.include_router(menu_router)
    dp.include_router(shop_router)
    dp.include_router(admin_router)

    await init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())