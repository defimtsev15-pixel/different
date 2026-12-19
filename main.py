
import asyncio
import os
import aiosqlite

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
DB = "different.db"

dp = Dispatcher()


async def init_db():
    async with aiosqlite.connect(DB) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                age_confirmed INTEGER DEFAULT 0
            )
        """)
        await db.commit()


@dp.message(CommandStart())
async def start(message: Message):
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="Мне уже есть 18", callback_data="age_yes")
    keyboard.button(text="Мне нет 18", callback_data="age_no")
    keyboard.adjust(1)

    await message.answer(
        "Добро пожаловать в different.\n\n"
        "Это сервис знакомств только для совершеннолетних.\n"
        "Подтверди, что тебе уже исполнилось 18 лет.",
        reply_markup=keyboard.as_markup()
    )


@dp.callback_query(F.data == "age_yes")
async def age_yes(callback: CallbackQuery):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            "INSERT OR REPLACE INTO users (user_id, age_confirmed) VALUES (?, 1)",
            (callback.from_user.id,)
        )
        await db.commit()

    await callback.message.edit_text(
        "Спасибо за подтверждение.\n"
        "Доступ к тестовой версии different открыт."
    )
    await callback.answer()


@dp.callback_query(F.data == "age_no")
async def age_no(callback: CallbackQuery):
    await callback.message.edit_text(
        "К сожалению, different доступен только с 18 лет."
    )
    await callback.answer()


async def main():
    if not TOKEN:
        raise RuntimeError("Не найден BOT_TOKEN")

    await init_db()

    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
