"""Patients use WebApp only. The bot delivers onboarding and notifications."""
import html
import os
from aiogram.types import FSInputFile
from aiogram import Router, F
from aiogram.filters import CommandStart, Command, CommandObject
from aiogram.types import Message, CallbackQuery
import config, db, services as sv
from localization import OPEN, WELCOME, MORE
from keyboards import kb, web_btn, webapp_url
router=Router()
async def open_app(m, intro=False, ref=None):
    if m.chat.type!='private': return
    u=m.from_user
    await db.upsert_user(u.id,u.username,u.full_name,ref)
    await db.update_user(u.id,blocked_bot=0)
    lang=(await db.get_user(u.id))['lang'] or 'uz'
    markup=kb([web_btn(OPEN.get(lang,OPEN['uz']),webapp_url(lang))])
    caption=await db.get_setting('start_text','')
    if not caption or caption==WELCOME['uz']: caption=WELCOME.get(lang,WELCOME['uz'])
    video=await db.get_setting('start_video',config.MEDIA.get('intro_video',''))
    if intro and video:
        try:
            source=FSInputFile(os.path.join(config.MEDIA_DIR,os.path.basename(video))) if video.startswith('/media/') else video
            await m.answer_video(source,caption=html.escape(caption)[:900],reply_markup=markup); return
        except Exception:
            sv.log.exception('Intro video failed')
    await m.answer(html.escape(caption)+'\n'+MORE.get(lang,MORE['uz']),reply_markup=markup)
@router.message(CommandStart())
async def start(m:Message,command:CommandObject):
    ref=None
    if command.args and command.args.startswith('ref'):
        try: ref=int(command.args[3:])
        except ValueError: pass
    await open_app(m,True,ref)
@router.message(Command('menu'))
async def menu(m:Message): await open_app(m)
@router.message(F.contact)
async def contact(m:Message):
    # Old keyboard / verified Telegram contact only.
    if m.chat.type!='private' or m.contact.user_id!=m.from_user.id: return
    await db.upsert_user(m.from_user.id,m.from_user.username,m.from_user.full_name)
    await db.update_user(m.from_user.id,phone='+'+m.contact.phone_number.lstrip('+'))
    await open_app(m)
@router.message()
async def fallback(m:Message): await open_app(m)
@router.callback_query()
async def old_callback(c:CallbackQuery):
    await c.answer('Iltimos, /start orqali WebAppni oching.',show_alert=True)
