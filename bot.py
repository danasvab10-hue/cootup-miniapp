import asyncio
import os
import sqlite3
from aiohttp import web
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.types import (
    KeyboardButton,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
WEBAPP_URL = "https://danasvab10-hue.github.io/cootup-miniapp/"
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
PORT = int(os.getenv("PORT", "8080"))

router = Router()
db = sqlite3.connect("cootup.db", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, balance_cents INTEGER NOT NULL DEFAULT 0)")
db.execute("CREATE TABLE IF NOT EXISTS payments (payload TEXT PRIMARY KEY, user_id INTEGER, stars INTEGER)")
db.commit()


def play_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Играть", web_app=WebAppInfo(url=WEBAPP_URL))]],
        resize_keyboard=True,
    )


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    db.execute("INSERT OR IGNORE INTO users (user_id, balance_cents) VALUES (?, 0)", (message.from_user.id,))
    db.commit()
    await message.answer("Добро пожаловать!", reply_markup=play_keyboard())


@router.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery) -> None:
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def on_successful_payment(message: Message) -> None:
    payment = message.successful_payment
    stars = int(payment.total_amount)
    user_id = message.from_user.id
    payload = payment.invoice_payload

    cur = db.execute("INSERT OR IGNORE INTO payments (payload, user_id, stars) VALUES (?, ?, ?)", (payload, user_id, stars))
    if cur.rowcount > 0:
        db.execute(
            "INSERT INTO users (user_id, balance_cents) VALUES (?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET balance_cents = balance_cents + ?",
            (user_id, stars * 100, stars * 100),
        )
        db.commit()

    await message.answer(f"Пополнение прошло: +{stars} ★", reply_markup=play_keyboard())
    if ADMIN_ID:
        username = f"@{message.from_user.username}" if message.from_user.username else str(user_id)
        await message.bot.send_message(ADMIN_ID, f"Пополнение: {username} (+{stars} ★)")


CORS = {
    "Access-Control-Allow-Origin": "https://danasvab10-hue.github.io",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, X-Telegram-Init-Data, X-Init-Data",
}


async def api_balance(request: web.Request) -> web.Response:
    if request.method == "OPTIONS":
        return web.Response(status=204, headers=CORS)
    user_id = int(request.query.get("user_id", "0") or 0)
    row = db.execute("SELECT balance_cents FROM users WHERE user_id = ?", (user_id,)).fetchone()
    bal = int(row[0]) if row else 0
    return web.json_response({"balance_cents": bal, "balance": bal / 100}, headers=CORS)


async def api_create_invoice(request: web.Request) -> web.Response:
    if request.method == "OPTIONS":
        return web.Response(status=204, headers=CORS)
    data = await request.json()
    stars = int(data.get("stars", 0))
    user_id = int(data.get("user_id", 0))
    if stars < 1 or stars > 2500 or user_id <= 0:
        return web.json_response({"error": "invalid_params"}, status=400, headers=CORS)
    bot: Bot = request.app["bot"]
    payload = f"topup:{user_id}:{asyncio.get_running_loop().time():.6f}"
    link = await bot.create_invoice_link(
        title=f"Пополнение {stars} ★",
        description="Игровые звёзды cootUP",
        payload=payload,
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label="Stars", amount=stars)],
    )
    return web.json_response({"invoice_link": link, "invoice_url": link}, headers=CORS)


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is not set")
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    app = web.Application()
    app["bot"] = bot
    app.router.add_route("*", "/api/balance", api_balance)
    app.router.add_route("*", "/api/create-invoice", api_create_invoice)

    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", PORT).start()

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
