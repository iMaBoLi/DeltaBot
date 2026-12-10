from aiogram.types import InlineKeyboardMarkup,InlineKeyboardButton
from app.i18n import t
def main_menu(language):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(language,"category_images"),callback_data="category:images"),InlineKeyboardButton(text=t(language,"category_tools"),callback_data="category:tools")],
        [InlineKeyboardButton(text=t(language,"category_apps"),callback_data="category:apps"),InlineKeyboardButton(text=t(language,"category_weather"),callback_data="category:weather")],
        [InlineKeyboardButton(text=t(language,"category_settings"),callback_data="category:settings")]
    ])
def category_menu(language,category):
    items={"images":[("button_convert","tool:convert")],"tools":[("button_qr","tool:qr")],"apps":[("button_app_search","tool:app_search")],"weather":[("button_weather","tool:weather")],"settings":[("button_language","menu:language")]}
    rows=[[InlineKeyboardButton(text=t(language,k),callback_data=v)] for k,v in items[category]]
    rows.append([InlineKeyboardButton(text=t(language,"button_back"),callback_data="menu:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
def language_menu(language):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t(language,"language_fa"),callback_data="lang:fa"),InlineKeyboardButton(text=t(language,"language_en"),callback_data="lang:en")],[InlineKeyboardButton(text=t(language,"button_back"),callback_data="category:settings")]])
def format_menu(language,include_icon=False):
    formats=["png","jpg","webp","bmp","gif","tiff"]+(["icon"] if include_icon else [])
    rows=[[InlineKeyboardButton(text=t(language,f"button_{fmt}"),callback_data=f"format:{fmt}")] for fmt in formats]
    rows.append([InlineKeyboardButton(text=t(language,"button_back"),callback_data="menu:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
def admin_menu(language):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(language,"admin_stats"),callback_data="admin:stats"),InlineKeyboardButton(text=t(language,"admin_settings"),callback_data="admin:settings")],
        [InlineKeyboardButton(text=t(language,"admin_texts"),callback_data="admin:texts")],
        [InlineKeyboardButton(text=t(language,"button_back"),callback_data="menu:home")]
    ])
def admin_settings_menu(language):
    labels=[("command_cooldown_seconds","admin_cooldown"),("qr_daily_limit","admin_qr_limit"),("image_daily_limit","admin_image_limit"),("app_search_daily_limit","admin_search_limit"),("weather_daily_limit","admin_weather_limit"),("max_image_size_mb","admin_image_size")]
    rows=[[InlineKeyboardButton(text=t(language,label),callback_data="admin:set:"+key)] for key,label in labels]
    rows.append([InlineKeyboardButton(text=t(language,"button_back"),callback_data="admin:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
def app_results_menu(language,apps):
    rows=[]
    for app in apps[:8]:
        title=(app.get("title") or "App")[:50]
        rows.append([InlineKeyboardButton(text="📲 "+title, url=app["url"])])
    rows.append([InlineKeyboardButton(text=t(language,"button_back"),callback_data="menu:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
