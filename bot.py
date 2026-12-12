"""Telegram botundan para kazanma — bot.py (aiogram 3 + MGRAM). Run: BOT_TOKEN=... MGRAM_API_KEY=... python bot.py"""
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

from mgram_gate import MgramClient, MgramGate

bot = Bot(os.environ["BOT_TOKEN"])
dp = Dispatcher()
# anahtar: @mgram → My resources → botunuz → Tasks API for your bot users → API key and docs
mgram = MgramClient(os.environ["MGRAM_API_KEY"])
gate = MgramGate(mgram)
gate.setup(dp)  # cevaptan önce sponsor görevleri


@dp.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Merhaba! Bir bağlantı gönderin, gerisini ben hallederim.")


@dp.message(F.text)
async def handle(message: Message) -> None:
    await message.answer(f"Tamam: {message.text}")
    await gate.show_ad(message)  # faydalı cevaptan sonra reklam


async def main() -> None:
    try:
        await dp.start_polling(bot)
    finally:
        await mgram.close()


if __name__ == "__main__":
    asyncio.run(main())
