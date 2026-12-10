import asyncio,html,secrets
from io import BytesIO
from aiogram import Router,F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message,CallbackQuery,BufferedInputFile
from PIL import Image,ImageOps,UnidentifiedImageError
import qrcode
from google_play_scraper import search as play_search
from app.config import settings
from app.database import check_limit,get_setting
from app.i18n import t
from app.keyboards import format_menu,main_menu,app_results_menu
from app.states import UserFlow
from app.handlers.start import get_language,consume_callback
from app.weather import get_weather,WMO
router=Router()
ALLOWED_FORMATS={"png":"PNG","jpg":"JPEG","webp":"WEBP","bmp":"BMP","gif":"GIF","tiff":"TIFF"}
def generated_name(user_id,ext): return f"{user_id}_{secrets.token_hex(6)}.{ext}"
def weather_description(code,lang):
    en=WMO.get(code,'Unknown')
    fa={0:'آسمان صاف',1:'عمدتاً صاف',2:'نیمه‌ابری',3:'ابری',45:'مه',48:'مه یخ‌زن',51:'نم‌نم باران',53:'باران ریز متوسط',55:'باران ریز شدید',56:'باران یخ‌زن',57:'باران یخ‌زن شدید',61:'باران خفیف',63:'باران متوسط',65:'باران شدید',66:'باران یخ‌زن',67:'باران یخ‌زن شدید',71:'برف خفیف',73:'برف متوسط',75:'برف شدید',77:'دانه‌های برف',80:'رگبار خفیف',81:'رگبار متوسط',82:'رگبار شدید',85:'رگبار برف',86:'رگبار برف شدید',95:'رعدوبرق',96:'رعدوبرق و تگرگ',99:'رعدوبرق و تگرگ شدید'}
    return fa.get(code,en) if lang=='fa' else en
async def animate_status(message,language,keys):
    for key in keys:
        await message.edit_text(t(language,key)); await asyncio.sleep(.15)
async def enforce(user_id,reply_message,action,lang):
    allowed,wait=await check_limit(user_id,action)
    if not allowed:
        await reply_message.answer(t(lang,"limit_daily") if wait==-1 else t(lang,"limit_cooldown",seconds=wait))
    return allowed

@router.message(UserFlow.waiting_for_app_query,F.text)
async def search_apps(message:Message,state:FSMContext):
    lang=await get_language(message.from_user.id); query=message.text.strip()
    if not query or len(query)>100: await message.answer(t(lang,"app_search_invalid")); return
    if not await enforce(message.from_user.id,message,"app_search",lang): return
    status=await message.answer(t(lang,"app_search_working"))
    try:
        results=await asyncio.to_thread(play_search,query,lang=lang,country="us",n_hits=10)
        apps=[]
        for item in results[:8]:
            app_id=item.get("appId")
            if not app_id: continue
            apps.append({"title":item.get("title") or "App","url":f"https://play.google.com/store/apps/details?id={app_id}","developer":item.get("developer",""),"score":item.get("score"),"installs":item.get("installs","")})
        await state.clear()
        if not apps:
            await status.edit_text(t(lang,"app_search_empty"),reply_markup=main_menu(lang)); return
        lines=[t(lang,"app_search_header",query=html.escape(query))]
        for i,app in enumerate(apps,1):
            rating=f"{app['score']:.1f}/5" if isinstance(app["score"],(int,float)) else t(lang,"app_rating_unknown")
            lines.append(f"{i}. <b>{html.escape(app['title'])}</b>\n   {html.escape(app['developer'])} · ⭐ {rating} · {html.escape(str(app['installs']))}")
        await status.edit_text("\n\n".join(lines),reply_markup=app_results_menu(lang,apps),disable_web_page_preview=True)
    except Exception:
        await state.clear(); await status.edit_text(t(lang,"app_search_error"),reply_markup=main_menu(lang))
@router.message(UserFlow.waiting_for_app_query)
async def app_search_non_text(message:Message): await message.answer(t(await get_language(message.from_user.id),"app_search_text_only"))

