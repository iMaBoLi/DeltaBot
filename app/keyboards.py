from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from app.i18n import t

def main_menu(language: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(language, "button_qr"), callback_data="tool:qr")],
        [InlineKeyboardButton(text=t(language, "button_convert"), callback_data="tool:convert")],
        [InlineKeyboardButton(text=t(language, "button_language"), callback_data="menu:language")],
    ])

def language_menu(language: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(language, "language_fa"), callback_data="lang:fa"), InlineKeyboardButton(text=t(language, "language_en"), callback_data="lang:en")],
        [InlineKeyboardButton(text=t(language, "button_back"), callback_data="menu:home")],
    ])

def format_menu(language: str) -> InlineKeyboardMarkup:
    formats = ["png", "jpg", "webp", "bmp", "gif", "tiff", "icon"]
    rows = [[InlineKeyboardButton(text=t(language, f"button_{fmt}"), callback_data=f"format:{fmt}") for fmt in formats[i:i+2]] for i in range(0, len(formats), 2)]
    rows.append([InlineKeyboardButton(text=t(language, "button_back"), callback_data="menu:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
