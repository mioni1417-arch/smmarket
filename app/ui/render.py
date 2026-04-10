from pathlib import Path

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, FSInputFile, Message

BANNER_PATH = Path("assets/banner.jpg")


def banner_exists() -> bool:
    return BANNER_PATH.exists() and BANNER_PATH.is_file()


async def send_or_update_screen(
    target: Message | CallbackQuery,
    text: str,
    reply_markup=None,
) -> None:
    if isinstance(target, Message):
        if banner_exists():
            photo = FSInputFile(BANNER_PATH)
            await target.answer_photo(
                photo=photo,
                caption=text,
                reply_markup=reply_markup,
            )
        else:
            await target.answer(
                text=text,
                reply_markup=reply_markup,
            )
        return

    callback = target
    await callback.answer()

    message = callback.message
    if message is None:
        return

    try:
        if getattr(message, "photo", None):
            await message.edit_caption(
                caption=text,
                reply_markup=reply_markup,
            )
        else:
            await message.edit_text(
                text=text,
                reply_markup=reply_markup,
            )
    except TelegramBadRequest:
        if banner_exists():
            photo = FSInputFile(BANNER_PATH)
            await message.answer_photo(
                photo=photo,
                caption=text,
                reply_markup=reply_markup,
            )
        else:
            await message.answer(
                text=text,
                reply_markup=reply_markup,
            )