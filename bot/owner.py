"""Yaratuvchi (owner) uchun: texnik yordam/hamkorlik murojaatlari va tashxis buyruqlari.

Foydalanuvchi bosh menyudagi "🛠 Texnik yordam" tugmasini bosadi, murojaatini yozadi — u OWNER_ID ga boradi.
Owner tugma orqali javob yozadi, javob "Texnik yordam markazidan" nomidan foydalanuvchiga yetadi.

Owner buyruqlari:  /status  /aitest  /ttstest
"""
import html
import logging

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, CallbackQuery, Message

import config
import db
import actions
import services as sv
from keyboards import cb, kb
from texts import tr

router = Router()
log = logging.getLogger("humo")

SUPPORT_PENDING: set[int] = set()  # murojaat yozishi kutilayotgan foydalanuvchilar
OWNER_PENDING: dict[int, int] = {}  # owner -> javob beriladigan foydalanuvchi ID si


async def _lang(uid: int) -> str:
    u = await db.get_user(uid)
    return (u or {}).get("lang") or "uz"


# ------------------------------------------------------------ tashxis buyruqlari (faqat owner)
@router.message(Command("status"), F.from_user.id == config.OWNER_ID)
async def cmd_status(m: Message):
    s = await db.stats()
    yes = lambda v: "✅" if v else "❌"  # noqa: E731
    await m.answer(
        "🩺 <b>Bot holati</b>\n\n"
        f"👥 Foydalanuvchilar: {s['users']} · 📋 Arizalar: {s['apps_total']} · ❓ AI savollar: {s['questions']}\n"
        f"{yes(config.BOT_TOKEN)} BOT_TOKEN\n{yes(config.GEMINI_API_KEY)} GEMINI_API_KEY (model: <code>{html.escape(config.GEMINI_MODEL)}</code>)\n"
        f"{yes(config.ELEVEN_API_KEY)} ELEVENLABS_API_KEY (model: <code>{html.escape(config.ELEVEN_MODEL)}</code>)\n"
        f"Ishlayotgan Gemini yo'li: {html.escape(sv.GEMINI_WORKING or 'hali sinalmagan, /aitest ni bosing')}\n"
        f"Baza: <code>{html.escape(config.DB_PATH)}</code>\n"
        f"ish jarayoni videosi ID: {yes(config.MEDIA.get('work_video'))}")


@router.message(Command("aitest"), F.from_user.id == config.OWNER_ID)
async def cmd_aitest(m: Message):
    await m.answer("⏳ Gemini tekshirilmoqda...")
    try:
        answer = await sv.ask_gemini([], "Salom! Humo Med klinikasi haqida bir jumla ayt.")
    except Exception as e:  # noqa: BLE001
        await m.answer(f"❌ Gemini ishlamadi:\n<code>{html.escape(str(e)[:3500])}</code>")
        return
    await m.answer(f"✅ Gemini ishladi ({html.escape(sv.GEMINI_WORKING or '?')}):\n\n{html.escape(answer[:1500])}")


@router.message(Command("ttstest"), F.from_user.id == config.OWNER_ID)
async def cmd_ttstest(m: Message, bot: Bot):
    await m.answer("⏳ ElevenLabs tekshirilmoqda...")
    try:
        audio = await sv.eleven_tts("Assalomu alaykum! Humo Med klinikasiga xush kelibsiz.")
    except Exception as e:  # noqa: BLE001
        await m.answer(f"❌ ElevenLabs ishlamadi:\n<code>{html.escape(str(e)[:3500])}</code>")
        return
    await bot.send_audio(m.chat.id, BufferedInputFile(audio, filename="test.mp3"), title="Humo Med test")
