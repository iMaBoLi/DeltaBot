from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from app.i18n import t

def main_menu(language: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(language,"category_images"),callback_data="category:images")],
        [InlineKeyboardButton(text=t(language,"category_tools"),callback_data="category:tools")],
        [InlineKeyboardButton(text=t(language,"category_apps"),callback_data="category:apps")],
        [InlineKeyboardButton(text=t(language,"category_settings"),callback_data="category:settings")],
    ])

def category_menu(language: str, category: str):
    items={
        "images":[("button_convert","tool:convert"),("button_icon","tool:icon")],
        "tools":[("button_qr","tool:qr")],
        "apps":[("button_app_search","tool:app_search")],
        "settings":[("button_language","menu:language")],
    }
    rows=[[InlineKeyboardButton(text=t(language,k),callback_data=v)] for k,v in items[category]]
    rows.append([InlineKeyboardButton(text=t(language,"button_back"),callback_data="menu:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def language_menu(language: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(language,"language_fa"),callback_data="lang:fa"),InlineKeyboardButton(text=t(language,"language_en"),callback_data="lang:en")],
        [InlineKeyboardButton(text=t(language,"button_back"),callback_data="category:settings")]
    ])

def format_menu(language: str):
    formats=["png","jpg","webp","bmp","gif","tiff","icon"]
    rows=[[InlineKeyboardButton(text=t(language,f"button_{fmt}"),callback_data=f"format:{fmt}")] for fmt in formats]
    rows.append([InlineKeyboardButton(text=t(language,"button_back"),callback_data="menu:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def admin_menu(language: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(language,"admin_stats"),callback_data="admin:stats")],
        [InlineKeyboardButton(text=t(language,"admin_limits"),callback_data="admin:limits")],
        [InlineKeyboardButton(text=t(language,"button_back"),callback_data="menu:home")]
    ])

def app_search_results(language: str, query: str):
    from urllib.parse import quote_plus
    q=quote_plus(query.strip())
    sites=[
        ("search_google_play",f"https://play.google.com/store/search?q={q}&c=apps"),
        ("search_apkmirror",f"https://www.apkmirror.com/?s={q}"),
        ("search_apkpure",f"https://apkpure.com/search?q={q}"),
        ("search_uptodown",f"https://en.uptodown.com/android/search/{q}"),
        ("search_fdroid",f"https://f-droid.org/packages/?q={q}"),
        ("search_aptoide",f"https://en.aptoide.com/search?query={q}")
    ]
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t(language,k),url=url)] for k,url in sites])
