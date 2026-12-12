from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Any, Awaitable, Callable, Dict

from bot.config import settings


class AuthorizationMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        allowed_ids = settings.allowed_telegram_user_ids
        print(f"AUTH DEBUG: user_id={user_id}, allowed_ids={allowed_ids}, match={user_id in allowed_ids}")
        if user_id not in allowed_ids:
            if isinstance(event, Message):
                await event.answer("شما مجاز به استفاده از این ربات نیستید.")
            elif isinstance(event, CallbackQuery):
                await event.answer("شما مجاز به استفاده از این ربات نیستید.", show_alert=True)
            return
        return await handler(event, data)