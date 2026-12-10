from io import BytesIO

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from PIL import Image, UnidentifiedImageError
import qrcode

from app.config import settings
from app.i18n import t
from app.keyboards import format_menu, main_menu
from app.states import UserFlow
from app.handlers.start import get_language

router = Router()
ALLOWED_FORMATS = {"png": "PNG", "jpg": "JPEG", "webp": "WEBP", "bmp": "BMP", "gif": "GIF", "tiff": "TIFF"}


@router.message(UserFlow.waiting_for_qr_text, F.text)
async def create_qr(message: Message, state: FSMContext):
    language = get_language(message.from_user.id)
    value = message.text.strip()
    if not value or len(value) > 2000:
        await message.answer(t(language, "qr_invalid"))
        return

    image = qrcode.make(value)
    output = BytesIO()
    image.save(output, format="PNG")
    document = BufferedInputFile(output.getvalue(), filename="deltabot-qr.png")
    await message.answer_document(document=document, caption=t(language, "qr_done"))
    await state.clear()
    await message.answer(t(language, "welcome"), reply_markup=main_menu(language))


@router.message(UserFlow.waiting_for_qr_text)
async def qr_non_text(message: Message):
    await message.answer(t(get_language(message.from_user.id), "qr_text_only"))


async def ask_format(message: Message, state: FSMContext, file_id: str):
    language = get_language(message.from_user.id)
    await state.update_data(file_id=file_id)
    await state.set_state(UserFlow.waiting_for_format)
    await message.answer(t(language, "format_prompt"), reply_markup=format_menu(language))


@router.message(UserFlow.waiting_for_image, F.photo)
async def receive_photo(message: Message, state: FSMContext):
    await ask_format(message, state, message.photo[-1].file_id)


@router.message(UserFlow.waiting_for_image, F.document)
async def receive_document(message: Message, state: FSMContext):
    document = message.document
    if not document.mime_type or not document.mime_type.startswith("image/"):
        await message.answer(t(get_language(message.from_user.id), "image_only"))
        return
    await ask_format(message, state, document.file_id)


@router.message(UserFlow.waiting_for_image)
async def image_only(message: Message):
    await message.answer(t(get_language(message.from_user.id), "image_only"))


@router.callback_query(UserFlow.waiting_for_format, F.data.startswith("format:"))
async def convert_image(callback: CallbackQuery, state: FSMContext):
    language = get_language(callback.from_user.id)
    target = callback.data.split(":", 1)[1]
    if target not in ALLOWED_FORMATS:
        await callback.answer(t(language, "error_generic"), show_alert=True)
        return

    data = await state.get_data()
    file_id = data.get("file_id")
    if not file_id:
        await state.clear()
        await callback.message.edit_text(t(language, "image_missing"), reply_markup=main_menu(language))
        await callback.answer()
        return

    try:
        source = BytesIO()
        await callback.bot.download(file_id, destination=source)
        if source.tell() > settings.max_image_size_mb * 1024 * 1024:
            await callback.message.answer(t(language, "image_too_large"))
            await state.clear()
            await callback.answer()
            return
        source.seek(0)

        with Image.open(source) as original:
            image = original.copy()
            output = BytesIO()
            if target == "jpg":
                if image.mode in ("RGBA", "LA", "P"):
                    image = image.convert("RGBA")
                    background = Image.new("RGB", image.size, "white")
                    background.paste(image, mask=image.getchannel("A"))
                    image = background
                else:
                    image = image.convert("RGB")
            elif target in ("bmp", "tiff"):
                image = image.convert("RGB")
            elif target == "gif":
                image = image.convert("P", palette=Image.Palette.ADAPTIVE)
            image.save(output, format=ALLOWED_FORMATS[target])

        document = BufferedInputFile(output.getvalue(), filename=f"converted.{target}")
        await callback.message.answer_document(
            document=document,
            caption=t(language, "convert_done", format=target.upper()),
        )
        await state.clear()
        await callback.message.answer(t(language, "welcome"), reply_markup=main_menu(language))
    except (UnidentifiedImageError, OSError, ValueError):
        await callback.message.answer(t(language, "image_invalid"))
        await state.clear()
    except Exception:
        await callback.message.answer(t(language, "error_generic"))
        await state.clear()
    await callback.answer()
