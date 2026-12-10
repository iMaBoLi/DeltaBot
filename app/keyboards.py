from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def main_menu(language: str) -> InlineKeyboardMarkup:
    labels = {
        "fa": ("🔳 ساخت QR کد", "🖼 تبدیل فرمت تصویر", "🌐 زبان"),
        "en": ("🔳 Create QR code", "🖼 Convert image", "🌐 Language"),
    }
    qr, convert, lang = labels.get(language, labels["fa"])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=qr, callback_data="tool:qr")],
        [InlineKeyboardButton(text=convert, callback_data="tool:convert")],
        [InlineKeyboardButton(text=lang, callback_data="menu:language")],
    ])


def language_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇮🇷 فارسی", callback_data="lang:fa"),
         InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en")],
        [InlineKeyboardButton(text="↩️", callback_data="menu:home")],
    ])


def back_menu(language: str) -> InlineKeyboardMarkup:
    label = "↩️ بازگشت" if language == "fa" else "↩️ Back"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data="menu:home")]
    ])


def format_menu(language: str) -> InlineKeyboardMarkup:
    formats = ["PNG", "JPG", "WEBP", "BMP", "GIF", "TIFF"]
    rows = []
    for start in range(0, len(formats), 3):
        rows.append([
            InlineKeyboardButton(text=f" {fmt} ", callback_data=f"format:{fmt.lower()}")
            for fmt in formats[start:start + 3]
        ])
    rows.append([InlineKeyboardButton(
        text="↩️ بازگشت" if language == "fa" else "↩️ Back",
        callback_data="menu:home"
    )])
    return InlineKeyboardMarkup(inline_keyboard=rows)