@router.message(UserFlow.waiting_for_qr_text,F.text)
async def create_qr(message:Message,state:FSMContext):
    lang=await get_language(message.from_user.id); value=message.text.strip()
    if not value or len(value)>2000: await message.answer(t(lang,"qr_invalid")); return
    if not await enforce(message.from_user.id,message,"qr",lang): return
    status=await message.answer(t(lang,"working"))
    try:
        await animate_status(status,lang,("qr_progress_1","qr_progress_2","qr_progress_3"))
        img=qrcode.make(value); out=BytesIO(); img.save(out,format="PNG")
        await message.answer_document(BufferedInputFile(out.getvalue(),filename=generated_name(message.from_user.id,"png")),caption=t(lang,"qr_done"))
        await state.clear(); await status.edit_text(t(lang,"welcome"),reply_markup=main_menu(lang))
    except Exception:
        await state.clear(); await status.edit_text(t(lang,"error_generic"),reply_markup=main_menu(lang))
@router.message(UserFlow.waiting_for_qr_text)
async def qr_non_text(message:Message): await message.answer(t(await get_language(message.from_user.id),"qr_text_only"))

async def ask_format(message,state,file_id):
    lang=await get_language(message.from_user.id); await state.update_data(file_id=file_id); await state.set_state(UserFlow.waiting_for_format)
    await message.answer(t(lang,"format_prompt"),reply_markup=format_menu(lang,include_icon=True))
@router.message(UserFlow.waiting_for_image,F.photo)
async def receive_photo(message:Message,state:FSMContext): await ask_format(message,state,message.photo[-1].file_id)
@router.message(UserFlow.waiting_for_image,F.document)
async def receive_document(message:Message,state:FSMContext):
    doc=message.document
    if not doc.mime_type or not doc.mime_type.startswith("image/"):
        await message.answer(t(await get_language(message.from_user.id),"image_only")); return
    await ask_format(message,state,doc.file_id)
@router.message(UserFlow.waiting_for_image)
async def image_only(message:Message): await message.answer(t(await get_language(message.from_user.id),"image_only"))

