import json
from datetime import datetime, timedelta, timezone
from sqlalchemy import BigInteger, DateTime, Integer, String, Text, select, func
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from aiogram import BaseMiddleware
from aiogram.types import Update
from app.config import settings

engine=create_async_engine(settings.sqlalchemy_url,pool_pre_ping=True)
Session=async_sessionmaker(engine,expire_on_commit=False)
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__="users"
    user_id: Mapped[int]=mapped_column(BigInteger,primary_key=True)
    username: Mapped[str|None]=mapped_column(String(255),nullable=True)
    first_name: Mapped[str|None]=mapped_column(String(255),nullable=True)
    last_name: Mapped[str|None]=mapped_column(String(255),nullable=True)
    language: Mapped[str]=mapped_column(String(8),default="fa")
    first_seen: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
    last_seen: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
class Event(Base):
    __tablename__="events"
    id: Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True)
    user_id: Mapped[int]=mapped_column(BigInteger,index=True)
    event_type: Mapped[str]=mapped_column(String(40),index=True)
    action: Mapped[str]=mapped_column(String(80),default="activity",index=True)
    details: Mapped[str]=mapped_column(Text,default="{}")
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),index=True)
class BotSetting(Base):
    __tablename__="bot_settings"
    key: Mapped[str]=mapped_column(String(120),primary_key=True)
    value: Mapped[str]=mapped_column(Text)
class LocaleOverride(Base):
    __tablename__="locale_overrides"
    id: Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True)
    language: Mapped[str]=mapped_column(String(8),index=True)
    key: Mapped[str]=mapped_column(String(120),index=True)
    value: Mapped[str]=mapped_column(Text)

async def init_db():
    async with engine.begin() as conn: await conn.run_sync(Base.metadata.create_all)

async def log_update(update):
    user=None; event_type="update"; action="activity"; details={}
    if update.message:
        if not update.message.chat or update.message.chat.type!="private": return
        user=update.message.from_user; event_type="message"; action="message"
        details={"text":update.message.text or update.message.caption,"photo":bool(update.message.photo),"document":({"file_name":update.message.document.file_name,"mime_type":update.message.document.mime_type,"file_size":update.message.document.file_size} if update.message.document else None)}
    elif update.callback_query:
        user=update.callback_query.from_user
        if update.callback_query.message and getattr(update.callback_query.message,"chat",None) and update.callback_query.message.chat.type!="private": return
        event_type="callback"; action=update.callback_query.data or "callback"; details={"data":update.callback_query.data}
    if not user: return
    now=datetime.now(timezone.utc)
    async with Session() as session:
        existing=await session.get(User,user.id)
        if existing:
            existing.username=user.username; existing.first_name=user.first_name; existing.last_name=user.last_name; existing.last_seen=now
        else:
            session.add(User(user_id=user.id,username=user.username,first_name=user.first_name,last_name=user.last_name,language=settings.default_language,first_seen=now,last_seen=now))
        session.add(Event(user_id=user.id,event_type=event_type,action=action,details=json.dumps(details,ensure_ascii=False,default=str),created_at=now))
        await session.commit()

class ActivityMiddleware(BaseMiddleware):
    async def __call__(self,handler,event,data):
        update=event if isinstance(event,Update) else data.get("event_update")
        if update:
            try: await log_update(update)
            except Exception: pass
            if update.message and update.message.chat.type!="private": return None
            if update.callback_query and update.callback_query.message and getattr(update.callback_query.message,"chat",None) and update.callback_query.message.chat.type!="private":
                await update.callback_query.answer("This bot works in private chats only.")
                return None
        return await handler(event,data)

async def get_setting(key,default):
    async with Session() as session:
        row=await session.get(BotSetting,key)
        if row is None: return default
        try: return int(row.value)
        except (TypeError,ValueError): return row.value
async def set_setting(key,value):
    async with Session() as session:
        row=await session.get(BotSetting,key)
        if row: row.value=str(value)
        else: session.add(BotSetting(key=key,value=str(value)))
        await session.commit()
async def get_user_language(user_id):
    async with Session() as session:
        user=await session.get(User,user_id)
        return user.language if user and user.language in {"fa","en"} else settings.default_language
async def set_user_language(user_id,language):
    async with Session() as session:
        user=await session.get(User,user_id)
        if user: user.language=language
        else: session.add(User(user_id=user_id,language=language,first_seen=datetime.now(timezone.utc),last_seen=datetime.now(timezone.utc)))
        await session.commit()
async def get_locale_override(language,key):
    async with Session() as session:
        row=await session.scalar(select(LocaleOverride).where(LocaleOverride.language==language,LocaleOverride.key==key).order_by(LocaleOverride.id.desc()))
        return row.value if row else None
async def set_locale_override(language,key,value):
    async with Session() as session:
        row=await session.scalar(select(LocaleOverride).where(LocaleOverride.language==language,LocaleOverride.key==key).order_by(LocaleOverride.id.desc()))
        if row: row.value=value
        else: session.add(LocaleOverride(language=language,key=key,value=value))
        await session.commit()
async def check_limit(user_id:int,action:str):
    if user_id in settings.admins: return True,0
    defaults={"qr":settings.qr_daily_limit,"image":settings.image_daily_limit,"app_search":settings.app_search_daily_limit,"weather":settings.weather_daily_limit}
    limit=await get_setting(action+"_daily_limit",defaults.get(action,10))
    cooldown=await get_setting("command_cooldown_seconds",settings.command_cooldown_seconds)
    now=datetime.now(timezone.utc); since=now-timedelta(hours=24)
    async with Session() as session:
        last=await session.scalar(select(func.max(Event.created_at)).where(Event.user_id==user_id,Event.action=="use:"+action))
        if last:
            if last.tzinfo is None: last=last.replace(tzinfo=timezone.utc)
            elapsed=(now-last).total_seconds()
            if elapsed<cooldown: return False,max(1,int(cooldown-elapsed+0.99))
        count=await session.scalar(select(func.count()).select_from(Event).where(Event.user_id==user_id,Event.action=="use:"+action,Event.created_at>=since))
        if count>=limit: return False,-1
        session.add(Event(user_id=user_id,event_type="usage",action="use:"+action,details="{}",created_at=now)); await session.commit()
    return True,0
async def get_stats():
    async with Session() as session:
        users=await session.scalar(select(func.count()).select_from(User)) or 0
        events=await session.scalar(select(func.count()).select_from(Event)) or 0
        today=await session.scalar(select(func.count()).select_from(Event).where(Event.created_at>=datetime.now(timezone.utc)-timedelta(hours=24))) or 0
        return users,events,today
