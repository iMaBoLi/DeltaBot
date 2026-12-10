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

async def init_db():
    async with engine.begin() as conn: await conn.run_sync(Base.metadata.create_all)

async def log_update(update):
    user=None; event_type="update"; action="activity"; details={}
    if update.message:
        user=update.message.from_user; event_type="message"
        details={"text":update.message.text or update.message.caption,"photo":bool(update.message.photo),"document":({"file_name":update.message.document.file_name,"mime_type":update.message.document.mime_type,"file_size":update.message.document.file_size} if update.message.document else None)}
        action="message"
    elif update.callback_query:
        user=update.callback_query.from_user; event_type="callback"; action=update.callback_query.data or "callback"
        details={"data":update.callback_query.data}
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
        return await handler(event,data)

async def check_limit(user_id:int,action:str):
    if user_id in settings.admins: return True,0
    now=datetime.now(timezone.utc)
    limits={"qr":settings.qr_daily_limit,"image":settings.image_daily_limit,"app_search":settings.app_search_daily_limit}
    limit=limits.get(action,10)
    async with Session() as session:
        since=now-timedelta(hours=24)
        last=await session.scalar(select(func.max(Event.created_at)).where(Event.user_id==user_id,Event.action=="use:"+action))
        if last:
            if last.tzinfo is None: last=last.replace(tzinfo=timezone.utc)
            elapsed=(now-last).total_seconds()
            if elapsed<settings.command_cooldown_seconds: return False,max(1,int(settings.command_cooldown_seconds-elapsed+0.99))
        count=await session.scalar(select(func.count()).select_from(Event).where(Event.user_id==user_id,Event.action=="use:"+action,Event.created_at>=since))
        if count>=limit: return False,-1
        session.add(Event(user_id=user_id,event_type="usage",action="use:"+action,details="{}",created_at=now))
        await session.commit()
    return True,0

async def get_stats():
    async with Session() as session:
        users=await session.scalar(select(func.count()).select_from(User)) or 0
        events=await session.scalar(select(func.count()).select_from(Event)) or 0
        today=await session.scalar(select(func.count()).select_from(Event).where(Event.created_at>=datetime.now(timezone.utc)-timedelta(hours=24))) or 0
        return users,events,today
