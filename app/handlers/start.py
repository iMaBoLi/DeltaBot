from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from app.config import settings
from app.i18n import t
from app.keyboards import main_menu, language_menu
from app.states import UserFlow

router = Router()
user_languages: dict[int, str] = {}


def get_language(user_id: int) -> str:
    default = settings.default_language if settings.default_language in {"fa", "en"} else "fa"
    return user_languages.get(user_id, default)


@router.message(CommandStart())
@router.message(Command("menu"))
async def start_handler(message: Message, state: FSMContext):
    await state.clear()
    language = get_language(message.from_user.id)
    await message.answer(t(language, "welcome"), reply_markup=main_menu(language))


@router.callback_query(F.data == "menu:language")
async def language_handler(callback: CallbackQuery):
    language = get_language(callback.from_user.id)
    await callback.message.edit_text(t(language, "choose_language"), reply_markup=language_menu())
    await callback.answer()


@router.callback_query(F.data.startswith("lang:"))
async def set_language_handler(callback: CallbackQuery):
    language = callback.data.split(":", 1)[1]
    if language not in {"fa", "en"}:
        await callback.answer()
        return
    user_languages[callback.from_user.id] = language
    await callback.message.edit_text(t(language, "language_saved"), reply_markup=main_menu(language))
    await callback.answer()


@router.callback_query(F.data == "menu:home")
async def home_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    language = get_language(callback.from_user.id)
    await callback.message.edit_text(t(language, "welcome"), reply_markup=main_menu(language))
    await callback.answer()


@router.callback_query(F.data == "tool:qr")
async def qr_start_handler(callback: CallbackQuery, state: FSMContext):
    language = get_language(callback.from_user.id)
    await state.set_state(UserFlow.waiting_for_qr_text)
    await callback.message.edit_text(t(language, "qr_prompt"))
    await callback.answer()


@router.callback_query(F.data == "tool:convert")
async def convert_start_handler(callback: CallbackQuery, state: FSMContext):
    language = get_language(callback.from_user.id)
    await state.set_state(UserFlow.waiting_for_image)
    await callback.message.edit_text(t(language, "image_prompt"))
    await callback.answer()
