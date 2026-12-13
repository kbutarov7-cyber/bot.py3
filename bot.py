import asyncio
import re
from collections import defaultdict
from datetime import date

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message

BOT_TOKEN = "9023307438:AAHJFj5oBG4fwxUCGIjIQkeNtSua6-Nb3mg"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# user_id -> {"words": int}
stats = defaultdict(lambda: {"words": 0})

# общий счётчик косяков — один на весь чат
total = {"kosyaki": 0, "history": []}

WORD_RE = re.compile(r"\b\w+\b", re.UNICODE)
ADD_KOSYAK_RE = re.compile(r"^\+косяк\s+миш[еа]\b\s*(\d*)$", re.IGNORECASE)


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "+косяк мише 4 — добавить 4 косяка и показать общее число.\n"
        "+косяк миша — добавить 1 косяк.\n"
        "/words — сколько слов ты написал.\n"
        "/kosyak — сколько косяков Мише и когда был последний."
    )


@dp.message(Command("words"))
async def cmd_words(message: Message):
    uid = message.from_user.id
    await message.answer(f"Написано слов: {stats[uid]['words']}")


@dp.message(Command("kosyak"))
async def cmd_kosyak(message: Message):
    k = total["kosyaki"]
    hist = total["history"]
    if hist:
        last = hist[-1]
        await message.answer(f"Косяков Мише: {k}. Последний добавлен: {last}")
    else:
        await message.answer(f"Косяков Мише: {k}. Пока ни одного.")


@dp.message(F.text)
async def handle_text(message: Message):
    uid = message.from_user.id
    text = message.text.strip()

    m = ADD_KOSYAK_RE.match(text)
    if m:
        num_str = m.group(1)
        amount = int(num_str) if num_str else 1
        total["kosyaki"] += amount

        today = date.today().isoformat()
        for _ in range(amount):
            total["history"].append(today)

        await message.answer(
            f"Косяк Мише! Добавлено: {amount}. Всего: {total['kosyaki']}. "
            f"Добавлено: {today}"
        )
        return

    words = WORD_RE.findall(text)
    stats[uid]["words"] += len(words)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

