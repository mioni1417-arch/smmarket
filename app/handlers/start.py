from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.database.repo import get_user, set_language, upsert_user
from app.keyboards.inline import main_menu_kb
from app.keyboards.reply import language_keyboard
from app.states.user_states import StartStates
from app.texts.lexicon import LEXICON
from app.ui.formatters import main_menu_text
from app.ui.render import send_or_update_screen

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    user = await get_user(message.from_user.id)

    if user:
        await send_or_update_screen(
            message,
            main_menu_text(),
            reply_markup=main_menu_kb(),
        )
        return

    await upsert_user(
        tg_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        language="ru",
    )

    await state.set_state(StartStates.choosing_language)

    await message.answer(
        LEXICON["ru"]["welcome"],
        reply_markup=language_keyboard(),
    )


@router.message(StartStates.choosing_language, F.text.in_(["🇷🇺 Русский", "🇬🇧 English"]))
async def process_language(message: Message, state: FSMContext):
    lang = "ru" if message.text == "🇷🇺 Русский" else "en"

    await set_language(message.from_user.id, lang)
    await state.clear()

    await send_or_update_screen(
        message,
        main_menu_text(),
        reply_markup=main_menu_kb(),
    )


@router.message(StartStates.choosing_language)
async def wrong_language_input(message: Message):
    await message.answer(
        LEXICON["ru"]["choose_language_again"],
        reply_markup=language_keyboard(),
    )