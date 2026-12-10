from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from app.config import settings
from app.i18n import t
from app.keyboards import main_menu, language_menu, category_menu
from app.states import UserFlow
router=Router()
user_languages: dict[int,str]={}
def get_language(user_id:int)->str:
    default=settings.default_language if settings.default_language in {"fa","en"} else "fa"
    return user_languages.get(user_id,default)
async def consume_callback(callback:CallbackQuery):
    try: await callback.answer()
    except Exception: pass
@router.message(CommandStart())
@router.message(Command("menu"))
async def start_handler(message:Message,state:FSMContext):
    await state.clear()
    lang=get_language(message.from_user.id)
    await message.answer(t(lang,"welcome"),reply_markup=main_menu(lang))
def is_menu_text(value):
    if not value: return False
    keys=["category_images","category_tools","category_apps","category_settings","button_back","button_language","language_fa","language_en","button_qr","button_convert","button_icon","button_app_search"]
    keys += [f"button_{fmt}" for fmt in ("png","jpg","webp","bmp","gif","tiff")]
    return any(value.strip()==t(lang,key) for lang in ("fa","en") for key in keys)

@router.message(F.text.func(is_menu_text))
async def bottom_menu_handler(message:Message,state:FSMContext):
    uid=message.from_user.id; lang=get_language(uid); value=message.text.strip()
    categories={"images":"category_images","tools":"category_tools","apps":"category_apps","settings":"category_settings"}
    for category,key in categories.items():
        if value==t(lang,key):
            await state.clear()
            await message.answer(t(lang,f"category_{category}_prompt"),reply_markup=category_menu(lang,category)); return
    if value==t(lang,"button_back"):
        await state.clear(); await message.answer(t(lang,"welcome"),reply_markup=main_menu(lang)); return
    if value==t(lang,"button_language"):
        await state.clear(); await message.answer(t(lang,"choose_language"),reply_markup=language_menu(lang)); return
    if value in (t(lang,"language_fa"),t(lang,"language_en")):
        selected="fa" if value==t(lang,"language_fa") else "en"; user_languages[uid]=selected
        await state.clear(); await message.answer(t(selected,"language_saved"),reply_markup=main_menu(selected)); return
    if value==t(lang,"button_qr"):
        await state.set_state(UserFlow.waiting_for_qr_text); await message.answer(t(lang,"qr_prompt")); return
    if value==t(lang,"button_convert"):
        await state.set_state(UserFlow.waiting_for_image); await state.update_data(output_mode="convert"); await message.answer(t(lang,"image_prompt")); return
    if value==t(lang,"button_icon"):
        await state.set_state(UserFlow.waiting_for_image); await state.update_data(output_mode="icon"); await message.answer(t(lang,"image_prompt")); return
    if value==t(lang,"button_app_search"):
        await state.set_state(UserFlow.waiting_for_app_query); await message.answer(t(lang,"app_search_prompt")); return
