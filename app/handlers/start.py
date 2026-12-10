from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from app.config import settings
from app.i18n import t
from app.keyboards import main_menu,language_menu,category_menu,admin_menu
from app.states import UserFlow
from app.database import get_stats

router=Router()
user_languages:dict[int,str]={}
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

@router.message(Command("admin"))
async def admin_handler(message:Message,state:FSMContext):
    if message.from_user.id not in settings.admins:
        await message.answer(t(get_language(message.from_user.id),"admin_denied")); return
    await state.clear()
    lang=get_language(message.from_user.id)
    await message.answer(t(lang,"admin_title"),reply_markup=admin_menu(lang))

@router.callback_query(F.data.startswith("category:"))
async def category_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=get_language(callback.from_user.id)
    category=callback.data.split(":",1)[1]
    if category not in {"images","tools","apps","settings"}: return
    await state.clear()
    await callback.message.edit_text(t(lang,f"category_{category}_prompt"),reply_markup=category_menu(lang,category))

@router.callback_query(F.data=="menu:language")
async def language_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=get_language(callback.from_user.id); await state.clear()
    await callback.message.edit_text(t(lang,"choose_language"),reply_markup=language_menu(lang))

@router.callback_query(F.data.startswith("lang:"))
async def set_language_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=callback.data.split(":",1)[1]
    if lang not in {"fa","en"}: return
    user_languages[callback.from_user.id]=lang; await state.clear()
    await callback.message.edit_text(t(lang,"language_saved"),reply_markup=main_menu(lang))

@router.callback_query(F.data=="menu:home")
async def home_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); await state.clear(); lang=get_language(callback.from_user.id)
    await callback.message.edit_text(t(lang,"welcome"),reply_markup=main_menu(lang))

@router.callback_query(F.data=="tool:qr")
async def qr_start_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=get_language(callback.from_user.id); await state.set_state(UserFlow.waiting_for_qr_text)
    await callback.message.edit_text(t(lang,"qr_prompt"))

@router.callback_query(F.data.in_({"tool:convert","tool:icon"}))
async def convert_start_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=get_language(callback.from_user.id)
    await state.clear(); await state.update_data(output_mode=callback.data.split(":")[1])
    await state.set_state(UserFlow.waiting_for_image)
    await callback.message.edit_text(t(lang,"image_prompt"))

@router.callback_query(F.data=="tool:app_search")
async def app_search_start_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=get_language(callback.from_user.id); await state.set_state(UserFlow.waiting_for_app_query)
    await callback.message.edit_text(t(lang,"app_search_prompt"))

@router.callback_query(F.data.startswith("admin:"))
async def admin_actions(callback:CallbackQuery):
    await consume_callback(callback)
    if callback.from_user.id not in settings.admins:
        await callback.answer(t(get_language(callback.from_user.id),"admin_denied"),show_alert=True); return
    lang=get_language(callback.from_user.id); action=callback.data.split(":",1)[1]
    if action=="stats":
        users,events,today=await get_stats()
        msg=t(lang,"admin_stats_text",users=users,events=events,today=today)
    elif action=="limits":
        msg=t(lang,"admin_limits_text",cooldown=settings.command_cooldown_seconds,qr=settings.qr_daily_limit,image=settings.image_daily_limit,apps=settings.app_search_daily_limit)
    else: return
    await callback.message.edit_text(msg,reply_markup=admin_menu(lang))
