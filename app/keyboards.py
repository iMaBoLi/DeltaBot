from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from app.i18n import t

def _keyboard(rows):
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=x) for x in row] for row in rows],resize_keyboard=True,is_persistent=True,input_field_placeholder="انتخاب کن...")

def main_menu(language):
    return _keyboard([[t(language,"category_images"),t(language,"category_tools")],[t(language,"category_apps"),t(language,"category_settings")]])

def category_menu(language,category):
    items={"images":[[t(language,"button_convert")],[t(language,"button_icon")]],"tools":[[t(language,"button_qr")]],"apps":[[t(language,"button_app_search")]],"settings":[[t(language,"button_language")]]}
    return _keyboard(items[category]+[[t(language,"button_back")]])

def language_menu(language):
    return _keyboard([[t(language,"language_fa"),t(language,"language_en")],[t(language,"button_back")]])

def format_menu(language):
    return _keyboard([[t(language,"button_png"),t(language,"button_jpg")],[t(language,"button_webp"),t(language,"button_bmp")],[t(language,"button_gif"),t(language,"button_tiff")],[t(language,"button_icon")],[t(language,"button_back")]])

def app_search_results(language,query):
    from urllib.parse import quote_plus
    q=quote_plus(query.strip())
    sites=[("search_google_play",f"https://play.google.com/store/search?q={q}&c=apps"),("search_apkmirror",f"https://www.apkmirror.com/?s={q}"),("search_apkpure",f"https://apkpure.com/search?q={q}"),("search_uptodown",f"https://en.uptodown.com/android/search/{q}"),("search_fdroid",f"https://f-droid.org/packages/?q={q}"),("search_aptoide",f"https://en.aptoide.com/search?query={q}")]
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t(language,k),url=u)] for k,u in sites])
