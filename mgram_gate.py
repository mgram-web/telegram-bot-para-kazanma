"""MGRAM ile Telegram botundan para kazanma: cevaptan önce sponsor görevleri (zorunlu abonelik), sonra Reply Ads.

Self-contained: one file, depends on httpx and aiogram 3. API: https://api.mgram.biz
"""
from __future__ import annotations

import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

import httpx
from aiogram import BaseMiddleware, Dispatcher, F, Router
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, TelegramObject, User

API_URL = "https://api.mgram.biz"
CHECK_DATA = "mgram:check"

# Pencere metinleri — botunuzun üslubuna göre değiştirin.
TEXTS = {
    "gate": "Devam etmek için sponsorlarımıza katılın:",
    "check": "✅ Kontrol et",
    "done": "Teşekkürler! Erişim açık — isteğinizi tekrar gönderin.",
    "not_done": "Henüz tüm görevler tamamlanmadı",
}


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    link: str
    button_text: str
    done: bool = False


@dataclass(frozen=True)
class Tasks:
    skip: bool
    status: str
    tasks: list[Task] = field(default_factory=list)

    @property
    def pending(self) -> list[Task]:
        return [t for t in self.tasks if not t.done]


def _parse(data: dict[str, Any]) -> Tasks:
    tasks = [Task(id=int(t.get("id") or 0), title=str(t.get("title") or ""), link=str(t.get("link") or ""),
                  button_text=str(t.get("button_text") or t.get("title") or "→"), done=t.get("status") == "completed")
             for t in data.get("tasks") or []]
    return Tasks(skip=bool(data.get("skip")), status=str(data.get("status") or ""), tasks=tasks)


class MgramClient:
    """MGRAM API istemcisi. Her ağ veya API hatası kullanıcıyı geçirir."""

    def __init__(self, api_key: str, *, timeout: float = 5.0, client: httpx.AsyncClient | None = None) -> None:
        if not api_key:
            raise ValueError("MGRAM_API_KEY is required")
        self._client = client or httpx.AsyncClient(base_url=API_URL, timeout=timeout)
        self._headers = {"Authorization": f"Bearer {api_key}", "User-Agent": "mgram-gate/telegram-bot-para-kazanma"}

    async def _post(self, path: str, body: dict[str, Any]) -> dict[str, Any] | None:
        try:
            r = await self._client.post(path, json={k: v for k, v in body.items() if v is not None}, headers=self._headers)
            payload = r.json()
        except (httpx.HTTPError, ValueError):
            return None
        if r.status_code >= 400 or not isinstance(payload, dict) or payload.get("ok") is False:
            return None
        return payload.get("data") or {}

    async def get_tasks(self, user: User) -> Tasks:
        data = await self._post("/tasks", {"user_id": user.id, "language_code": user.language_code,
                                           "is_premium": bool(user.is_premium), "first_name": user.first_name, "username": user.username})
        return _parse(data) if data is not None else Tasks(skip=True, status="error")

    async def check_tasks(self, user: User) -> Tasks:
        data = await self._post("/tasks/check", {"user_id": user.id, "language_code": user.language_code})
        return _parse(data) if data is not None else Tasks(skip=True, status="error")

    async def show_ad(self, message: Message) -> bool:
        if not message.from_user:
            return False
        data = await self._post("/reply-ads/show", {"user_id": message.from_user.id, "message_id": message.message_id,
                                                    "language_code": message.from_user.language_code})
        return bool(data and data.get("shown"))

    async def close(self) -> None:
        await self._client.aclose()


class MgramGate:
    """aiogram 3 için zorunlu abonelik: bir kez gate.setup(dp), faydalı cevaplardan sonra gate.show_ad(message)."""

    def __init__(self, client: MgramClient, *, skip_ttl: int = 600, skip_commands: tuple[str, ...] = ("/help",),
                 texts: dict[str, str] | None = None) -> None:
        self.client, self.skip_ttl, self.skip_commands = client, skip_ttl, skip_commands
        self.texts = {**TEXTS, **(texts or {})}
        self._passed: dict[int, float] = {}
        self.router = Router(name="mgram-gate")
        self.router.callback_query.register(self._on_check, F.data == CHECK_DATA)

    def keyboard(self, tasks: Tasks) -> InlineKeyboardMarkup:
        rows = [[InlineKeyboardButton(text=t.button_text, url=t.link)] for t in tasks.pending]
        rows.append([InlineKeyboardButton(text=self.texts["check"], callback_data=CHECK_DATA)])
        return InlineKeyboardMarkup(inline_keyboard=rows)

    def _passed_recently(self, user_id: int) -> bool:
        return self._passed.get(user_id, 0.0) > time.monotonic()

    def _remember(self, user_id: int) -> None:
        self._passed[user_id] = time.monotonic() + self.skip_ttl

    async def check(self, user: User) -> Tasks:
        if self._passed_recently(user.id):
            return Tasks(skip=True, status="cached")
        tasks = await self.client.get_tasks(user)
        if tasks.skip:
            self._remember(user.id)
        return tasks

    def middleware(self) -> BaseMiddleware:
        gate = self

        class _Gate(BaseMiddleware):
            async def __call__(self, handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
                               event: TelegramObject, data: dict[str, Any]) -> Any:
                if not isinstance(event, Message) or not event.from_user or event.chat.type != "private":
                    return await handler(event, data)
                words = (event.text or "").split(maxsplit=1)
                if words and words[0].split("@")[0] in gate.skip_commands:
                    return await handler(event, data)
                tasks = await gate.check(event.from_user)
                if tasks.skip or not tasks.pending:
                    return await handler(event, data)
                await event.answer(gate.texts["gate"], reply_markup=gate.keyboard(tasks))
                return None

        return _Gate()

    def setup(self, dp: Dispatcher | Router) -> None:
        dp.message.outer_middleware(self.middleware())
        dp.include_router(self.router)

    async def _on_check(self, cq: CallbackQuery) -> None:
        tasks = await self.client.check_tasks(cq.from_user)
        if tasks.skip:
            self._remember(cq.from_user.id)
            await cq.answer()
            if isinstance(cq.message, Message):
                await cq.message.edit_text(self.texts["done"])
            return
        await cq.answer(self.texts["not_done"], show_alert=True)

    async def show_ad(self, message: Message) -> bool:
        return await self.client.show_ad(message)
