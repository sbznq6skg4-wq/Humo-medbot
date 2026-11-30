from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
import config
from keyboards import kb, web_btn, webapp_url
router=Router()
@router.message(Command('admin'))
async def admin(m:Message):
    if m.chat.type=='private' and m.from_user.id in config.ADMINS:
        await m.answer('Klinika boshqaruvi WebApp ichida.',reply_markup=kb([web_btn('Admin panel',webapp_url('uz'))]))
