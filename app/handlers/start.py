from aiogram import Router,F
from aiogram.filters import CommandStart,Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message,CallbackQuery,ReplyKeyboardRemove
from app.config import settings
from app.i18n import t,OVERRIDES
from app.keyboards import main_menu,language_menu,category_menu,admin_menu,admin_settings_menu
from app.states import UserFlow
from app.database import get_stats,get_user_language,set_user_language,get_setting,set_setting,Session,LocaleOverride
from sqlalchemy import select
router=Router()
async def get_language(user_id): return await get_user_language(user_id)
async def consume_callback(callback):
    try: await callback.answer()
    except Exception: pass
def is_admin(user_id): return user_id in settings.admins

@router.message(CommandStart())
@router.message(Command("menu"))
async def start_handler(message:Message,state:FSMContext):
    await state.clear(); lang=await get_language(message.from_user.id)
    await message.answer("\u2063",reply_markup=ReplyKeyboardRemove())
    await message.answer(t(lang,"welcome"),reply_markup=main_menu(lang))

@router.message(Command("admin"))
async def admin_handler(message:Message,state:FSMContext):
    if not is_admin(message.from_user.id):
        await message.answer(t(await get_language(message.from_user.id),"admin_denied")); return
    await state.clear(); lang=await get_language(message.from_user.id)
    await message.answer(t(lang,"admin_title"),reply_markup=admin_menu(lang))

@router.callback_query(F.data.startswith("category:"))
async def category_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=await get_language(callback.from_user.id)
    category=callback.data.split(":",1)[1]
    if category not in {"images","tools","apps","settings","weather"}: return
    await state.clear()
    await callback.message.edit_text(t(lang,f"category_{category}_prompt"),reply_markup=category_menu(lang,category))

@router.callback_query(F.data=="menu:language")
async def language_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=await get_language(callback.from_user.id); await state.clear()
    await callback.message.edit_text(t(lang,"choose_language"),reply_markup=language_menu(lang))

@router.callback_query(F.data.startswith("lang:"))
async def set_language_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=callback.data.split(":",1)[1]
    if lang not in {"fa","en"}: return
    await set_user_language(callback.from_user.id,lang); await state.clear()
    await callback.message.edit_text(t(lang,"language_saved"),reply_markup=main_menu(lang))

@router.callback_query(F.data=="menu:home")
async def home_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); await state.clear(); lang=await get_language(callback.from_user.id)
    await callback.message.edit_text(t(lang,"welcome"),reply_markup=main_menu(lang))

@router.callback_query(F.data=="tool:qr")
async def qr_start_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=await get_language(callback.from_user.id); await state.set_state(UserFlow.waiting_for_qr_text)
    await callback.message.edit_text(t(lang,"qr_prompt"))

@router.callback_query(F.data=="tool:convert")
async def convert_start_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=await get_language(callback.from_user.id)
    await state.clear(); await state.set_state(UserFlow.waiting_for_image)
    await callback.message.edit_text(t(lang,"image_prompt"))

@router.callback_query(F.data=="tool:app_search")
async def app_search_start_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=await get_language(callback.from_user.id); await state.set_state(UserFlow.waiting_for_app_query)
    await callback.message.edit_text(t(lang,"app_search_prompt"))

@router.callback_query(F.data=="tool:weather")
async def weather_start_handler(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=await get_language(callback.from_user.id); await state.set_state(UserFlow.waiting_for_weather_city)
    await callback.message.edit_text(t(lang,"weather_prompt"))

@router.callback_query(F.data.startswith("admin:"))
async def admin_actions(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback)
    if not is_admin(callback.from_user.id): return
    lang=await get_language(callback.from_user.id); action=callback.data.split(":",1)[1]
    if action=="stats":
        users,events,today=await get_stats(); msg=t(lang,"admin_stats_text",users=users,events=events,today=today)
        await callback.message.edit_text(msg,reply_markup=admin_menu(lang))
    elif action=="settings":
        await callback.message.edit_text(t(lang,"admin_settings_title"),reply_markup=admin_settings_menu(lang))
    elif action=="texts":
        await state.set_state(UserFlow.waiting_for_admin_text)
        await callback.message.edit_text(t(lang,"admin_texts_prompt"))
    elif action=="home":
        await callback.message.edit_text(t(lang,"admin_title"),reply_markup=admin_menu(lang))
    elif action.startswith("set:"):
        key=action.split(":",1)[1]
        allowed={"command_cooldown_seconds","qr_daily_limit","image_daily_limit","app_search_daily_limit","weather_daily_limit","max_image_size_mb"}
        if key not in allowed: return
        await state.set_state(UserFlow.waiting_for_admin_value); await state.update_data(setting_key=key)
        current=await get_setting(key,getattr(settings,key))
        await callback.message.edit_text(t(lang,"admin_value_prompt",key=key,value=current))

@router.message(UserFlow.waiting_for_admin_value,F.text)
async def save_admin_value(message:Message,state:FSMContext):
    if not is_admin(message.from_user.id): await state.clear(); return
    data=await state.get_data(); key=data.get("setting_key")
    try: value=int(message.text.strip())
    except ValueError:
        await message.answer(t(await get_language(message.from_user.id),"admin_invalid_number")); return
    if value<0 or value>100000:
        await message.answer(t(await get_language(message.from_user.id),"admin_invalid_number")); return
    await set_setting(key,value); await state.clear(); lang=await get_language(message.from_user.id)
    await message.answer(t(lang,"admin_saved",key=key,value=value),reply_markup=admin_settings_menu(lang))

@router.message(UserFlow.waiting_for_admin_text,F.text)
async def save_admin_text(message:Message,state:FSMContext):
    if not is_admin(message.from_user.id): await state.clear(); return
    raw=message.text.strip()
    try:
        head,value=raw.split("|",1); language,key=head.split(":",1)
        if language not in {"fa","en"} or not key.strip() or len(key)>120 or len(value)>3500: raise ValueError
    except ValueError:
        await message.answer(t(await get_language(message.from_user.id),"admin_text_format")); return
    async with Session() as session:
        row=await session.scalar(select(LocaleOverride).where(LocaleOverride.language==language,LocaleOverride.key==key.strip()).order_by(LocaleOverride.id.desc()))
        if row: row.value=value.strip()
        else: session.add(LocaleOverride(language=language,key=key.strip(),value=value.strip()))
        await session.commit()
    OVERRIDES[(language,key.strip())]=value.strip(); await state.clear()
    await message.answer(t(await get_language(message.from_user.id),"admin_text_saved",key=key.strip()),reply_markup=admin_menu(await get_language(message.from_user.id)))
