import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonWebApp,
    Message,
    WebAppInfo,
)

BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBAPP_URL = "https://danasvab10-hue.github.io/cootup-miniapp/"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def app_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Открыть cootUP", web_app=WebAppInfo(url=WEBAPP_URL))]
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Играть можно только в мини-приложении:", reply_markup=app_keyboard())


@dp.message(F.text)
async def any_text(message: Message):
    await message.answer("Режимы и ставки доступны только внутри приложения.", reply_markup=app_keyboard())


async def main():
    await bot.set_chat_menu_button(
        menu_button=MenuButtonWebApp(text="cootUP", web_app=WebAppInfo(url=WEBAPP_URL))
    )
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