@router.callback_query(UserFlow.waiting_for_format,F.data.startswith("format:"))
async def convert_image(callback:CallbackQuery,state:FSMContext):
    await consume_callback(callback); lang=await get_language(callback.from_user.id); target=callback.data.split(":",1)[1]
    if target not in ALLOWED_FORMATS and target!="icon": return
    if not await enforce(callback.from_user.id,callback.message,"image",lang): return
    data=await state.get_data(); fid=data.get("file_id"); await state.clear()
    if not fid:
        await callback.message.edit_text(t(lang,"image_missing"),reply_markup=main_menu(lang)); return
    status=await callback.message.edit_text(t(lang,"working"))
    try:
        await animate_status(status,lang,("icon_progress_1","icon_progress_2","icon_progress_3") if target=="icon" else ("convert_progress_1","convert_progress_2","convert_progress_3"))
        src=BytesIO(); await callback.bot.download(fid,destination=src)
        max_mb=await get_setting('max_image_size_mb',settings.max_image_size_mb)
        if src.tell()>max_mb*1024*1024:
            await status.edit_text(t(lang,"image_too_large"),reply_markup=main_menu(lang)); return
        src.seek(0)
        with Image.open(src) as original:
            try: original.seek(0)
            except EOFError: pass
            image=ImageOps.exif_transpose(original.copy())
            if target=="icon":
                alpha=("A" in image.getbands()) or image.mode in ("P","LA")
                image=image.convert("RGBA" if alpha else "RGB")
                image=ImageOps.fit(image,(512,512),method=Image.Resampling.LANCZOS)
                png=BytesIO(); image.save(png,format="PNG",optimize=True)
                ico=BytesIO(); image.convert("RGBA").save(ico,format="ICO",sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
                await callback.message.answer_document(BufferedInputFile(ico.getvalue(),filename=generated_name(callback.from_user.id,"ico")),caption=t(lang,"icon_done"))
                await callback.message.answer_document(BufferedInputFile(png.getvalue(),filename=generated_name(callback.from_user.id,"png")))
            else:
                out=BytesIO()
                if target=="jpg":
                    if image.mode in ("RGBA","LA","P"):
                        rgba=image.convert("RGBA"); bg=Image.new("RGB",rgba.size,"white"); bg.paste(rgba,mask=rgba.getchannel("A")); image=bg
                    else: image=image.convert("RGB")
                elif target in ("bmp","tiff"): image=image.convert("RGB")
                elif target=="gif": image=image.convert("P",palette=Image.Palette.ADAPTIVE)
                image.save(out,format=ALLOWED_FORMATS[target])
                await callback.message.answer_document(BufferedInputFile(out.getvalue(),filename=generated_name(callback.from_user.id,target)),caption=t(lang,"convert_done",format=target.upper()))
        await status.edit_text(t(lang,"welcome"),reply_markup=main_menu(lang))
    except (UnidentifiedImageError,OSError,ValueError,SyntaxError):
        await status.edit_text(t(lang,"image_invalid"),reply_markup=main_menu(lang))
    except Exception:
        await status.edit_text(t(lang,"error_generic"),reply_markup=main_menu(lang))

@router.callback_query(F.data.startswith("format:"))
async def stale_format_callback(callback:CallbackQuery):
    try: await callback.answer(t(await get_language(callback.from_user.id),"format_already_used"),show_alert=False)
    except Exception: pass

@router.message(UserFlow.waiting_for_weather_city,F.text)
async def weather_city(message:Message,state:FSMContext):
    lang=await get_language(message.from_user.id); city=message.text.strip()
    if not city or len(city)>100: await message.answer(t(lang,"weather_invalid_city")); return
    if not await enforce(message.from_user.id,message,"weather",lang): return
    status=await message.answer(t(lang,"weather_loading"))
    try:
        result=await get_weather(city,lang)
        if not result:
            await state.clear(); await status.edit_text(t(lang,"weather_not_found"),reply_markup=main_menu(lang)); return
        place=result["place"]; data=result["data"]; cur=data["current"]; daily=data["daily"]
        area=", ".join(x for x in [place.get("admin1"),place.get("country")] if x)
        description=weather_description(cur["weather_code"],lang)
        lines=[t(lang,"weather_title",city=html.escape(place["name"]),area=html.escape(area),description=description,localtime=cur["time"],timezone=data.get("timezone",""))]
        lines.append(t(lang,"weather_current",temp=cur["temperature_2m"],feels=cur["apparent_temperature"],humidity=cur["relative_humidity_2m"],cloud=cur["cloud_cover"],pressure=cur["pressure_msl"],wind=cur["wind_speed_10m"],direction=cur["wind_direction_10m"],gust=cur["wind_gusts_10m"],rain=cur["precipitation"]))
        lines.append(t(lang,"weather_sun",sunrise=daily["sunrise"][0].split("T")[-1],sunset=daily["sunset"][0].split("T")[-1],uv=daily["uv_index_max"][0]))
        lines.append(t(lang,"weather_forecast"))
        for i,date in enumerate(daily["time"]):
            lines.append(t(lang,"weather_day",date=date,desc=weather_description(daily["weather_code"][i],lang),high=daily["temperature_2m_max"][i],low=daily["temperature_2m_min"][i],rain=daily["precipitation_probability_max"][i],rainfall=daily["precipitation_sum"][i],windmax=daily["wind_speed_10m_max"][i]))
        await state.clear(); await status.edit_text("\n\n".join(lines),reply_markup=main_menu(lang))
    except Exception:
        await state.clear(); await status.edit_text(t(lang,"weather_error"),reply_markup=main_menu(lang))
@router.message(UserFlow.waiting_for_weather_city)
async def weather_non_text(message:Message): await message.answer(t(await get_language(message.from_user.id),"weather_text_only"))
