import asyncio
import html
from io import BytesIO
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from PIL import Image, ImageOps, UnidentifiedImageError
import qrcode
from app.config import settings
from app.i18n import t
from app.keyboards import format_menu, main_menu, app_search_results
from app.states import UserFlow
from app.handlers.start import get_language, consume_callback

router=Router()
ALLOWED_FORMATS={"png":"PNG","jpg":"JPEG","webp":"WEBP","bmp":"BMP","gif":"GIF","tiff":"TIFF"}

async def animate_status(message:Message,language:str,keys:tuple[str,...]):
    for key in keys:
        await message.edit_text(t(language,key))
        await asyncio.sleep(0.25)

@router.message(UserFlow.waiting_for_app_query,F.text)
async def search_apps(message:Message,state:FSMContext):
    lang=get_language(message.from_user.id)
    query=message.text.strip()
    if not query or len(query)>100:
        await message.answer(t(lang,"app_search_invalid")); return
    await state.clear()
    await message.answer(t(lang,"app_search_results",query=html.escape(query)),reply_markup=app_search_results(lang,query),disable_web_page_preview=True)

@router.message(UserFlow.waiting_for_app_query)
async def app_search_non_text(message:Message):
    await message.answer(t(get_language(message.from_user.id),"app_search_text_only"))

@router.message(UserFlow.waiting_for_qr_text,F.text)
async def create_qr(message:Message,state:FSMContext):
    lang=get_language(message.from_user.id); value=message.text.strip()
    if not value or len(value)>2000:
        await message.answer(t(lang,"qr_invalid")); return
    status=await message.answer(t(lang,"working"))
    try:
        await animate_status(status,lang,("qr_progress_1","qr_progress_2","qr_progress_3"))
        image=qrcode.make(value); output=BytesIO(); image.save(output,format="PNG")
        await message.answer_document(BufferedInputFile(output.getvalue(),filename="deltabot-qr.png"),caption=t(lang,"qr_done"))
        await state.clear(); await status.edit_text(t(lang,"welcome"),reply_markup=main_menu(lang))
    except Exception:
        await state.clear(); await status.edit_text(t(lang,"error_generic"),reply_markup=main_menu(lang))

@router.message(UserFlow.waiting_for_qr_text)
async def qr_non_text(message:Message):
    await message.answer(t(get_language(message.from_user.id),"qr_text_only"))

async def ask_format(message:Message,state:FSMContext,file_id:str):
    lang=get_language(message.from_user.id)
    await state.update_data(file_id=file_id); await state.set_state(UserFlow.waiting_for_format)
    await message.answer(t(lang,"format_prompt"),reply_markup=format_menu(lang))

@router.message(UserFlow.waiting_for_image,F.photo)
async def receive_photo(message:Message,state:FSMContext):
    await ask_format(message,state,message.photo[-1].file_id)

@router.message(UserFlow.waiting_for_image,F.document)
async def receive_document(message:Message,state:FSMContext):
    doc=message.document
    if not doc.mime_type or not doc.mime_type.startswith("image/"):
        await message.answer(t(get_language(message.from_user.id),"image_only")); return
    await ask_format(message,state,doc.file_id)

@router.message(UserFlow.waiting_for_image)
async def image_only(message:Message):
    await message.answer(t(get_language(message.from_user.id),"image_only"))

@router.callback_query(UserFlow.waiting_for_format,F.data.startswith("format:"))
async def convert_image(callback:CallbackQuery,state:FSMContext):
    lang=get_language(callback.from_user.id); target=callback.data.split(":",1)[1]
    await consume_callback(callback)
    if target not in ALLOWED_FORMATS and target!="icon":
        await callback.message.answer(t(lang,"error_generic")); return
    data=await state.get_data(); file_id=data.get("file_id")
    await state.clear()
    if not file_id:
        await callback.message.answer(t(lang,"image_missing")); return
    status=await callback.message.answer(t(lang,"working"))
    try:
        progress=("icon_progress_1","icon_progress_2","icon_progress_3") if target=="icon" else ("convert_progress_1","convert_progress_2","convert_progress_3")
        await animate_status(status,lang,progress)
        source=BytesIO(); await callback.bot.download(file_id,destination=source)
        if source.tell()>settings.max_image_size_mb*1024*1024:
            await status.edit_text(t(lang,"image_too_large")); return
        source.seek(0)
        with Image.open(source) as original:
            try: original.seek(0)
            except EOFError: pass
            image=ImageOps.exif_transpose(original.copy()); output=BytesIO()
            if target=="icon":
                alpha=("A" in image.getbands()) or image.mode in ("P","LA")
                image=image.convert("RGBA" if alpha else "RGB")
                image=ImageOps.fit(image,(512,512),method=Image.Resampling.LANCZOS,centering=(0.5,0.5))
                image.save(output,format="PNG",optimize=True)
                filename="deltabot-app-icon-512.png"; caption=t(lang,"icon_done")
            else:
                if target=="jpg":
                    if image.mode in ("RGBA","LA","P"):
                        rgba=image.convert("RGBA"); bg=Image.new("RGB",rgba.size,"white")
                        bg.paste(rgba,mask=rgba.getchannel("A")); image=bg
                    else: image=image.convert("RGB")
                elif target in ("bmp","tiff"): image=image.convert("RGB")
                elif target=="gif": image=image.convert("P",palette=Image.Palette.ADAPTIVE)
                image.save(output,format=ALLOWED_FORMATS[target])
                filename=f"converted.{target}"; caption=t(lang,"convert_done",format=target.upper())
        await callback.message.answer_document(BufferedInputFile(output.getvalue(),filename=filename),caption=caption)
        await status.edit_text(t(lang,"welcome"),reply_markup=main_menu(lang))
    except (UnidentifiedImageError,OSError,ValueError,SyntaxError):
        await status.edit_text(t(lang,"image_invalid"),reply_markup=main_menu(lang))
    except Exception:
        await status.edit_text(t(lang,"error_generic"),reply_markup=main_menu(lang))


@router.callback_query(F.data.startswith("format:"))
async def stale_format_callback(callback: CallbackQuery):
    # A format button may have been tapped twice while the first request cleared the FSM.
    try:
        await callback.answer(t(get_language(callback.from_user.id), "format_already_used"), show_alert=False)
    except Exception:
        pass
