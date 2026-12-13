from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart

from bot.keyboards.menu import get_main_menu_keyboard
from bot.utils.format import rtl

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        rtl("لعنت به باربد! چیکار میتونم برات بکنم؟"),
        reply_markup=get_main_menu_keyboard()
    )