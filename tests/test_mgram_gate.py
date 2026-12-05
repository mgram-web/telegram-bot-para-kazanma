import datetime as dt
import json

import httpx
import pytest
from aiogram.types import Chat, Message, User

from mgram_gate import CHECK_DATA, MgramClient, MgramGate, Task, Tasks

USER = User(id=5, is_bot=False, first_name="A", language_code="tr")
TASKS = {"ok": True, "data": {"status": "tasks", "skip": False, "tasks": [
    {"id": 1, "title": "C", "link": "https://t.me/c", "button_text": "Join", "status": "new"},
    {"id": 2, "title": "B", "link": "https://t.me/b", "button_text": "Start", "status": "completed"}]}}


def client(handler):
    return MgramClient("key", client=httpx.AsyncClient(base_url="https://api.mgram.biz", transport=httpx.MockTransport(handler)))


@pytest.mark.anyio
async def test_tasks_payload_and_pending():
    seen = []

    def h(req):
        seen.append((req.url.path, json.loads(req.content), req.headers["authorization"]))
        return httpx.Response(200, json=TASKS)

    tasks = await client(h).get_tasks(USER)
    assert not tasks.skip and [t.id for t in tasks.pending] == [1]
    path, body, auth = seen[0]
    assert path == "/tasks" and body["user_id"] == 5 and body["language_code"] == "tr" and "username" not in body
    assert auth == "Bearer key"


@pytest.mark.anyio
async def test_api_down_lets_user_through():
    def boom(req):
        raise httpx.ConnectError("down")

    assert (await client(boom).get_tasks(USER)).skip is True
    assert (await client(lambda r: httpx.Response(500, json={"ok": False})).check_tasks(USER)).skip is True


def msg(text="hi"):
    return Message(message_id=1, date=dt.datetime.now(), chat=Chat(id=5, type="private"), from_user=USER, text=text)


class Fake:
    def __init__(self, tasks):
        self.tasks, self.calls = tasks, 0

    async def get_tasks(self, user):
        self.calls += 1
        return self.tasks


async def run(gate, m, monkeypatch):
    sent, handled = [], []

    async def answer(self, text, **kw):
        sent.append((text, kw.get("reply_markup")))

    monkeypatch.setattr(Message, "answer", answer)

    async def handler(event, data):
        handled.append(event.text)

    await gate.middleware()(handler, m, {})
    return sent, handled


@pytest.mark.anyio
async def test_gate_shows_tasks_in_this_language(monkeypatch):
    t = Tasks(skip=False, status="tasks", tasks=[Task(id=1, title="C", link="https://t.me/c", button_text="Join")])
    sent, handled = await run(MgramGate(Fake(t)), msg(), monkeypatch)
    assert handled == [] and sent[0][0] == "Devam etmek için sponsorlarımıza katılın:"
    kb = sent[0][1].inline_keyboard
    assert kb[0][0].url == "https://t.me/c" and kb[-1][0].callback_data == CHECK_DATA and kb[-1][0].text == "✅ Kontrol et"


@pytest.mark.anyio
async def test_passed_users_are_cached(monkeypatch):
    fake = Fake(Tasks(skip=True, status="no_tasks"))
    gate = MgramGate(fake)
    for _ in range(3):
        sent, handled = await run(gate, msg(), monkeypatch)
        assert handled == ["hi"] and not sent
    assert fake.calls == 1


@pytest.mark.anyio
async def test_help_is_never_gated(monkeypatch):
    t = Tasks(skip=False, status="tasks", tasks=[Task(id=1, title="C", link="https://t.me/c", button_text="Join")])
    sent, handled = await run(MgramGate(Fake(t)), msg("/help"), monkeypatch)
    assert handled == ["/help"] and not sent
