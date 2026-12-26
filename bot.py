# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "aiogram==3.31.0",
#   "aiohttp==3.14.5",
#   "PlayerokAPI==0.4.1",
#   "websockets==16.0",
#   "httpx[socks]==0.29.0",
#   "openai==2.54.0",
#   "mutagen==1.47.0",
#   "imageio-ffmpeg==0.6.0",
# ]
# ///
"""Playerok Monitor. Один файл, Python 3.10+ (проверка на 3.12).

ЗАПУСК
  Для просмотра интерфейса без ключей выполните uv run bot.py --demo
  и откройте http://127.0.0.1:8080. Демо слушает только loopback, показывает
  вымышленные данные, не обращается к Telegram, Playerok и OpenAI.
  В рабочем режиме запустите uv run bot.py или установите зависимости
  командой сборки ниже и выполните python bot.py. Значения берутся из ENV.
  Файл .env не нужен. Никогда не загружайте в GitHub базу или каталог данных.

RENDER
  1. Создайте приватный репозиторий с одним bot.py в корне. В Render
     выберите New > Web Service, подключите репозиторий и выберите Python.
     Один экземпляр, один процесс. Рекомендуется Python 3.12.
  2. Build Command (одна строка)
     python bot.py --requirements > /tmp/pm-req.txt && python -m pip install -r /tmp/pm-req.txt
     Start Command
     python bot.py
     FFmpeg входит в imageio-ffmpeg для Linux x86_64. Можно задать FFMPEG_PATH.
     Команда python bot.py --render выводит альтернативный render.yaml.
  3. Для постоянных данных подключите платный Persistent Disk с путём
     /var/data и задайте DATA_DIR=/var/data. Без диска Render может удалить
     SQLite и аудио при перезапуске или деплое. Для постоянного мониторинга
     используйте тариф без засыпания. Не запускайте второй экземпляр бота.
  4. Environment. BOT_TOKEN из BotFather, PLAYEROK_TOKEN своего аккаунта,
     OWNER_ID — числовой ID владельца в Telegram. Если ID неизвестен,
     запустите с BOT_TOKEN, отправьте /start в личке и внесите полученный ID.
     До установки OWNER_ID доступ к данным закрыт. WEBHOOK_URL задайте как
     https://имя-сервиса.onrender.com без /webhook и завершающего слэша.
     Если он не задан, используется RENDER_EXTERNAL_URL. PORT даёт Render.
     После изменения ENV сохраните настройки и дождитесь перезапуска.
     Опционально OPENAI_API_KEY, OPENAI_MODEL (по умолчанию gpt-6-luna),
     SPOTIFY_CLIENT_ID,
     SPOTIFY_CLIENT_SECRET, APPLE_MUSIC_TOKEN (developer token).
     Ключи не передаются в HTML. Не присылайте их боту или помощнику.
  5. В Health Check Path укажите /health. В UptimeRobot добавьте HTTP(S)
     монитор https://имя-сервиса.onrender.com/health с интервалом 5 минут.
     Он проверяет веб-сервис. Для контроля интеграций добавьте /ready.
     Пинг не гарантирует бесперебойную доставку или сохранение данных.
  6. GET /health даёт 200. GET /webhook даёт 405, потому что Telegram
     посылает Update методом POST. POST без секретного заголовка даёт 403.
     URL и заголовок регистрируются через setWebhook при старте.
     Проверьте /start и /status в личке. С другого аккаунта отправьте
     сообщение продавцу и откройте «Ответить». При 503 на /ready проверьте
     OWNER_ID, URL, журнал запуска и доступность Playerok для этого токена.

ОГРАНИЧЕНИЯ И ПОВЕДЕНИЕ
  PlayerokAPI 0.4.1 — неофициальный клиент. Вход token устаревает, доступ
  зависит от площадки и может прекратиться. Версия 0.5 меняет транспорт.
  Кнопки VK и Google иллюстрируют выбор входа, не собирают логины и пароли.
  Доступ даёт подписанный Telegram initData владельца. Открывайте из /start.
  WebSocket дополняется сверкой последних чатов и сделок. После длительного
  простоя часть событий может быть пропущена. История до первого подключения
  не вызывает выдачу. Автоматизация выключена по умолчанию. «После R»
  означает отдельное входящее сообщение R. Автовыдача отправляет в чат
  одну строку из запаса конкретного лота после проверки оплаченной продажи.
  Не храните там ключи доступа или пароли. Спорные отправки не повторяются
  автоматически. Статус сделки не меняется. Только нулевой тариф DEFAULT.
  Если площадка не разрешает бесплатное поднятие, бот запишет отказ.
  Помощник получает только сообщения диалога с ним. Использование API платное
  в зависимости от тарифа. Подписка на ChatGPT не заменяет ключ OpenAI API.

  Музыка только для личного использования. Источник звука — загруженные
  владельцем MP3, M4A, FLAC, OGG, WAV. Ссылка обозначает запись каталога.
  Spotify и Apple Music не отдают полный открытый поток через эти запросы.
  Приложение получает метаданные и ищет локальную копию по ISRC, затем по
  исполнителю и названию. YouTube, YouTube Music, SoundCloud и Deezer дают
  метаданные по доступности. Для VK, Яндекс Музыки и других неподтверждённых
  совпадений выберите файл и привяжите ссылку один раз. Сторонняя музыка не
  скачивается. Аудио отдаётся только владельцу, через /api/music/stream.
  Переключение вкладок не прерывает звук. Автозапуск, громкость и работа
  в фоне зависят от WebView, Telegram и ОС. Закрытие панели останавливает звук.

  Документация
  https://pypi.org/project/PlayerokAPI/0.4.1/
  https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
  https://core.telegram.org/bots/api#setwebhook
  https://render.com/docs/environment-variables
  https://render.com/docs/disks
  https://render.com/docs/free
  https://uptimerobot.com/pricing/
  https://developer.spotify.com/documentation/web-api/reference/get-track
  https://developer.apple.com/documentation/applemusicapi/get-a-catalog-song
  https://developers.openai.com/api/docs/quickstart
  https://developers.openai.com/api/docs/models/gpt-6-luna
"""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import json
import logging
import os
import re
import secrets
import shutil
import sqlite3
import sys
import tempfile
import time
import unicodedata
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

# Команды сборки работают до установки внешних пакетов.
if __name__ == "__main__" and "--requirements" in sys.argv:
    header = Path(__file__).read_text(encoding="utf-8").split("# ]", 1)[0]
    print("\n".join(re.findall(r'^#   "([^"]+)",', header, re.MULTILINE)))
    raise SystemExit
if __name__ == "__main__" and "--render" in sys.argv:
    print("""services:
  - type: web
    name: playerok-monitor
    runtime: python
    plan: starter
    numInstances: 1
    buildCommand: python bot.py --requirements > /tmp/pm-req.txt && python -m pip install -r /tmp/pm-req.txt
    startCommand: python bot.py
    healthCheckPath: /health
    disk:
      name: storage
      mountPath: /var/data
      sizeGB: 2
    envVars:
      - key: DATA_DIR
        value: /var/data
      - key: OWNER_ID
        sync: false
      - key: BOT_TOKEN
        sync: false
      - key: PLAYEROK_TOKEN
        sync: false""")
    raise SystemExit
if __name__ == "__main__" and "--help" in sys.argv:
    print(__doc__)
    raise SystemExit

import aiohttp
import imageio_ffmpeg
import mutagen
from aiogram import Bot, Dispatcher, F
from aiogram.exceptions import TelegramRetryAfter
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    Update,
    WebAppInfo,
)
from aiogram.utils.web_app import safe_parse_webapp_init_data
from aiohttp import web
from openai import AsyncOpenAI
from PlayerokAPI import Account, EventType
from PlayerokAPI.types import Chat, ChatMessage, Deal, ItemProfile, User

LOG = logging.getLogger("monitor")
NOW = time.time
MIB = 1024 * 1024
MAX_UPLOAD = 50 * MIB
R = web.RouteTableDef()
NO_PICTURES = re.compile("[\U0001f000-\U0001faff\u2600-\u27bf\ufe0f\u200d\u20e3]")
STATES = {
    "PENDING": "Ожидание",
    "PAID": "Оплачен",
    "SENT": "Отправлен",
    "CONFIRMED": "Завершён",
    "ROLLED_BACK": "Возврат",
    "FAILED": "Отменён",
    "APPROVED": "В продаже",
    "DRAFT": "Черновик",
    "DISCONTINUED": "Снят",
    "EXPIRED": "Истёк",
    "SOLD": "Продан",
    "PENDING_MODERATION": "На проверке",
    "PENDING_APPROVAL": "На согласовании",
    "DECLINED": "Отклонён",
    "BLOCKED": "Закрыт",
}
EVENTS = [EventType.NEW_MESSAGE, EventType.NEW_CHAT, EventType.NEW_DEAL, EventType.DEAL_UPDATED]


def clean(text):
    return NO_PICTURES.sub("", str(text or "")).strip()


def value(x):
    return getattr(x, "value", x) or ""


def stamp(t):
    return int(t.timestamp()) if t else 0


def env(name, default=""):
    return os.getenv(name, default).strip()


def check(condition, message, code=400):
    if not condition:
        raise Problem(message, code)


class Problem(Exception):
    def __init__(self, message, status=400):
        self.message = message
        self.status = status
        super().__init__(message)


def field(data, key, limit=1500, required=True):
    result = data.get(key, "")
    check(isinstance(result, str) and len(result) <= limit, "Проверьте длину и тип поля.")
    check(not required or result.strip(), "Заполните обязательное поле.")
    return result.strip()


def valid_id(s):
    check(isinstance(s, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", s), "Некорректный идентификатор.")
    return s


def ids(data):
    values = data.get("ids")
    check(isinstance(values, list) and len(values) <= 1000, "Нужен список идентификаторов.")
    result = [valid_id(i) for i in values]
    check(len(set(result)) == len(result), "Идентификаторы не должны повторяться.")
    return result


async def body(request):
    check(request.content_type == "application/json", "Требуется JSON.", 415)
    check(
        request.content_length is not None and request.content_length <= 128 * 1024,
        "Слишком большой запрос.",
        413,
    )
    try:
        data = await request.json()
    except (ValueError, UnicodeError):
        raise Problem("Не удалось разобрать JSON.") from None
    check(isinstance(data, dict), "Ожидается объект JSON.")
    return data


class Store:
    """Короткие транзакции без await. Один процесс и один event loop."""

    def __init__(self, directory):
        self.root = directory
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.db = sqlite3.connect(directory / "monitor.sqlite", timeout=3)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA foreign_keys=ON;
        PRAGMA secure_delete=ON;
        CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS seen(k TEXT PRIMARY KEY, at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS outbox(k TEXT PRIMARY KEY, payload TEXT, tries INTEGER DEFAULT 0, due INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS journal(id INTEGER PRIMARY KEY, at INTEGER, note TEXT);
        CREATE TABLE IF NOT EXISTS stock(id INTEGER PRIMARY KEY, item TEXT, line TEXT, deal TEXT UNIQUE, state TEXT DEFAULT 'free');
        CREATE INDEX IF NOT EXISTS idx_stock ON stock(item,state);
        CREATE TABLE IF NOT EXISTS tracks(id TEXT PRIMARY KEY, title TEXT, artist TEXT, seconds REAL,
          isrc TEXT, cover TEXT, pos INTEGER, digest TEXT UNIQUE);
        CREATE TABLE IF NOT EXISTS links(k TEXT PRIMARY KEY, meta TEXT, fetched INTEGER,
          track TEXT REFERENCES tracks(id) ON DELETE SET NULL);
        """)
        self.db.execute("DELETE FROM seen WHERE at < ?", (int(NOW()) - 30 * 86400,))
        self.db.commit()

    def rows(self, query, *params):
        return [dict(row) for row in self.db.execute(query, params)]

    def one(self, query, *params):
        row = self.db.execute(query, params).fetchone()
        return dict(row) if row else None

    def run(self, query, *params):
        with self.db:
            return self.db.execute(query, params).rowcount

    def get(self, key, default=None):
        row = self.one("SELECT v FROM settings WHERE k=?", key)
        return json.loads(row["v"]) if row else default

    def put(self, key, val):
        self.run("INSERT OR REPLACE INTO settings VALUES(?,?)", key, json.dumps(val, ensure_ascii=False))

    def note(self, text):
        with self.db:
            self.db.execute("INSERT INTO journal(at,note) VALUES(?,?)", (int(NOW()), clean(text)[:300]))
            self.db.execute("DELETE FROM journal WHERE id <= (SELECT max(id)-100 FROM journal)")

    def record(self, key, payload=None):
        with self.db:
            new = self.db.execute("INSERT OR IGNORE INTO seen VALUES(?,?)", (key, int(NOW()))).rowcount
            if new and payload and self.get("notify", True):
                self.db.execute(
                    "INSERT OR IGNORE INTO outbox(k,payload) VALUES(?,?)", (key, json.dumps(payload))
                )
        return bool(new)

    def reserve(self, item, deal):
        with self.db:
            if self.one("SELECT id FROM stock WHERE deal=?", deal):
                return None
            row = self.one(
                "SELECT id,line FROM stock WHERE item=? AND state='free' ORDER BY id LIMIT 1", item
            )
            if row:
                self.db.execute("UPDATE stock SET state='reserved',deal=? WHERE id=?", (deal, row["id"]))
            return row


class Monitor:
    def __init__(self, demo, directory=None):
        self.demo = demo
        owner = "1" if demo else env("OWNER_ID") or "0"
        check(re.fullmatch("[0-9]{1,18}", owner), "OWNER_ID должен быть числовым Telegram ID.")
        self.owner = int(owner)
        self.base = "" if demo else (env("WEBHOOK_URL") or env("RENDER_EXTERNAL_URL")).rstrip("/")
        self.token = "" if demo else env("PLAYEROK_TOKEN")
        self.bot = None
        if not demo:
            check(env("BOT_TOKEN"), "Укажите BOT_TOKEN в Environment.")
            check(
                re.fullmatch(r"https://[A-Za-z0-9.-]+(?::443)?", self.base),
                "Укажите WEBHOOK_URL в формате https://домен.",
            )
            self.bot = Bot(token=env("BOT_TOKEN"))
        self.hook_secret = secrets.token_urlsafe(32)
        self.hook_ok = False
        self.dispatch = Dispatcher()
        self.sessions = {}
        self.limits = defaultdict(deque)
        self.tasks = []
        self.outgoing = asyncio.Event()
        self.revision = 0
        self.change = asyncio.Event()
        self.player = None
        self.me = None
        self.problem = "Ожидание подключения"
        self.last_chats = self.last_deals = self.last_event = 0
        self.last_action = asyncio.Lock()
        self.music_lock = asyncio.Lock()
        self.changes = deque(maxlen=64)
        self.chat_heads = {}
        self.deal_heads = {}
        self.since = NOW()
        self.spotify_until = 0
        self.spotify_token = ""
        self.ai = None
        self.http = None
        self.demo_chats = {}
        self.demo_items = {}
        self.demo_deals = []
        self.demo_messages = {}
        folder = "demo" if demo else f"{self.bot.id}-{self.owner}"
        self.store = Store(Path(directory or env("DATA_DIR", "./data")) / folder)
        if demo:
            seed_demo(self)
        else:
            telegram_handlers(self)

    def pulse(self, kind, **more):
        self.revision += 1
        self.changes.append(dict(rev=self.revision, kind=kind, **more))
        self.change.set()
        self.change = asyncio.Event()

    def limit(self, group, count, seconds=60):
        entries = self.limits[group]
        now = time.monotonic()
        while entries and entries[0] <= now - seconds:
            entries.popleft()
        check(len(entries) < count, "Слишком много запросов. Повторите чуть позже.", 429)
        entries.append(now)

    def online(self):
        check(self.me and (self.player or self.demo), self.problem or "Playerok пока недоступен.", 503)

    def state(self):
        recent = NOW() - min(self.last_chats, self.last_deals) < 100
        ws = bool(self.player and self.player.ws.connected)
        return {
            "profile": bool(self.me),
            "telegram": self.hook_ok,
            "ws": ws,
            "sync": recent,
            "ready": bool(self.owner and self.me and self.hook_ok and recent),
            "last_event": self.last_event,
            "error": self.problem,
        }

    def task(self, work):
        self.tasks.append(asyncio.create_task(work))


MON = web.AppKey("monitor", Monitor)


def telegram_handlers(m):
    def keyboard():
        setting = "вкл" if m.store.get("notify", True) else "выкл"
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Открыть панель", web_app=WebAppInfo(url=m.base + "/"))],
                [InlineKeyboardButton(text="Уведомления · " + setting, callback_data="notifications")],
            ]
        )

    @m.dispatch.message(CommandStart(), F.chat.type == "private")
    async def start(message: Message):
        if message.chat.id != m.owner:
            await message.answer(
                f"Панель доступна только владельцу. Ваш Telegram ID — {message.chat.id}."
            )
            return
        await message.answer("Playerok Monitor\nПереписки, товары и заказы", reply_markup=keyboard())

    @m.dispatch.message(Command("status"), F.chat.type == "private")
    async def status(message: Message):
        if message.chat.id != m.owner:
            return
        s = m.state()
        info = await m.bot.get_webhook_info()
        registered = info.url == m.base + "/webhook"
        await message.answer(
            "\n".join(
                [
                    "Playerok Monitor",
                    "Вебхук зарегистрирован" if registered else "Проверьте WEBHOOK_URL",
                    f"Обновлений в очереди Telegram — {info.pending_update_count}",
                    "Профиль подключён" if s["profile"] else s["error"],
                    "WebSocket подключён" if s["ws"] else "WebSocket недоступен",
                    "Сверка данных работает" if s["sync"] else "Нет свежей сверки чатов и сделок",
                    "Уведомления включены" if m.store.get("notify", True) else "Уведомления выключены",
                ]
            )
        )

    @m.dispatch.callback_query(F.data == "notifications")
    async def switch(query: CallbackQuery):
        if query.from_user.id != m.owner or not query.message or query.message.chat.id != m.owner:
            await query.answer("Нет доступа")
            return
        enabled = not m.store.get("notify", True)
        m.store.put("notify", enabled)
        if not enabled:
            m.store.run("DELETE FROM outbox")
        await query.answer("Уведомления включены" if enabled else "Уведомления выключены")
        await query.message.edit_reply_markup(reply_markup=keyboard())
        m.pulse("settings")


async def register(m):
    delay = 3
    while True:
        try:
            await m.bot.set_webhook(
                m.base + "/webhook",
                secret_token=m.hook_secret,
                allowed_updates=["message", "callback_query"],
                drop_pending_updates=False,
                max_connections=1,
            )
            m.hook_ok = True
            LOG.info("Вебхук зарегистрирован")
            return
        except Exception as exc:
            LOG.warning(
                "Регистрация webhook не удалась (%s), повтор через %d с", type(exc).__name__, delay
            )
            await asyncio.sleep(delay)
            delay = min(120, delay * 2)


@R.post("/webhook")
async def telegram(request):
    m = request.app[MON]
    header = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    check(
        not m.demo and secrets.compare_digest(header.encode(), m.hook_secret.encode()),
        "Нет доступа.",
        403,
    )
    payload = await body(request)
    try:
        update = Update.model_validate(payload, context={"bot": m.bot})
    except ValueError:
        raise Problem("Неверный формат Update.") from None
    key = f"tg:{update.update_id}"
    if not m.store.one("SELECT k FROM seen WHERE k=?", key):
        await m.dispatch.feed_update(m.bot, update)
        m.store.record(key)
    return web.json_response({"ok": True})


async def notify(m):
    while True:
        row = m.store.one("SELECT * FROM outbox WHERE due<=? ORDER BY rowid LIMIT 1", int(NOW()))
        if not row:
            m.outgoing.clear()
            with contextlib.suppress(asyncio.TimeoutError):
                await asyncio.wait_for(m.outgoing.wait(), timeout=4)
            continue
        if not m.store.get("notify", True):
            m.store.run("DELETE FROM outbox")
            continue
        p = json.loads(row["payload"])
        chat = p.get("chat")
        link = "https://playerok.com/" + (
            "chats/" + quote(chat, safe="") if chat else "deal/" + quote(p["deal"], safe="")
        )
        buttons = (
            [
                [
                    InlineKeyboardButton(
                        text="Ответить",
                        web_app=WebAppInfo(url=m.base + "/?chat=" + quote(chat, safe="")),
                    )
                ]
            ]
            if chat
            else []
        )
        try:
            await m.bot.send_message(
                m.owner,
                clean(p["text"])[:3700] + "\n" + link,
                disable_web_page_preview=True,
                reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons) if buttons else None,
            )
            m.store.run("DELETE FROM outbox WHERE k=?", row["k"])
        except Exception as exc:
            delay = (
                exc.retry_after
                if isinstance(exc, TelegramRetryAfter)
                else min(300, 2 ** min(9, row["tries"] + 1))
            )
            LOG.warning("Доставка Telegram отложена (%s)", type(exc).__name__)
            m.store.run("UPDATE outbox SET tries=tries+1, due=? WHERE k=?", int(NOW()) + delay, row["k"])


# Playerok. События WebSocket и сверка состояния используют одну таблицу seen.
def seed_demo(m):
    m.me = User(id="seller", username="nezzx")
    m.problem = ""
    now = int(NOW())
    for i, (name, text, n) in enumerate(
        [
            ("Даниил", "Сможете отправить заказ сегодня?", 2),
            ("mira.store", "Спасибо, всё получила", 1),
            ("Арсений", "А второй вариант ещё в наличии?", 0),
            ("Kite", "Отлично, тогда до завтра", 0),
            ("Виктория", "Оплатила, проверьте, пожалуйста", 0),
            ("northwind", "Заказ подтвердил. Спасибо!", 0),
        ]
    ):
        key = f"chat{i}"
        data = [
            ("Здравствуйте! Подскажите по товару.", False),
            ("Здравствуйте, слушаю вас.", True),
            (text, False),
        ]
        messages = [
            ChatMessage.from_dict(
                {
                    "id": f"{key}-{j}",
                    "text": t,
                    "isRead": not n,
                    "user": {"id": "seller" if mine else key, "username": "nezzx" if mine else name},
                },
                key,
            )
            for j, (t, mine) in enumerate(data)
        ]
        for j, msg in enumerate(messages):
            msg.created_at = datetime.fromtimestamp(
                now - (65 + 720 * i * i + 80 * (2 - j)), tz=timezone.utc
            )
        chat = Chat.from_dict(
            {"id": key, "participants": [{"id": key, "username": name}], "unreadMessagesCounter": n}
        )
        chat.last_message = messages[-1]
        m.demo_messages[key] = messages
        m.demo_chats[key] = chat
    for i, name in enumerate(
        ["Набор иконок · 120 SVG", "Оформление профиля", "Шаблон обложки", "Пакет фонов · 4K"]
    ):
        info = {
            "id": f"item{i}",
            "name": name,
            "price": [390, 890, 250, 490][i],
            "status": "APPROVED" if i % 2 == 0 else "DRAFT",
            "user": {"id": "seller"},
        }
        m.demo_items[info["id"]] = ItemProfile.from_dict(info)
        m.demo_deals.append(
            Deal.from_dict(
                {
                    "id": f"D{2846 - i}",
                    "item": info,
                    "user": {"id": f"chat{i}", "username": chat_title(m, m.demo_chats[f"chat{i}"])},
                    "status": ["PAID", "CONFIRMED", "SENT", "CONFIRMED"][i],
                    "direction": "OUT",
                    "createdAt": datetime.fromtimestamp(now - i * 84500, tz=timezone.utc).isoformat(),
                }
            )
        )


def chat_title(m, c):
    other = c.companion(m.me.id)
    return clean(other.username if other else "") or "Чат " + c.id[-6:]


def describe_chat(m, c):
    last = c.last_message
    return {
        "id": c.id,
        "name": chat_title(m, c),
        "unread": c.unread_messages_counter,
        "at": stamp(last.created_at) if last else 0,
        "text": clean(last.text) or "Вложение или событие" if last else "Пока нет сообщений",
        "last": last.id if last else "",
    }


def describe_deal(d):
    return {
        "id": d.id,
        "status": value(d.status),
        "label": STATES.get(value(d.status), value(d.status)),
        "name": clean(d.item.name if d.item else "") or "Заказ",
        "price": d.item.price if d.item else 0,
        "at": stamp(d.completed_at or d.created_at),
        "buyer": clean(d.user.username if d.user else ""),
    }


def new_event(m, key, kind, text, chat=None, deal=None):
    if not m.store.record(key, {"text": text, "chat": chat, "deal": deal}):
        return False
    m.last_event = int(NOW())
    m.outgoing.set()
    m.pulse(kind, chat=chat)
    return True


async def received(m, msg, chat=None):
    if (
        not msg
        or not msg.id
        or msg.is_system
        or not msg.author_id
        or msg.author_id == m.me.id
        or msg.deleted_at
    ):
        return
    if msg.deal and msg.deal.direction == "IN":
        return
    cid = msg.chat_id or (chat and chat.id)
    if not cid or cid in (m.me.support_chat_id, m.me.system_chat_id):
        return
    name = chat_title(m, chat) if chat else (clean(msg.user.username) or "Чат " + cid[-6:])
    text = clean(msg.text) or "Вложение"
    if not new_event(m, "message:" + msg.id, "message", f"{name}\n{text}", cid):
        return
    config = m.store.get("helpers", {})
    if not (
        config.get("reply") and (msg.text or "").strip().casefold() == "r" and not msg.is_auto_response
    ):
        return
    if NOW() - m.store.get("r:" + cid, 0) < 60:
        return
    m.store.put("r:" + cid, NOW())
    try:
        await m.player.send_message(cid, config["answer"])
        m.store.note("Автоответ отправлен · " + name)
    except Exception:
        m.store.note("Не удалось отправить автоответ · " + name)


async def sale_event(m, deal, fresh):
    if not deal or not deal.id:
        return
    d = describe_deal(deal)
    title = "Новая сделка" if fresh else "Изменение сделки"
    key = f"deal:{deal.id}:{d['status']}:{int(deal.has_problem)}"
    if not new_event(
        m, key, "deal", f"{title}\n{d['name']} · {d['label']}\n{d['price']:g} ₽", deal.chat_id, deal.id
    ):
        return
    if d["status"] != "PAID" or deal.direction != "OUT" or not m.store.get("helpers", {}).get("deliver"):
        return
    try:
        current = await m.player.deals.get(deal.id)
        if (
            current.id != deal.id
            or current.direction != "OUT"
            or current.status != "PAID"
            or current.has_problem
            or not current.item
            or not current.chat_id
            or current.is_automated
            or not m.store.get("helpers", {}).get("deliver")
        ):
            return
        row = m.store.reserve(current.item.id, current.id)
        if row is None:
            m.store.note("Нет свободной выдачи или уже обработано · " + deal.id)
            return
        await m.player.send_message(current.chat_id, row["line"])
        m.store.run("UPDATE stock SET state='sent',line='' WHERE id=?", row["id"])
        m.store.note("Выдача отправлена · " + deal.id)
    except Exception:
        m.store.note("Проверьте выдачу вручную, автоотправка не повторится · " + deal.id)


async def find_conversation(m, msg):
    # В 0.4.1 сообщение подписки иногда не содержит chat_id. Имя не уникально.
    # Совпадение подтверждаем по ID самого сообщения, в том числе в серии сообщений.
    page = await m.player.chats.search(first=30)
    for c in page.items:
        if c.last_message and c.last_message.id == msg.id:
            return c
    for c in [c for c in page.items if any(p.id == msg.author_id for p in c.participants)][:3]:
        recent = await m.player.chats.messages(c.id, limit=25)
        if any(entry.id == msg.id for entry in recent):
            return c
    return None


async def route_event(m, event):
    if event.type == EventType.NEW_MESSAGE and event.message:
        msg = event.message
        if msg.is_system or msg.author_id == m.me.id:
            return
        c = None if msg.chat_id else await find_conversation(m, msg)
        if c or msg.chat_id:
            await received(m, msg, c)
        else:
            LOG.info("Сообщение ожидает сверки списка чатов")
    elif event.type == EventType.NEW_CHAT and event.chat:
        c = event.chat
        new_event(m, "chat:" + c.id, "chat", "Новый чат · " + chat_title(m, c), c.id)
        await received(m, c.last_message, c)
    elif event.type in (EventType.NEW_DEAL, EventType.DEAL_UPDATED):
        await sale_event(m, event.deal, event.type == EventType.NEW_DEAL)


async def websocket_events(m):
    while True:
        try:
            async with m.player.listener(events=EVENTS) as listener:

                async def consume():
                    async for event in listener.events():
                        try:
                            await route_event(m, event)
                        except Exception as exc:
                            LOG.warning("Ошибка обработки события (%s)", type(exc).__name__)

                task = asyncio.create_task(consume())
                try:
                    while not task.done():
                        await asyncio.sleep(15)
                        # В закреплённой версии отдельная подписка может завершиться
                        # без исключения из events(). Пересоздаём весь набор.
                        jobs = getattr(listener, "_tasks", ())
                        if any(t.done() for t in jobs):
                            break
                    if task.done():
                        await task
                finally:
                    task.cancel()
                    await asyncio.gather(task, return_exceptions=True)
        except Exception as exc:
            LOG.warning("Перезапуск подписок (%s)", type(exc).__name__)
        await asyncio.sleep(15)


async def sync_chats(m):
    page = await m.player.chats.search(first=30)
    for c in page.items:
        last = c.last_message
        head = last.id if last else ""
        old = m.chat_heads.get(c.id)
        if old == head:
            continue
        if old is None and (not last or stamp(last.created_at) < m.since):
            m.chat_heads[c.id] = head
            continue
        if old is None:
            new_event(m, "chat:" + c.id, "chat", "Новый диалог · " + chat_title(m, c), c.id)
        if last:
            records = (await m.player.chats.messages(c.id, limit=30)).items
            records = sorted(records, key=lambda msg: stamp(msg.created_at))
            start = next((i + 1 for i, x in enumerate(records) if x.id == old), None)
            for msg in records[start or 0 :]:
                if start is not None or stamp(msg.created_at) >= m.since:
                    await received(m, msg, c)
            await received(m, last, c)
        m.chat_heads[c.id] = head
    m.last_chats = int(NOW())


async def sync_deals(m):
    page = await m.player.deals.search(first=30)
    for deal in page.items:
        key = (value(deal.status), deal.has_problem)
        previous = m.deal_heads.get(deal.id)
        if previous != key and (previous is not None or stamp(deal.created_at) >= m.since):
            await sale_event(m, deal, previous is None)
        m.deal_heads[deal.id] = key
    m.last_deals = int(NOW())


async def own_item(m, item_id):
    item = m.demo_items.get(item_id) if m.demo else await m.player.items.get(item_id=item_id)
    check(item and item.user and item.user.id == m.me.id, "Лот не принадлежит продавцу.", 403)
    return item


async def apply_item(m, item_id, promote):
    item = await own_item(m, item_id)
    if promote:
        check(
            item.status == "APPROVED" and value(item.priority) in ("", "DEFAULT"),
            "Нужен активный обычный лот.",
        )
    else:
        check(
            item.status in ("DRAFT", "EXPIRED", "DISCONTINUED")
            and getattr(item, "may_be_published", None) is not False,
            "Лот недоступен для публикации.",
        )
    if m.demo:
        item.status = "APPROVED"
        return "Проверено в демо"
    options = await m.player.items.priority_statuses(item.price, item_id=item.id)
    free = next(
        (
            x
            for x in options
            if x.id
            and x.type == "DEFAULT"
            and x.price == 0
            and str(x.raw.get("price")) in ("0", "0.0", "0.00")
        ),
        None,
    )
    check(free, "Бесплатный тариф не предложен.")
    action = m.player.items.promote if promote else m.player.items.publish
    result = await action(item.id, priority_statuses=[free.id], transaction_provider_id="LOCAL")
    return STATES.get(value(result.status), "Запрос принят") if not promote else "Запрос поднятия принят"


async def process_lots(m, selected, promote=False):
    results = []
    async with m.last_action:
        for key in selected:
            try:
                if promote and key not in m.store.get("helpers", {}).get("boost", []):
                    continue
                status = await apply_item(m, key, promote)
            except Problem as exc:
                status = exc.message
            except Exception as exc:
                status = "Площадка не подтвердила действие · " + type(exc).__name__
            results.append({"id": key, "result": status})
            m.store.note(("Поднятие " if promote else "Публикация ") + key[-8:] + " · " + status)
            if not m.demo and len(selected) > 1:
                await asyncio.sleep(0.6)
    m.pulse("items")
    return results


async def automate(m):
    while True:
        try:
            selected = m.store.get("helpers", {}).get("boost", [])
            if selected and NOW() >= m.store.get("boost_due", 0):
                m.store.put("boost_due", NOW() + 6 * 3600)
                await process_lots(m, selected, True)
        except Exception as exc:
            LOG.warning("Поднятие отложено (%s)", type(exc).__name__)
        await asyncio.sleep(60)


async def connect_player(m):
    if not m.token or not m.owner:
        m.problem = "Задайте PLAYEROK_TOKEN и OWNER_ID в Render."
        return
    delay = 5
    while True:
        try:
            async with Account(token=m.token, timeout=12, retries=1) as player:
                me = await player.get_me()
                check(me.id, "Профиль без ID.")
                check(
                    m.store.get("seller", me.id) == me.id,
                    "Сменился продавец. Укажите отдельный DATA_DIR.",
                )
                m.store.put("seller", me.id)
                m.player, m.me, m.problem = player, me, ""
                m.pulse("connected")
                workers = [asyncio.create_task(job(m)) for job in (websocket_events, automate)]
                delay = 5
                try:
                    failures = 0
                    while True:
                        ok = 0
                        for method in (sync_chats, sync_deals):
                            try:
                                await method(m)
                                ok += 1
                            except Exception as exc:
                                LOG.warning("Ошибка %s (%s)", method.__name__, type(exc).__name__)
                        failures = 0 if ok else failures + 1
                        if failures >= 3:
                            break
                        await asyncio.sleep(18 if player.ws.connected else 8)
                finally:
                    for job in workers:
                        job.cancel()
                    await asyncio.gather(*workers, return_exceptions=True)
        except Exception as exc:
            m.problem = (
                exc.message
                if isinstance(exc, Problem)
                else "Нет связи с Playerok. Проверьте PLAYEROK_TOKEN."
            )
            LOG.warning("Playerok недоступен (%s). Повтор через %d с", type(exc).__name__, delay)
        finally:
            m.me = m.player = None
            m.problem = m.problem or "Переподключение к Playerok"
            m.pulse("disconnected")
        await asyncio.sleep(delay)
        delay = min(180, delay * 2)


# HTTP и Mini App.
@web.middleware
async def guard(request, handler):
    m = request.app[MON]
    path = request.path
    try:
        if m.demo:
            check(
                request.host.split(":")[0] in ("127.0.0.1", "localhost"), "Только локальный режим.", 403
            )
        if path.startswith("/api/"):
            if request.method not in ("GET", "HEAD"):
                check(request.headers.get("X-Panel") == "1", "Откройте панель через бота.", 403)
                expected = "http://" + request.host if m.demo else m.base
                check(
                    request.headers.get("Origin", expected) == expected,
                    "Недопустимый источник запроса.",
                    403,
                )
            if path != "/api/session":
                sid = request.cookies.get("pm_session", "")
                check(
                    m.sessions.get(sid, 0) > NOW(),
                    "Сессия истекла. Откройте панель заново из Telegram.",
                    401,
                )
        response = await handler(request)
    except Problem as exc:
        response = web.json_response({"error": exc.message}, status=exc.status)
    except web.HTTPException:
        raise
    except Exception as exc:
        LOG.warning("Ошибка запроса %s (%s)", request.method, type(exc).__name__)
        response = web.json_response(
            {"error": "Сервис не ответил. Проверьте подключение и повторите попытку."}, status=502
        )
    response.headers.setdefault("Cache-Control", "private, no-store")
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    if response.status == 429:
        response.headers["Retry-After"] = "60"
    return response


@R.get("/health")
async def health(request):
    return web.json_response({"ok": True})


@R.get("/ready")
async def ready(request):
    ok = request.app[MON].state()["ready"]
    return web.json_response({"ready": ok}, status=200 if ok else 503)


@R.post("/api/session")
async def session(request):
    m = request.app[MON]
    data = await body(request)
    if not m.demo:
        raw = field(data, "init", 16384, False)
        check(raw and m.owner, "Откройте «Открыть панель» в личном чате с ботом.", 401)
        try:
            init = safe_parse_webapp_init_data(token=m.bot.token, init_data=raw)
            age = NOW() - init.auth_date.timestamp()
        except (ValueError, TypeError, AttributeError, KeyError, OverflowError):
            raise Problem("Telegram не подтвердил вход.", 401) from None
        check(-30 <= age <= 600, "Срок входа истёк. Переоткройте панель.", 401)
        check(init.user and init.user.id == m.owner, "Панель доступна только владельцу.", 403)
    sid = secrets.token_urlsafe(32)
    m.sessions = {k: v for k, v in m.sessions.items() if v > NOW()}
    if len(m.sessions) >= 12:
        m.sessions.pop(next(iter(m.sessions)))
    m.sessions[sid] = NOW() + 43200
    response = web.json_response({"ok": True})
    response.set_cookie(
        "pm_session",
        sid,
        secure=not m.demo,
        httponly=True,
        samesite="Lax" if m.demo else "None",
        max_age=43200,
        path="/api",
    )
    return response


@R.get("/api/profile")
async def profile(request):
    m = request.app[MON]
    return web.json_response(
        {
            "name": clean(m.me.username) if m.me else "Продавец",
            "state": m.state(),
            "demo": m.demo,
            "rev": m.revision,
            "ai": bool(m.ai),
            "notify": m.store.get("notify", True),
        }
    )


@R.get("/api/changes")
async def changes(request):
    m = request.app[MON]
    if request.query.get("after") == str(m.revision):
        with contextlib.suppress(asyncio.TimeoutError):
            await asyncio.wait_for(m.change.wait(), 22)
    cursor = request.query.get("after", "0")
    last = int(cursor) if re.fullmatch(r"[0-9]{1,16}", cursor) else 0
    events = [e for e in m.changes if e["rev"] > last]
    return web.json_response({"rev": m.revision, "events": events})


@R.get("/api/chats")
async def chats(request):
    m = request.app[MON]
    m.online()
    cursor = request.query.get("after") or None
    page = None if m.demo else await m.player.chats.search(first=30, after=cursor)
    items = (
        sorted(m.demo_chats.values(), key=lambda c: stamp(c.last_message.created_at), reverse=True)
        if m.demo
        else page.items
    )
    return web.json_response(
        {
            "items": [describe_chat(m, c) for c in items],
            "after": page.end_cursor if page and page.has_next_page else None,
        }
    )


@R.get("/api/chats/{cid}")
async def history(request):
    m = request.app[MON]
    m.online()
    cid = valid_id(request.match_info["cid"])
    if m.demo:
        check(cid in m.demo_chats, "Чат не найден.", 404)
        messages = m.demo_messages[cid]
        c = m.demo_chats[cid]
    else:
        c, page = await asyncio.gather(m.player.chats.get(cid), m.player.chats.messages(cid, limit=40))
        messages = page.items
    return web.json_response(
        {
            "chat": describe_chat(m, c),
            "messages": [
                {
                    "id": v.id,
                    "mine": v.author_id == m.me.id,
                    "text": clean(v.text) or "Вложение или событие",
                    "at": stamp(v.created_at),
                }
                for v in sorted(messages, key=lambda a: stamp(a.created_at))
                if not v.deleted_at
            ],
        }
    )


@R.post("/api/chats/{cid}/read")
async def mark_read(request):
    m = request.app[MON]
    m.online()
    cid = valid_id(request.match_info["cid"])
    if m.demo:
        m.demo_chats[cid].unread_messages_counter = 0
    else:
        await m.player.chats.mark_read(cid)
    return web.json_response({"ok": True})


@R.post("/api/chats/{cid}/send")
async def send(request):
    m = request.app[MON]
    m.online()
    m.limit("send", 30)
    cid = valid_id(request.match_info["cid"])
    text = field(await body(request), "text")
    if m.demo:
        msg = ChatMessage.from_dict(
            {
                "id": secrets.token_hex(8),
                "text": text,
                "user": {"id": "seller", "username": "nezzx"},
                "createdAt": datetime.now(timezone.utc).isoformat(),
            },
            cid,
        )
        m.demo_messages[cid].append(msg)
        m.demo_chats[cid].last_message = msg
    else:
        await m.player.send_message(cid, text)
    m.pulse("sent", chat=cid)
    return web.json_response({"ok": True})


@R.get("/api/items")
async def items(request):
    m = request.app[MON]
    m.online()
    status = request.query.get("status", "")
    check(status in ("", "DRAFT", "APPROVED", "DISCONTINUED", "EXPIRED"), "Неверный фильтр.")
    page = (
        None
        if m.demo
        else await m.player.items.search(
            user_id=m.me.id, status=status or None, first=30, after=request.query.get("after")
        )
    )
    rows = (
        [i for i in m.demo_items.values() if not status or status == i.status] if m.demo else page.items
    )
    counts = {
        r["item"]: r["n"]
        for r in m.store.rows("SELECT item,count(*) AS n FROM stock WHERE state='free' GROUP BY item")
    }
    return web.json_response(
        {
            "items": [
                {
                    "id": i.id,
                    "title": clean(i.name),
                    "price": i.price,
                    "label": STATES.get(value(i.status), value(i.status)),
                    "status": value(i.status),
                    "count": counts.get(i.id, 0),
                }
                for i in rows
            ],
            "after": page.end_cursor if page and page.has_next_page else None,
            "helpers": m.store.get("helpers", {}),
            "log": m.store.rows("SELECT at,note FROM journal ORDER BY id DESC LIMIT 8"),
        }
    )


@R.post("/api/items/publish")
async def publish(request):
    m = request.app[MON]
    m.online()
    m.limit("batch", 3)
    selected = ids(await body(request))
    check(1 <= len(selected) <= 20, "Выберите от 1 до 20 лотов.")
    check(not m.last_action.locked(), "Дождитесь завершения предыдущей операции.", 409)
    return web.json_response({"results": await process_lots(m, selected)})


@R.post("/api/helpers")
async def helpers(request):
    m = request.app[MON]
    m.online()
    data = await body(request)
    selected = ids(data)
    check(len(selected) <= 20, "Для автоподнятия доступно до 20 лотов.")
    reply = data.get("reply") is True
    answer = field(data, "answer", 800, reply)
    check(not reply or answer.casefold() != "r", "Введите полный текст ответа.")
    m.store.put(
        "helpers",
        {"reply": reply, "answer": answer, "deliver": data.get("deliver") is True, "boost": selected},
    )
    m.store.note("Настройки помощников сохранены")
    return web.json_response({"ok": True})


@R.post("/api/stock")
async def stock(request):
    m = request.app[MON]
    m.online()
    data = await body(request)
    item = valid_id(data.get("item"))
    lines = [s.strip() for s in field(data, "lines", 30000).splitlines() if s.strip()]
    check(
        1 <= len(lines) <= 100 and all(len(s) <= 1500 for s in lines),
        "До 100 строк, до 1500 символов в каждой.",
    )
    await own_item(m, item)
    with m.store.db:
        m.store.db.executemany(
            "INSERT INTO stock(item,line) VALUES(?,?)", [(item, line) for line in lines]
        )
    return web.json_response({"count": len(lines)})


@R.get("/api/orders")
async def orders(request):
    m = request.app[MON]
    m.online()
    page = None if m.demo else await m.player.deals.search(first=30, after=request.query.get("after"))
    sales = m.demo_deals if m.demo else page.items
    return web.json_response(
        {
            "items": [describe_deal(d) for d in sales if d.direction != "IN"],
            "after": page.end_cursor if page and page.has_next_page else None,
        }
    )


@R.post("/api/assistant")
async def assistant(request):
    m = request.app[MON]
    check(m.ai, "Добавьте OPENAI_API_KEY в Render, чтобы включить помощника.", 503)
    m.limit("ai", 8)
    data = await body(request)
    prompt = field(data, "text", 3000)
    history = data.get("history", [])
    check(isinstance(history, list) and len(history) <= 10, "Слишком длинная история.")
    thread = []
    for entry in history:
        check(isinstance(entry, dict) and entry.get("role") in ("user", "assistant"), "Неверная роль.")
        thread.append({"role": entry["role"], "content": field(entry, "content", 4000)})
    thread.append({"role": "user", "content": prompt})
    try:
        result = await m.ai.responses.create(
            model=env("OPENAI_MODEL", "gpt-6-luna"),
            instructions="Ты помощник продавца Playerok. Отвечай кратко по-русски, без эмодзи. Не проси пароли или ключи. Ты не видишь личные данные, не выполняешь операции, только помогаешь составить текст.",
            input=thread,
            store=False,
            max_output_tokens=750,
        )
    except Exception as exc:
        LOG.info("OpenAI недоступен (%s)", type(exc).__name__)
        raise Problem("Проверьте ключ, доступ к модели и лимиты OpenAI API.", 502) from None
    answer = clean(result.output_text)
    check(answer, "Помощник не вернул текст. Попробуйте снова.", 502)
    return web.json_response({"text": answer[:4000]})


# Ссылки используются только для метаданных. Источник аудио всегда локальный.
def catalog_link(raw):
    try:
        u = urlsplit(raw)
        host = (u.hostname or "").lower().removeprefix("www.")
        check(
            u.scheme == "https" and not u.username and not u.password and u.port in (None, 443),
            "Нужна HTTPS-ссылка на трек.",
        )
        q = parse_qs(u.query, max_num_fields=40)
    except ValueError:
        raise Problem("Не удалось распознать ссылку.") from None
    path = u.path.strip("/")
    parts = path.split("/")
    if host == "open.spotify.com":
        hit = re.fullmatch(r"(?:intl-[a-z]{2}/)?track/([A-Za-z0-9]{22})", path)
        if hit:
            return "spotify", hit[1]
    if host == "music.apple.com":
        song = q.get("i", [""])[0] or (parts[-1] if len(parts) > 2 and parts[1] == "song" else "")
        if re.fullmatch("[a-zA-Z]{2}", parts[0]) and re.fullmatch("[0-9]{1,20}", song):
            return "apple", parts[0].lower() + "/" + song
    if host in ("music.youtube.com", "youtube.com", "m.youtube.com", "youtu.be"):
        video = (
            parts[0]
            if host == "youtu.be"
            else (parts[-1] if parts[0] in ("shorts", "embed") else q.get("v", [""])[0])
        )
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
            return "youtube", video
    if host in ("soundcloud.com", "m.soundcloud.com") and re.fullmatch(r"[\w-]+/[\w-]+", path, re.ASCII):
        return "soundcloud", path
    if host == "deezer.com":
        hit = re.fullmatch(r"(?:[a-z]{2}/)?track/([0-9]+)", path)
        if hit:
            return "deezer", hit[1]
    if host in ("music.yandex.ru", "music.yandex.com", "music.yandex.kz", "music.yandex.by"):
        hit = re.fullmatch(r"(?:album/[0-9]+/)?track/([0-9]+)", path)
        if hit:
            return "yandex", hit[1]
    if host in ("vk.com", "m.vk.com", "vk.ru", "music.vk.com"):
        hit = re.fullmatch(r"(?:music/)?(audio-?[0-9]+_[0-9]+|track/[a-zA-Z0-9_-]+)", path)
        if hit:
            return "vk", hit[1]
    raise Problem("Вставьте полную ссылку на один трек. Альбомы и короткие ссылки не поддерживаются.")


def normalize(x):
    return "".join(ch for ch in unicodedata.normalize("NFKC", x or "").casefold() if ch.isalnum())


def isrc_code(x):
    code = normalize(x).upper()
    return code if re.fullmatch(r"[A-Z]{2}[A-Z0-9]{3}[0-9]{7}", code) else ""


def cover_url(url):
    if not url:
        return ""
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    allowed = (
        "scdn.co",
        "mzstatic.com",
        "ytimg.com",
        "sndcdn.com",
        "dzcdn.net",
        "yandex.net",
        "userapi.com",
        "vkuseraudio.net",
    )
    return (
        url
        if parsed.scheme == "https" and any(host.endswith("." + h) or host == h for h in allowed)
        else ""
    )


async def catalog_request(m, url, *, html=False, **opts):
    method = "POST" if "data" in opts else "GET"
    async with m.http.request(method, url, allow_redirects=False, **opts) as resp:
        check(
            resp.status == 200,
            "Каталог временно недоступен. Выберите свой файл или повторите запрос.",
            502,
        )
        if html:
            check(resp.content_type == "text/html", "Метаданные недоступны.", 502)
        else:
            check("json" in resp.content_type, "Каталог не вернул метаданные.", 502)
        chunks = bytearray()
        async for chunk in resp.content.iter_chunked(16384):
            chunks.extend(chunk)
            if html and (b"</head>" in chunks or len(chunks) >= 512 * 1024):
                break
            check(len(chunks) <= MIB, "Ответ каталога слишком большой.", 502)
        if html:
            return chunks.decode(resp.charset or "utf-8", errors="replace")
        return json.loads(chunks)


async def page_tags(m, service, code):
    from html.parser import HTMLParser

    class Tags(HTMLParser):
        def __init__(self):
            super().__init__()
            self.tags = {}

        def handle_starttag(self, tag, attrs):
            if tag == "meta":
                a = dict(attrs)
                self.tags[a.get("property") or a.get("name")] = a.get("content") or ""

    base = "https://music.yandex.ru/track/" if service == "yandex" else "https://vk.com/"
    parser = Tags()
    parser.feed(await catalog_request(m, base + code, html=True))
    tags = parser.tags
    title = tags.get("og:title", "")
    artist = tags.get("music:musician", "")
    if artist.startswith("http"):
        artist = ""
    check(
        title and tags.get("og:type", "").startswith("music"),
        "Каталог не показал карточку трека. Привяжите свой файл.",
        422,
    )
    return title, artist, tags.get("og:image"), tags.get("music:duration"), ""


async def metadata(m, service, code):
    check(not m.demo, "В демо доступны загрузка и ручная привязка локального файла.", 422)
    isrc, seconds = "", 0
    if service == "spotify":
        if m.spotify_until <= NOW():
            client, secret = env("SPOTIFY_CLIENT_ID"), env("SPOTIFY_CLIENT_SECRET")
            check(
                client and secret,
                "Для метаданных Spotify задайте ключи в Render или привяжите свой файл.",
                422,
            )
            auth = await catalog_request(
                m,
                "https://accounts.spotify.com/api/token",
                data={"grant_type": "client_credentials"},
                auth=aiohttp.BasicAuth(client, secret),
            )
            m.spotify_token = auth["access_token"]
            m.spotify_until = NOW() + int(auth["expires_in"]) - 60
        d = await catalog_request(
            m,
            "https://api.spotify.com/v1/tracks/" + code,
            headers={"Authorization": "Bearer " + m.spotify_token},
        )
        title, artist = d["name"], ", ".join(a["name"] for a in d["artists"])
        art = (d["album"].get("images") or [{}])[0].get("url")
        seconds, isrc = d.get("duration_ms", 0) / 1000, (d.get("external_ids") or {}).get("isrc")
    elif service == "apple":
        region, song = code.split("/")
        token = env("APPLE_MUSIC_TOKEN")
        check(
            token, "Для метаданных Apple Music задайте APPLE_MUSIC_TOKEN или привяжите свой файл.", 422
        )
        data = await catalog_request(
            m,
            f"https://api.music.apple.com/v1/catalog/{region}/songs/{song}",
            headers={"Authorization": "Bearer " + token},
        )
        d = data["data"][0]["attributes"]
        title, artist = d["name"], d["artistName"]
        art = d.get("artwork", {}).get("url", "").replace("{w}", "600").replace("{h}", "600")
        seconds, isrc = d.get("durationInMillis", 0) / 1000, d.get("isrc")
    elif service == "deezer":
        d = await catalog_request(m, "https://api.deezer.com/track/" + code)
        title, artist, art = d["title"], d["artist"]["name"], d["album"].get("cover_big")
        seconds, isrc = d.get("duration"), d.get("isrc")
    elif service in ("youtube", "soundcloud"):
        yt = service == "youtube"
        endpoint = "https://www.youtube.com/oembed" if yt else "https://soundcloud.com/oembed"
        source = ("https://www.youtube.com/watch?v=" if yt else "https://soundcloud.com/") + code
        d = await catalog_request(m, endpoint, params={"url": source, "format": "json"})
        title, artist, art = (
            d["title"],
            d.get("author_name", "").removesuffix(" - Topic"),
            d.get("thumbnail_url"),
        )
        if not yt and artist and title.endswith(" by " + artist):
            title = title.removesuffix(" by " + artist)
    else:
        title, artist, art, seconds, isrc = await page_tags(m, service, code)
    parts = re.split(r"\s+[-–—]\s+", title, maxsplit=1)
    if service in ("youtube", "soundcloud", "vk", "yandex") and len(parts) == 2:
        artist, title = parts
    return {
        "title": clean(title)[:220],
        "artist": clean(artist)[:180],
        "cover": cover_url(art),
        "seconds": float(seconds or 0),
        "isrc": isrc_code(isrc),
    }


def match_track(rows, meta):
    good = [t for t in rows if meta.get("isrc") and meta["isrc"] == t["isrc"]]
    if good:
        return good[0]["id"]
    a, b = normalize(meta.get("artist")), normalize(meta.get("title"))
    if a and b:
        matches = [
            t["id"]
            for t in rows
            if normalize(t["artist"]) == a
            and normalize(t["title"]) == b
            and not (meta.get("isrc") and t["isrc"] and t["isrc"] != meta["isrc"])
            and (not meta.get("seconds") or abs(t["seconds"] - meta["seconds"]) <= 4)
        ]
        if len(matches) == 1:
            return matches[0]
    return None


@R.post("/api/music/resolve")
async def resolve(request):
    m = request.app[MON]
    m.limit("resolve", 15)
    data = await body(request)
    service, code = catalog_link(field(data, "url", 2000))
    key = service + ":" + code
    cache = m.store.one("SELECT * FROM links WHERE k=?", key)
    meta = json.loads(cache["meta"]) if cache else {}
    track = data.get("track") or (cache or {}).get("track")
    issue = "В вашей медиатеке нет однозначного совпадения. Добавьте файл или привяжите существующий."
    fetched = cache["fetched"] if cache else 0
    if not track:
        if NOW() - fetched > 7 * 86400 or data.get("retry") is True:
            try:
                meta = await metadata(m, service, code)
                fetched = int(NOW())
            except Problem as exc:
                issue = exc.message
            except (
                aiohttp.ClientError,
                asyncio.TimeoutError,
                ValueError,
                IndexError,
                KeyError,
                TypeError,
                AttributeError,
            ):
                issue = "Не удалось получить метаданные. Повторите попытку или привяжите свой файл."
        track = match_track(m.store.rows("SELECT * FROM tracks"), meta)
    if track:
        valid_id(track)
        row = m.store.one("SELECT * FROM tracks WHERE id=?", track)
        check(
            row and (m.store.root / (track + ".mp3")).is_file(),
            "Аудиофайл не найден. Добавьте его заново.",
            404,
        )
        if meta.get("cover") and not row["cover"]:
            m.store.run("UPDATE tracks SET cover=? WHERE id=?", meta["cover"], track)
    if meta or track:
        m.store.run(
            "INSERT OR REPLACE INTO links(k,meta,fetched,track) VALUES(?,?,?,?)",
            key,
            json.dumps(meta),
            fetched,
            track,
        )
    return web.json_response({"track": track, "meta": meta, "issue": None if track else issue})


def inspect_file(path, name):
    # Не исполняем содержимое тегов, обложка допускается только JPEG или PNG.
    try:
        f = mutagen.File(path, easy=True)
        length = float(f.info.length)
    except Exception:
        raise Problem("Нужен читаемый MP3, M4A, WAV, OGG или FLAC.", 422) from None
    check(0 < length <= 7200, "Максимальная длительность файла — 2 часа.", 422)

    def tag(*keys):
        for key in keys:
            with contextlib.suppress(Exception):
                val = f.get(key)
                if val:
                    return clean(val[0] if isinstance(val, list) else val)
        return ""

    title = tag("title", "TIT2")
    artist = tag("artist", "TPE1")
    if not title:
        pair = name.split(" - ", 1)
        title = pair[-1]
        if len(pair) > 1 and not artist:
            artist = pair[0]
    art = None
    isrc = isrc_code(tag("isrc", "TSRC"))
    with contextlib.suppress(Exception):
        full = mutagen.File(path)
        if not isrc and full.tags:
            for key in ("TSRC", "TXXX:ISRC", "TXXX:isrc", "----:com.apple.iTunes:ISRC", "isrc"):
                entry = full.tags.get(key)
                if entry:
                    value = entry[0]
                    isrc = isrc_code(
                        value.decode("ascii", "ignore") if isinstance(value, bytes) else str(value)
                    )
                    if isrc:
                        break
    with contextlib.suppress(Exception):
        if getattr(full, "pictures", None):
            art = full.pictures[0].data
        elif full.tags and hasattr(full.tags, "getall") and full.tags.getall("APIC"):
            art = full.tags.getall("APIC")[0].data
        elif full.tags and "covr" in full.tags:
            art = bytes(full.tags["covr"][0])
    if not art or len(art) > 2 * MIB or not art.startswith((b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")):
        art = None
    return clean(title)[:220] or "Мой трек", clean(artist)[:180], isrc, art


async def transcode(source, dest, fmt):
    exe = env("FFMPEG_PATH") or imageio_ffmpeg.get_ffmpeg_exe()
    proc = await asyncio.create_subprocess_exec(
        exe,
        "-nostdin",
        "-hide_banner",
        "-v",
        "error",
        "-threads",
        "1",
        "-protocol_whitelist",
        "file",
        "-f",
        fmt,
        "-i",
        str(source),
        "-map",
        "0:a:0",
        "-vn",
        "-sn",
        "-dn",
        "-map_metadata",
        "-1",
        "-t",
        "7200",
        "-ac",
        "2",
        "-ar",
        "44100",
        "-codec:a",
        "libmp3lame",
        "-b:a",
        "192k",
        "-threads",
        "1",
        "-y",
        str(dest),
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL,
        env={"PATH": os.defpath, "LANG": "C"},
    )
    try:
        await asyncio.wait_for(proc.wait(), timeout=150)
    except BaseException:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()
        raise
    check(
        proc.returncode == 0 and dest.exists() and dest.stat().st_size > 0,
        "FFmpeg не смог прочитать аудиодорожку. Проверьте формат файла.",
        422,
    )


@R.post("/api/music/upload")
async def upload(request):
    m = request.app[MON]
    m.limit("upload", 12)
    check(not m.music_lock.locked(), "Дождитесь предыдущей загрузки.", 409)
    check(request.content_type == "multipart/form-data", "Выберите аудиофайл.")
    check(
        request.content_length and request.content_length <= MAX_UPLOAD + 65536,
        "Размер файла до 50 МБ.",
        413,
    )
    root = m.store.root
    async with m.music_lock:
        check(shutil.disk_usage(root).free > MAX_UPLOAD + 190 * MIB, "Недостаточно места на диске.", 507)
        check(
            m.store.one("SELECT count(*) AS n FROM tracks")["n"] < 1000,
            "В очереди уже 1000 файлов.",
            409,
        )
        part = await (await request.multipart()).next()
        check(
            isinstance(part, aiohttp.BodyPartReader) and part.name == "file" and part.filename,
            "Выберите файл.",
        )
        suffix = Path(part.filename).suffix.lower()
        formats = {".mp3": "mp3", ".m4a": "mov", ".wav": "wav", ".flac": "flac", ".ogg": "ogg"}
        check(suffix in formats, "Поддерживаются MP3, M4A, FLAC, OGG и WAV.", 415)
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            source = Path(tmp) / ("input" + suffix)
            output = Path(tmp) / "output.mp3"
            size, digest = 0, hashlib.sha256()
            with source.open("wb") as f:
                while chunk := await part.read_chunk(128 * 1024):
                    size += len(chunk)
                    check(size <= MAX_UPLOAD, "Размер файла до 50 МБ.", 413)
                    digest.update(chunk)
                    f.write(chunk)
            fingerprint = digest.hexdigest()
            existing = m.store.one("SELECT id FROM tracks WHERE digest=?", fingerprint)
            if existing and (root / (existing["id"] + ".mp3")).is_file():
                return web.json_response({"id": existing["id"], "existing": True})
            title, artist, isrc, art = await asyncio.to_thread(
                inspect_file, source, Path(part.filename).stem
            )
            try:
                await transcode(source, output, formats[suffix])
            except asyncio.TimeoutError:
                raise Problem(
                    "Конвертация заняла слишком много времени. Попробуйте файл короче.", 422
                ) from None
            length = (await asyncio.to_thread(mutagen.File, output)).info.length
            track = existing["id"] if existing else secrets.token_hex(16)
            output.replace(root / (track + ".mp3"))
            if art:
                (root / (track + ".art")).write_bytes(art)
            if not existing:
                cover = "/api/music/cover?id=" + track if art else ""
                m.store.run(
                    """INSERT INTO tracks(id,title,artist,seconds,isrc,cover,pos,digest)
                   VALUES(?,?,?,?,?,?,(SELECT coalesce(max(pos),-1)+1 FROM tracks),?)""",
                    track,
                    title,
                    artist,
                    length,
                    isrc,
                    cover,
                    fingerprint,
                )
            return web.json_response({"id": track})


@R.get("/api/music")
async def queue(request):
    m = request.app[MON]
    rows = m.store.rows("SELECT id,title,artist,seconds,cover FROM tracks ORDER BY pos")
    return web.json_response({"tracks": rows})


@R.post("/api/music/order")
async def reorder(request):
    m = request.app[MON]
    order = ids(await body(request))
    current = {t["id"] for t in m.store.rows("SELECT id FROM tracks")}
    check(set(order) == current, "Очередь изменилась. Обновите список.", 409)
    with m.store.db:
        m.store.db.executemany("UPDATE tracks SET pos=? WHERE id=?", enumerate(order))
    return web.json_response({"ok": True})


@R.post("/api/music/remove")
async def remove_track(request):
    m = request.app[MON]
    track = valid_id((await body(request)).get("id"))
    check(m.store.run("DELETE FROM tracks WHERE id=?", track), "Трек уже удалён.", 404)
    for extension in (".mp3", ".art"):
        (m.store.root / (track + extension)).unlink(missing_ok=True)
    return web.json_response({"ok": True})


@R.get("/api/music/cover")
async def cover(request):
    m = request.app[MON]
    path = m.store.root / (valid_id(request.query.get("id")) + ".art")
    check(path.is_file(), "Нет обложки.", 404)
    with path.open("rb") as f:
        kind = "image/png" if f.read(4) == b"\x89PNG" else "image/jpeg"
    return web.FileResponse(
        path, headers={"Content-Type": kind, "Cache-Control": "private, max-age=3600"}
    )


@R.get("/api/music/stream")
async def stream(request):
    m = request.app[MON]
    m.limit("stream", 180)
    track = valid_id(request.query.get("id"))
    path = m.store.root / (track + ".mp3")
    check(
        m.store.one("SELECT id FROM tracks WHERE id=?", track) and path.is_file(), "Трек не найден.", 404
    )
    # FileResponse отдаёт файл частями и реализует HEAD, 206, 416 и If-Range.
    # Нулевой суффикс и несколько диапазонов явно отклоняем.
    ranges = request.headers.getall("Range", [])
    if ranges and (
        len(ranges) > 1
        or len(ranges[0]) > 80
        or not re.fullmatch(r"bytes=(?:[0-9]+-[0-9]*|-[0-9]+)", ranges[0])
        or re.fullmatch("bytes=-0+", ranges[0])
    ):
        return web.Response(
            status=416,
            headers={"Content-Range": f"bytes */{path.stat().st_size}", "Accept-Ranges": "bytes"},
        )
    return web.FileResponse(
        path,
        chunk_size=128 * 1024,
        headers={
            "Content-Type": "audio/mpeg",
            "Accept-Ranges": "bytes",
            "Cache-Control": "private, no-store",
        },
    )


PANEL = r"""<!doctype html>
<html lang="ru" data-theme="dark">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover" />
    <meta name="color-scheme" content="dark light" />
    <title>Playerok Monitor</title>
    <!--TELEGRAM-->
    <style>
      :root {
        --bg: #0a101d;
        --sheet: rgba(26, 35, 55, 0.69);
        --float: rgba(26, 35, 55, 0.91);
        --surface: #192439;
        --fg: #f1f5ff;
        --muted: #a4b1ca;
        --soft: #8495b3;
        --accent: #90cdff;
        --solid: #9cd6ff;
        --ink: #071e38;
        --glass: rgba(151, 183, 247, 0.09);
        --line: rgba(192, 214, 255, 0.13);
        --glow: #497cf942;
        --aqua: #36d9df25;
        --active: rgba(116, 191, 255, 0.14);
        --shadow: 0 20px 60px #0002;
        --success: #67e3bd;
        --error: #ffacac;
        --safe: max(18px, env(safe-area-inset-bottom));
        color-scheme: dark;
      }
      [data-theme="light"] {
        --bg: #eef3fb;
        --sheet: rgba(255, 255, 255, 0.68);
        --float: rgba(244, 249, 255, 0.94);
        --surface: #fff;
        --fg: #101e37;
        --muted: #485d78;
        --soft: #65758c;
        --accent: #175ea8;
        --solid: #145eae;
        --ink: #fff;
        --glass: rgba(36, 78, 143, 0.06);
        --line: rgba(45, 87, 146, 0.13);
        --glow: #95b5ff77;
        --aqua: #5adbd346;
        --active: rgba(65, 150, 245, 0.13);
        --shadow: 0 16px 50px #264e8520;
        --success: #14765f;
        --error: #ae243d;
        color-scheme: light;
      }
      * {
        box-sizing: border-box;
        -webkit-tap-highlight-color: transparent;
      }
      [hidden] {
        display: none !important;
      }
      html,
      body {
        margin: 0;
        min-height: 100%;
        background: var(--bg);
        color: var(--fg);
      }
      body {
        display: flex;
        flex-direction: column;
        height: 100dvh;
        height: var(--tg-viewport-height, 100dvh);
        overflow: hidden;
        font:
          15px/1.45 -apple-system,
          BlinkMacSystemFont,
          "Segoe UI",
          Arial,
          sans-serif;
        letter-spacing: -0.012em;
      }
      body:before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        background:
          radial-gradient(ellipse at 15% -8%, var(--glow), transparent 58%),
          radial-gradient(ellipse at 100% 36%, var(--aqua), transparent 49%),
          radial-gradient(ellipse at 20% 104%, var(--glow), transparent 55%);
      }
      button,
      input,
      textarea,
      select {
        font: inherit;
        color: inherit;
        letter-spacing: inherit;
        min-width: 0;
      }
      button,
      select,
      input[type="checkbox"],
      input[type="range"],
      summary {
        cursor: pointer;
      }
      button,
      label.btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        background: var(--glass);
        border: 1px solid var(--line);
        min-height: 42px;
        padding: 9px 16px;
        border-radius: 15px;
        font-weight: 600;
        transition: 0.18s ease;
        line-height: 1.25;
      }
      button {
        transition:
          transform 0.16s ease,
          filter 0.16s ease;
      }
      button:active,
      label.btn:active {
        transform: scale(0.97);
      }
      button:disabled {
        opacity: 0.45;
        cursor: default;
      }
      button:focus-visible,
      input:focus-visible,
      textarea:focus-visible,
      select:focus-visible,
      summary:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
      }
      @media (hover: hover) {
        button:not(:disabled):hover,
        .btn:hover {
          filter: brightness(1.1);
          background-color: var(--active);
        }
        button.primary:not(:disabled):hover {
          background: var(--solid);
        }
      }
      button.icon {
        padding: 0;
        min-width: 42px;
        width: 42px;
        border-radius: 50%;
      }
      button.bare {
        background: transparent;
        border: 0;
        color: var(--muted);
        padding: 6px;
      }
      button.primary {
        border: 0;
        background: var(--solid);
        color: var(--ink);
      }
      button.active {
        background: var(--active);
        color: var(--accent);
      }
      svg {
        width: 21px;
        height: 21px;
        flex: none;
        display: block;
        pointer-events: none;
      }
      i[data-icon] {
        display: inline-flex;
        flex: none;
      }
      input:not([type="checkbox"], [type="file"], [type="range"]),
      textarea,
      select {
        display: block;
        width: 100%;
        min-height: 46px;
        padding: 11px 14px;
        background: var(--glass);
        border: 1px solid var(--line);
        border-radius: 15px;
        font-size: 16px;
        resize: vertical;
      }
      input::placeholder,
      textarea::placeholder {
        color: var(--soft);
        font-size: 14px;
      }
      textarea {
        min-height: 86px;
      }
      option {
        background: var(--surface);
        color: var(--fg);
      }
      input[type="checkbox"] {
        accent-color: var(--accent);
        width: 19px;
        height: 19px;
        flex: none;
        margin: 0;
      }
      input.switch {
        appearance: none;
        background: var(--glass);
        border: 1px solid var(--line);
        border-radius: 16px;
        width: 44px;
        height: 26px;
        transition: 0.2s;
        position: relative;
      }
      input.switch:after {
        content: "";
        background: var(--muted);
        position: absolute;
        top: 3px;
        left: 3px;
        width: 18px;
        height: 18px;
        border-radius: 50%;
        transition: 0.2s;
      }
      input.switch:checked {
        background: var(--solid);
      }
      input.switch:checked:after {
        background: var(--ink);
        transform: translateX(18px);
      }
      input[type="range"] {
        appearance: none;
        height: 5px;
        display: block;
        min-height: 0;
        margin: 12px 0;
        border-radius: 8px;
        width: 100%;
        background: linear-gradient(to right, var(--accent) var(--pct, 0%), var(--line) var(--pct, 0%));
      }
      input[type="range"]::-webkit-slider-thumb {
        appearance: none;
        background: var(--fg);
        width: 14px;
        height: 14px;
        border-radius: 50%;
        box-shadow: 0 2px 5px #0003;
      }
      h1,
      h2,
      h3,
      p {
        margin: 0;
      }
      h1 {
        font-size: clamp(26px, 4vw, 36px);
        letter-spacing: -0.045em;
        line-height: 1.16;
      }
      h2 {
        font-size: 20px;
        letter-spacing: -0.028em;
      }
      h3 {
        font-size: 16px;
        letter-spacing: -0.02em;
      }
      p,
      small,
      .muted {
        color: var(--muted);
      }
      small,
      .small {
        font-size: 13px;
        line-height: 1.45;
      }
      b,
      strong {
        font-weight: 630;
      }
      .row {
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 0;
      }
      .between {
        justify-content: space-between;
      }
      .flex {
        flex: 1;
        min-width: 0;
      }
      .col {
        display: flex;
        flex-direction: column;
        gap: 14px;
        min-width: 0;
      }
      .wrap {
        flex-wrap: wrap;
      }
      .cut {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        display: block;
      }
      .block {
        width: 100%;
      }
      .right {
        text-align: right;
      }
      .glass {
        border: 1px solid var(--line);
        border-radius: 26px;
        background: var(--sheet);
        box-shadow:
          inset 0 1px 0 #ffffff0d,
          var(--shadow);
        backdrop-filter: blur(32px) saturate(130%);
        -webkit-backdrop-filter: blur(32px) saturate(130%);
        min-width: 0;
      }
      .pad {
        padding: 22px;
      }
      .pill {
        border-radius: 100px;
        padding: 5px 10px;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        background: var(--glass);
        color: var(--muted);
        white-space: nowrap;
      }
      .pill.good {
        color: var(--success);
      }
      .point {
        height: 7px;
        width: 7px;
        border-radius: 50%;
        background: currentColor;
        box-shadow: 0 0 10px currentColor;
      }
      .brand {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 18px;
        font-weight: 670;
        letter-spacing: -0.04em;
      }
      .brand span {
        color: var(--muted);
        font-weight: 460;
      }
      .logo {
        background: linear-gradient(135deg, #b1f3ff, #4896fb 57%, #465aca);
        color: #fff;
        width: 40px;
        height: 40px;
        border-radius: 14px;
        display: grid;
        place-items: center;
        box-shadow:
          inset 0 1px 1px #fff8,
          0 5px 22px #178eff30;
      }
      .logo svg {
        width: 73%;
        height: 73%;
      }
      #login {
        position: relative;
        min-height: 0;
        flex: 1;
        display: grid;
        overflow: auto;
        place-items: safe center;
        padding: 24px 16px;
      }
      .login-box {
        padding: 36px 28px;
        width: min(100%, 410px);
        text-align: center;
        align-items: center;
        gap: 20px;
        border-radius: 32px;
      }
      .login-box .logo {
        width: 78px;
        height: 78px;
        border-radius: 26px;
        margin: 3px auto 8px;
        transform: rotate(-7deg);
      }
      .login-box h1 {
        font-size: 29px;
      }
      .login-box p {
        max-width: 300px;
        margin: 9px auto 0;
      }
      .login-box small {
        max-width: 300px;
      }
      .login-box button {
        width: 100%;
        min-height: 52px;
        border-radius: 18px;
        gap: 12px;
        font-size: 16px;
      }
      #vk {
        background: #1674e8;
        color: white;
        border-color: #ffffff29;
      }
      #google {
        background: #fff;
        color: #172030;
        border-color: #0001;
      }
      #authError,
      #playerError,
      .error {
        color: var(--error);
        overflow-wrap: anywhere;
      }
      #main {
        position: relative;
        margin: 0 auto;
        width: min(100%, 1080px);
        flex: 1;
        min-height: 0;
        overflow: auto;
        scrollbar-width: none;
        padding: max(20px, env(safe-area-inset-top)) 24px 16px;
      }
      #main::-webkit-scrollbar {
        display: none;
      }
      header {
        margin-bottom: 28px;
      }
      .account {
        font-size: 14px;
        color: var(--muted);
        max-width: 160px;
      }
      .topline {
        margin: 0 0 20px;
      }
      .topline small {
        display: block;
        margin-top: 5px;
      }
      .grid {
        display: grid;
        grid-template-columns: minmax(0, 1.16fr) minmax(0, 1fr);
        gap: 18px;
        align-items: start;
      }
      #messageLayout {
        grid-template-columns: minmax(285px, 0.82fr) minmax(0, 1.22fr);
      }
      .page {
        animation: appear 0.3s ease both;
      }
      @keyframes appear {
        from {
          opacity: 0;
          transform: translateY(5px);
        }
        to {
          opacity: 1;
          transform: none;
        }
      }
      #dock {
        position: relative;
        margin: 0 auto var(--safe);
        flex: none;
        width: min(calc(100% - 24px), 530px);
        z-index: 10;
        display: flex;
        flex-direction: column;
        gap: 8px;
      }
      nav.glass {
        display: flex;
        padding: 6px;
        gap: 3px;
        box-shadow: 0 10px 45px #030e222b;
        background: var(--float);
        border-radius: 26px;
      }
      nav button {
        flex: 1;
        font-size: 12px;
        color: var(--muted);
        flex-direction: column;
        min-height: 57px;
        border: 0;
        gap: 4px;
        background: none;
        padding: 7px 1px;
        border-radius: 20px;
        font-weight: 540;
        position: relative;
      }
      nav button.active {
        font-weight: 650;
      }
      nav button svg {
        width: 22px;
        height: 22px;
      }
      #badge {
        position: absolute;
        top: 3px;
        left: calc(50% + 8px);
        background: var(--solid);
        color: var(--ink);
        font-size: 10px;
        min-width: 16px;
        height: 16px;
        line-height: 16px;
        padding: 0 4px;
        border-radius: 10px;
      }
      #snack {
        pointer-events: none;
        position: fixed;
        left: 50%;
        transform: translateX(-50%);
        bottom: calc(99px + var(--safe));
        width: max-content;
        max-width: calc(100% - 32px);
        padding: 12px 19px;
        border-radius: 18px;
        z-index: 50;
        font-size: 14px;
        text-align: center;
        background: var(--surface);
        box-shadow: var(--shadow);
        border: 1px solid var(--line);
        overflow-wrap: anywhere;
      }
      #connError {
        margin: -12px 0 22px;
        padding: 12px 16px;
        color: var(--error);
        font-size: 14px;
      }
      .tools {
        padding: 15px;
        gap: 8px;
      }
      .tools input {
        border-radius: 17px !important;
      }
      .segment {
        display: flex;
        gap: 4px;
        background: var(--glass);
        border-radius: 15px;
        padding: 4px;
      }
      .segment button {
        flex: 1;
        border: 0;
        border-radius: 12px;
        background: transparent;
        font-size: 13px;
        color: var(--muted);
        min-height: 34px;
        padding: 7px 12px;
      }
      .segment button.active {
        background: var(--surface);
        color: var(--fg);
        box-shadow: 0 2px 6px #0001;
      }
      .list {
        padding: 0 9px 9px;
        max-height: 58vh;
        overflow-y: auto;
        scrollbar-width: thin;
      }
      .person {
        display: flex;
        align-items: center;
        width: 100%;
        gap: 13px;
        padding: 14px 10px;
        background: none;
        border: 0;
        border-radius: 17px;
        text-align: left;
        font-weight: 400;
      }
      .person + .person {
        position: relative;
      }
      .person + .person:before {
        content: "";
        position: absolute;
        top: 0;
        left: 68px;
        right: 8px;
        border-top: 1px solid var(--line);
      }
      .person.selected {
        background: var(--active);
      }
      .person.flash {
        animation: flash 2s ease-out;
      }
      @keyframes flash {
        from {
          background: #50c5fc60;
        }
        to {
          background: transparent;
        }
      }
      .avatar {
        display: grid;
        place-items: center;
        background: linear-gradient(140deg, hsl(var(--h) 86% 76%), hsl(calc(var(--h) + 28) 61% 50%));
        box-shadow: inset 0 1px #fff6;
        color: white;
        flex: none;
        width: 46px;
        height: 46px;
        border-radius: 50%;
        font-weight: 640;
        font-size: 18px;
      }
      .preview {
        color: var(--muted);
        font-size: 14px;
        line-height: 1.4;
        margin-top: 4px;
      }
      .person time,
      .line small {
        font-size: 12px;
        color: var(--muted);
        white-space: nowrap;
      }
      .counter {
        color: var(--ink);
        background: var(--solid);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 18px;
        min-width: 20px;
        height: 20px;
        padding: 0 6px;
        font-size: 12px;
        font-weight: 600;
      }
      .blank {
        display: flex;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 38px 22px;
        gap: 8px;
        flex-direction: column;
        color: var(--muted);
        font-size: 14px;
      }
      .blank b {
        color: var(--fg);
        font-size: 17px;
      }
      .blank i {
        padding: 15px;
        border-radius: 21px;
        background: var(--active);
        color: var(--accent);
        margin-bottom: 6px;
      }
      .blank svg {
        width: 28px;
        height: 28px;
      }
      #thread {
        height: clamp(400px, calc(100dvh - 300px), 710px);
        display: flex;
        flex-direction: column;
        overflow: hidden;
      }
      #thread > .blank {
        height: 100%;
      }
      .thread-title {
        border-bottom: 1px solid var(--line);
        padding: 16px 18px;
      }
      .thread-title .avatar {
        width: 38px;
        height: 38px;
        font-size: 15px;
      }
      #back {
        display: none;
      }
      .dialogue {
        display: flex;
        flex-direction: column;
        gap: 10px;
        overflow: auto;
        min-height: 0;
        padding: 18px;
        flex: 1;
        scrollbar-width: thin;
      }
      .bubble {
        max-width: 86%;
        align-self: flex-start;
        background: var(--glass);
        padding: 12px 15px 8px;
        white-space: pre-wrap;
        overflow-wrap: anywhere;
        border-radius: 18px 18px 18px 5px;
      }
      .bubble.mine {
        background: var(--solid);
        color: var(--ink);
        align-self: flex-end;
        border-radius: 18px 18px 5px 18px;
      }
      .bubble time {
        display: block;
        font-size: 11px;
        margin: 3px 0 0;
        opacity: 0.7;
        text-align: right;
      }
      .compose {
        padding: 12px;
        gap: 8px;
      }
      .compose input {
        flex: 1;
      }
      .compose .icon {
        width: 46px;
        height: 46px;
      }
      .line {
        padding: 13px 0;
        gap: 12px;
      }
      .line + .line {
        border-top: 1px solid var(--line);
      }
      .line b {
        display: block;
        overflow-wrap: anywhere;
      }
      .line small {
        display: block;
        margin-top: 3px;
        white-space: normal;
      }
      .line .price {
        white-space: nowrap;
      }
      .line .tile {
        display: grid;
        place-items: center;
        background: var(--active);
        color: var(--accent);
        width: 41px;
        height: 41px;
        flex: none;
        border-radius: 13px;
      }
      details {
        border-top: 1px solid var(--line);
        padding-top: 14px;
      }
      summary {
        font-weight: 600;
      }
      details > .col {
        margin-top: 14px;
      }
      #ledger {
        max-height: 210px;
        overflow: auto;
      }
      #assistantLog {
        flex: none;
        max-height: 350px;
        margin: 0 -6px;
        padding: 5px 6px;
      }
      #orders,
      #items {
        max-height: 52vh;
        overflow: auto;
        padding-right: 6px;
      }
      #player {
        position: relative;
        overflow: hidden;
        text-align: center;
        padding: 29px;
        isolation: isolate;
      }
      #haze {
        position: absolute;
        inset: -25%;
        background:
          radial-gradient(ellipse at 24% 16%, #5383e8, transparent 64%),
          radial-gradient(ellipse at 85% 60%, #36cee0, transparent 60%);
        opacity: 0.35;
        filter: blur(55px) saturate(1.3);
        background-size: cover;
        z-index: -1;
      }
      #art {
        margin: 0 auto 22px;
        width: min(81%, 330px, clamp(185px, calc(100dvh - 610px), 330px));
        aspect-ratio: 1/1;
        border-radius: 8%;
        overflow: hidden;
        box-shadow:
          0 20px 46px #00132935,
          inset 0 1px #ffffff40;
        transition: transform 0.42s cubic-bezier(0.22, 0.68, 0.2, 1);
        transform: scale(0.95);
      }
      #player.running #art {
        transform: scale(1);
      }
      .artwork {
        position: relative;
        background:
          radial-gradient(ellipse at 20% 12%, #8ce5ff, transparent 49%),
          radial-gradient(ellipse at 72% 93%, #8b70dd, transparent 56%),
          linear-gradient(145deg, #4079c9, #22255e 70%);
        display: grid;
        place-items: center;
        flex: none;
        overflow: hidden;
      }
      .disc {
        position: absolute;
        width: 70%;
        aspect-ratio: 1/1;
        border-radius: 50%;
        background:
          radial-gradient(circle, #e4f4ff 0 2.5%, #5377c4 3%, #5999e9 18%, transparent 18.5%),
          repeating-radial-gradient(circle, #121d4844 0 1px, transparent 2px 4px),
          conic-gradient(#0c1e47, #89e4ed, #2c3876, #0e1a45, #9894e7, #2a4482, #0c1e47);
        box-shadow:
          inset 0 0 0 2px #ffffff25,
          0 16px 22px #07113355;
        animation: spin 10s linear infinite;
        animation-play-state: paused;
      }
      .artwork img {
        position: absolute;
        inset: 0;
        object-fit: cover;
        width: 100%;
        height: 100%;
      }
      .running .disc {
        animation-play-state: running;
      }
      @keyframes spin {
        to {
          transform: rotate(360deg);
        }
      }
      #trackTitle {
        font-size: 23px;
        letter-spacing: -0.035em;
        line-height: 1.3;
      }
      #artist {
        margin: 2px 0 21px;
      }
      #play svg {
        fill: none;
      }
      #player time,
      .num {
        font-variant-numeric: tabular-nums;
        color: var(--muted);
        font-size: 12px;
      }
      .controls {
        justify-content: space-between;
        max-width: 380px;
        margin: 13px auto 22px;
        gap: 3px;
      }
      .controls button.on {
        background: var(--active);
        color: var(--accent);
      }
      .controls .skip {
        color: var(--fg);
      }
      .skip svg {
        width: 26px;
        height: 26px;
      }
      #play {
        width: 62px;
        height: 62px;
        background: var(--fg);
        color: var(--bg);
        box-shadow: 0 3px 18px #0002;
      }
      #play svg {
        width: 27px;
        height: 27px;
      }
      .volume {
        color: var(--muted);
        gap: 14px;
      }
      .volume svg {
        width: 17px;
        height: 17px;
      }
      #queue {
        max-height: 420px;
        overflow: auto;
        scrollbar-width: thin;
      }
      .track {
        border-radius: 13px;
        gap: 4px;
        padding: 5px 1px;
      }
      .track.current {
        color: var(--accent);
        background: var(--active);
      }
      .track .artwork,
      #mini .artwork {
        border-radius: 10px;
        width: 42px;
        height: 42px;
      }
      .track > button.bare.flex,
      #miniOpen {
        justify-content: flex-start;
        text-align: left;
        color: inherit;
        gap: 11px;
      }
      .track .icon {
        min-width: 35px;
        width: 35px;
      }
      .handle {
        cursor: grab;
        touch-action: none;
        user-select: none;
        min-width: 29px !important;
      }
      .track.drag {
        opacity: 0.6;
        background: var(--active);
      }
      .handle svg {
        width: 19px;
      }
      #mini {
        padding: 3px 10px;
        border-radius: 20px;
        background: var(--float);
      }
      #resolveForm .icon {
        border-radius: 15px;
        width: 46px;
        height: 46px;
      }
      #addPanel details {
        border: 0;
        padding: 0;
        font-size: 13px;
        color: var(--muted);
      }
      #addPanel summary {
        font-weight: 500;
      }
      #addPanel details p {
        margin-top: 6px;
      }
      #feedback {
        border-radius: 16px;
        background: var(--glass);
        padding: 14px;
      }
      #policy {
        padding: 0 10px;
        text-align: center;
        font-size: 12px;
      }
      @media (min-width: 761px) {
        #main.playing #thread {
          height: clamp(340px, calc(100dvh - 370px), 710px);
        }
        #main.playing .list {
          max-height: clamp(230px, calc(100dvh - 504px), 580px);
        }
        #main:not(.playing) .list {
          max-height: clamp(285px, calc(100dvh - 434px), 580px);
        }
      }
      @media (max-width: 760px) {
        #main {
          padding: 18px 14px 14px;
        }
        header {
          margin-bottom: 23px;
        }
        header .brand {
          font-size: 16px;
          gap: 8px;
        }
        .brand .logo {
          width: 35px;
          height: 35px;
          border-radius: 12px;
        }
        header .account {
          display: none;
        }
        header .row {
          gap: 7px;
        }
        header button.icon {
          width: 37px;
          min-width: 37px;
          min-height: 37px;
        }
        header button svg {
          width: 18px;
        }
        .grid,
        #messageLayout {
          grid-template-columns: 100%;
          gap: 14px;
        }
        .topline {
          margin-bottom: 15px;
        }
        #messageLayout:not(.in-chat) #thread,
        #messageLayout.in-chat #allChats,
        .in-chat #thread > .blank {
          display: none;
        }
        #main.reading #chats .topline,
        #main.reading header,
        #main.reading ~ #dock {
          display: none;
        }
        #main.reading {
          padding: 9px;
          overflow: hidden;
        }
        #main.reading #connError {
          margin: 0 0 8px;
        }
        #thread {
          height: calc(100dvh - 18px);
          height: calc(var(--tg-viewport-height, 100dvh) - 18px);
        }
        #back {
          display: flex;
        }
        .thread-title {
          padding: 12px;
          gap: 8px;
        }
        .tools {
          padding: 13px;
        }
        .list {
          max-height: none;
        }
        .person {
          padding: 14px 7px;
          gap: 11px;
        }
        .person + .person:before {
          left: 61px;
        }
        .avatar {
          width: 43px;
          height: 43px;
        }
        .pad {
          padding: 17px;
        }
        .glass {
          border-radius: 23px;
        }
        #addPanel {
          gap: 9px;
          padding: 14px;
        }
        #player {
          padding: 18px;
        }
        #art {
          width: min(72%, 270px, clamp(155px, calc(100dvh - 635px), 270px));
          margin-bottom: 14px;
        }
        #artist {
          margin-bottom: 14px;
        }
        .controls {
          margin: 9px auto 15px;
        }
        #play {
          width: 56px;
          height: 56px;
        }
        #musicGrid {
          display: flex;
          flex-direction: column;
          align-items: stretch;
        }
        #musicSide {
          display: contents;
        }
        #addPanel {
          order: -1;
        }
        #trackTitle {
          font-size: 21px;
        }
        #queue {
          max-height: none;
        }
        .track {
          gap: 0;
        }
        #orders,
        #items {
          max-height: 46dvh;
        }
      }
      @media (max-width: 380px) {
        header .brand span {
          display: none;
        }
        nav button {
          font-size: 11px;
        }
        .avatar {
          width: 38px;
          height: 38px;
        }
        .pill {
          padding: 5px 7px;
        }
        .pad {
          padding: 14px;
        }
        .login-box {
          padding: 25px 18px;
        }
      }
      @media (prefers-reduced-motion: reduce) {
        * {
          animation: none !important;
          transition: none !important;
        }
      }
    </style>
  </head>
  <body>
    <section id="login">
      <div class="glass login-box col">
        <div class="logo"><i data-icon="brand"></i></div>
        <div>
          <h1>Playerok Monitor</h1>
          <p>Чаты, заказы и музыка в одной панели продавца</p>
        </div>
        <div class="col block">
          <button id="vk">
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path
                d="M1 5h4c.3 4.9 2.7 8 4.4 8.3V5h3.8v4.8C15 9.7 17 7.5 18 5h4c-.8 3-3.1 5.7-5 6.8 2 1 4.6 3.3 5.7 7.2h-4.3c-1-2.4-3-4.2-5.2-4.6V19h-.6C5.1 19 1.3 13.3 1 5Z"
              />
            </svg>
            Войти через VK
          </button>
          <button id="google">
            <svg viewBox="0 0 24 24">
              <path
                fill="#4285f4"
                d="M22.6 12.2q0-1-.2-2H12v4h6a5.5 5.5 0 0 1-2.3 3.5v2.7h3.5c2.1-1.9 3.4-4.7 3.4-8.2Z"
              />
              <path
                fill="#34a853"
                d="M12 23c3 0 5.5-1 7.2-2.6l-3.5-2.7a6.7 6.7 0 0 1-10-3.5H2.1V17A11 11 0 0 0 12 23Z"
              />
              <path fill="#fbbc05" d="M5.7 14.2a7 7 0 0 1 0-4.4V7H2.1A11 11 0 0 0 2.1 17Z" />
              <path
                fill="#ea4335"
                d="M12 5.3c1.7 0 3.2.6 4.3 1.6l3.1-3A10.5 10.5 0 0 0 12 1 11 11 0 0 0 2.1 7l3.6 2.8A6.7 6.7 0 0 1 12 5.3Z"
              />
            </svg>
            Войти через Google
          </button>
        </div>
        <small id="authNote">
          Обе кнопки имитируют вход. Доступ проверяется через Telegram. Вводить пароль не нужно.
        </small>
        <div role="alert" id="authError" hidden></div>
      </div>
    </section>
    <main id="main" hidden>
      <header class="row between">
        <div class="brand">
          <div class="logo"><i data-icon="brand"></i></div>
          <div>
            Playerok
            <span>Monitor</span>
          </div>
        </div>
        <div class="row">
          <span class="cut account" id="account"></span>
          <span class="pill" id="state"></span>
          <button class="icon" id="theme" aria-label="Переключить тему"></button>
        </div>
      </header>
      <div hidden class="glass" id="connError"></div>
      <section class="page" id="chats">
        <div class="row between topline">
          <div>
            <h1>Переписки</h1>
            <small id="chatCount"></small>
          </div>
          <div class="row">
            <button class="icon" id="sound" aria-label="Звук уведомлений"></button>
            <button class="icon" data-refresh aria-label="Обновить"><i data-icon="refresh"></i></button>
          </div>
        </div>
        <div class="grid" id="messageLayout">
          <div class="glass" id="allChats">
            <div class="col tools">
              <input type="search" id="search" placeholder="Поиск по чатам" aria-label="Поиск по чатам" />
              <div class="segment">
                <button id="all" class="active">Все</button>
                <button id="unread">Непрочитанные</button>
              </div>
            </div>
            <div class="list">
              <div id="people"></div>
              <button class="block" id="moreChats" hidden>Ещё чаты</button>
            </div>
          </div>
          <div class="glass" id="thread">
            <div class="blank" id="choose">
              <i data-icon="chat"></i>
              <b>Выберите переписку</b>
              Здесь можно прочитать сообщения
              <br />
              и ответить покупателю.
            </div>
            <div class="row thread-title" id="threadTitle" hidden>
              <button class="icon bare" id="back" aria-label="Назад"><i data-icon="back"></i></button>
              <div id="who" class="row flex"></div>
            </div>
            <div class="dialogue" id="messages" hidden></div>
            <form class="row compose" id="sendForm" hidden>
              <input
                autocomplete="off"
                id="reply"
                required
                maxlength="1500"
                placeholder="Ваше сообщение"
                aria-label="Ваше сообщение"
              />
              <button class="icon primary" aria-label="Отправить"><i data-icon="send"></i></button>
            </form>
          </div>
        </div>
      </section>
      <section class="page" id="goods" hidden>
        <div class="row between topline">
          <div>
            <h1>Товары</h1>
            <small>Публикация и автоматизация</small>
          </div>
          <button class="icon" data-refresh aria-label="Обновить"><i data-icon="refresh"></i></button>
        </div>
        <div class="grid">
          <div class="col">
            <article class="glass pad col">
              <div class="row between">
                <h2>Мои лоты</h2>
                <span id="selection" class="pill"></span>
              </div>
              <select id="itemStatus" aria-label="Статус лотов">
                <option value="">Все статусы</option>
                <option value="APPROVED">В продаже</option>
                <option value="DRAFT">Черновики</option>
                <option value="DISCONTINUED">Снятые</option>
                <option value="EXPIRED">Истёкшие</option>
              </select>
              <div id="items"></div>
              <button id="moreItems" hidden>Показать ещё</button>
              <button class="primary" id="publish" disabled>Авто-выставить</button>
              <small>Отметьте до 20 готовых к публикации лотов. Используется только бесплатный тариф.</small>
            </article>
            <article class="glass pad col">
              <h3>Журнал действий</h3>
              <div id="ledger" class="small muted"></div>
            </article>
          </div>
          <article class="glass pad col">
            <h2>Помощники</h2>
            <label class="row between">
              <b>Автоответ после R</b>
              <input type="checkbox" class="switch" id="autoReply" />
            </label>
            <small>Когда покупатель пишет отдельную букву R. Не чаще раза в минуту в каждом чате.</small>
            <textarea
              id="answer"
              maxlength="800"
              placeholder="Здравствуйте! Чем могу помочь?"
              aria-label="Текст автоответа"
            ></textarea>
            <label class="row between">
              <b>Автовыдача</b>
              <input type="checkbox" class="switch" id="deliver" />
            </label>
            <small>Одна строка из запаса лота на новую оплаченную продажу без спора.</small>
            <details>
              <summary>Пополнить запас</summary>
              <form class="col" id="stockForm">
                <select id="stockItem" aria-label="Лот для выдачи"></select>
                <textarea
                  required
                  maxlength="30000"
                  id="lines"
                  placeholder="Каждая строка — отдельная выдача"
                  aria-label="Запас выдачи"
                ></textarea>
                <small>Строки хранятся в базе. Не добавляйте логины, пароли или ключи доступа.</small>
                <button>Добавить в запас</button>
              </form>
            </details>
            <details>
              <summary>Автоподнятие</summary>
              <div class="col">
                <small>
                  Раз в 6 часов, если площадка предлагает бесплатный тариф. Снимите все отметки, чтобы
                  отключить.
                </small>
                <div id="boost"></div>
                <small id="boostCount"></small>
                <button id="resetBoost">Снять все отметки</button>
              </div>
            </details>
            <button class="primary" id="save">Сохранить настройки</button>
          </article>
        </div>
      </section>
      <section class="page" id="sales" hidden>
        <div class="row between topline">
          <div>
            <h1>Заказы</h1>
            <small>История продаж и помощник</small>
          </div>
          <button class="icon" data-refresh aria-label="Обновить"><i data-icon="refresh"></i></button>
        </div>
        <div class="grid">
          <article class="glass pad col">
            <div class="segment">
              <button class="active" id="history">Все сделки</button>
              <button id="completed">Завершённые</button>
            </div>
            <div id="orders"></div>
            <button hidden id="moreOrders">Показать ещё</button>
          </article>
          <article class="glass pad col">
            <div class="row between">
              <h2>ИИ-помощник</h2>
              <button class="icon bare" id="clearAi" aria-label="Очистить диалог">
                <i data-icon="bin"></i>
              </button>
            </div>
            <div id="assistantLog" class="dialogue"></div>
            <form id="askForm" class="row">
              <input
                maxlength="3000"
                autocomplete="off"
                id="question"
                required
                placeholder="Задайте вопрос"
                aria-label="Ваш вопрос"
              />
              <button class="icon primary" aria-label="Спросить"><i data-icon="send"></i></button>
            </form>
            <small id="aiHint"></small>
          </article>
        </div>
      </section>
      <section class="page" id="music" hidden>
        <div class="row between topline">
          <div>
            <h1>Музыка</h1>
            <small>Личная медиатека</small>
          </div>
          <label class="btn" for="file" tabindex="0" id="uploadButton">
            <i data-icon="plus"></i>
            Файл
          </label>
          <input type="file" hidden id="file" accept=".mp3,.m4a,.wav,.flac,.ogg" multiple />
        </div>
        <div class="grid" id="musicGrid">
          <article class="glass" id="player">
            <div id="haze"></div>
            <div class="artwork" id="art"><div class="disc"></div></div>
            <h2 id="trackTitle" class="cut">Добавьте трек</h2>
            <p id="artist" class="cut">MP3, M4A, FLAC, OGG или WAV</p>
            <input
              type="range"
              id="position"
              min="0"
              max="100"
              value="0"
              step=".01"
              aria-label="Позиция трека"
              disabled
            />
            <div class="row between">
              <time id="current">0:00</time>
              <time id="total">0:00</time>
            </div>
            <div class="row controls">
              <button class="icon bare" id="shuffle" aria-label="Перемешать">
                <i data-icon="shuffle"></i>
              </button>
              <button class="icon bare skip" id="prev" aria-label="Предыдущий">
                <i data-icon="prev"></i>
              </button>
              <button class="icon primary" id="play" aria-label="Воспроизведение">
                <i data-icon="play"></i>
              </button>
              <button class="icon bare skip" id="next" aria-label="Следующий">
                <i data-icon="next"></i>
              </button>
              <button class="icon bare" id="repeat" aria-label="Повтор"><i data-icon="repeat"></i></button>
            </div>
            <div class="row volume">
              <i data-icon="quiet"></i>
              <input type="range" id="volume" min="0" max="1" step=".01" value="1" aria-label="Громкость" />
              <i data-icon="sound"></i>
            </div>
            <div id="playerError" role="alert" hidden>
              <p></p>
              <button id="retryPlay">Повторить</button>
            </div>
          </article>
          <div class="col" id="musicSide">
            <article class="glass pad col" id="addPanel">
              <form class="row" id="resolveForm">
                <input
                  type="url"
                  id="link"
                  placeholder="Вставь ссылку"
                  required
                  maxlength="2000"
                  aria-label="Ссылка на трек"
                />
                <button class="icon primary" aria-label="Найти трек"><i data-icon="search"></i></button>
              </form>
              <details>
                <summary>Поиск по ссылке в ваших файлах</summary>
                <p>
                  Поддерживаются ссылки Spotify, Apple Music, YouTube, YouTube Music, SoundCloud, Deezer, VK и
                  Яндекс Музыки. Для воспроизведения нужна ваша копия трека.
                </p>
              </details>
              <div id="transfer" class="small" role="status" hidden></div>
              <div id="feedback" class="col" hidden>
                <p id="reason" class="small"></p>
                <select id="match" aria-label="Файл для привязки"></select>
                <div class="row wrap">
                  <button id="bind" class="primary flex">Привязать</button>
                  <button id="retryLink">Повторить</button>
                </div>
              </div>
            </article>
            <article class="glass pad col">
              <div class="row between">
                <h2>Очередь</h2>
                <span class="pill" id="queueCount">0</span>
              </div>
              <div id="queue"></div>
              <small id="dragHint">Перетащите трек за значок слева, чтобы изменить порядок.</small>
            </article>
            <p id="policy">Только для личного использования. Контент не распространяется третьим лицам.</p>
          </div>
        </div>
      </section>
    </main>
    <audio id="audio" preload="metadata" playsinline></audio>
    <div id="dock" hidden>
      <div class="glass row" id="mini" hidden>
        <button id="miniOpen" class="flex bare"></button>
        <button class="icon bare" id="miniPlay" aria-label="Пуск или пауза"></button>
        <button class="icon bare" id="miniNext" aria-label="Следующий"><i data-icon="next"></i></button>
      </div>
      <nav class="glass" aria-label="Основные разделы">
        <button class="active" data-page="chats">
          <i data-icon="chat"></i>
          Чаты
          <span id="badge" hidden></span>
        </button>
        <button data-page="goods">
          <i data-icon="box"></i>
          Товары
        </button>
        <button data-page="sales">
          <i data-icon="bag"></i>
          Заказы
        </button>
        <button data-page="music">
          <i data-icon="music"></i>
          Музыка
        </button>
      </nav>
    </div>
    <div id="snack" role="status" hidden></div>
    <script nonce="__NONCE__">
      "use strict";
      const $ = (id) => document.getElementById(id),
        all = (sel) => Array.from(document.querySelectorAll(sel));
      const tg = window.Telegram?.WebApp,
        demo = __DEMO__,
        audio = $("audio");
      const icons = {
        brand: '<path d="M5 19V6a2 2 0 0 1 2-2h5a6 6 0 1 1 0 12H9m1-5 2-2 1.5 1.5L20 4" stroke-width="2.7"/>',
        chat: '<path d="M21 11.5a8.9 8.9 0 0 1-9 8.5 10 10 0 0 1-4-.8L3 21l1.4-4.8A8.3 8.3 0 0 1 3 11.5C3 6.8 7 3 12 3s9 3.8 9 8.5Z"/><path d="M8 10h8m-8 4h5"/>',
        box: '<path d="m12 2 9 5v10l-9 5-9-5V7l9-5ZM3 7l9 5 9-5m-9 5v10M7.5 4.5l9 5"/>',
        bag: '<rect x="4" y="7" width="16" height="14" rx="3"/><path d="M9 10V6a3 3 0 0 1 6 0v4M8 15h8"/>',
        music:
          '<path d="M9 17V6l11-3v12M9 10l11-3"/><ellipse cx="6" cy="18" rx="3" ry="2.6"/><ellipse cx="17" cy="16" rx="3" ry="2.6"/>',
        moon: '<path d="M20.6 14.2A9 9 0 0 1 9.8 3.4a9 9 0 1 0 10.8 10.8Z"/>',
        sun: '<circle cx="12" cy="12" r="4.4"/><path d="M12 1.8v2m0 16.4v2M1.8 12h2m16.4 0h2M4.8 4.8l1.5 1.5m11.4 11.4 1.5 1.5M4.8 19.2l1.5-1.5M17.7 6.3l1.5-1.5"/>',
        sound: '<path d="M3 9h4l5-4v14l-5-4H3zM16 8a6 6 0 0 1 0 8M19 5a10 10 0 0 1 0 14"/>',
        mute: '<path d="M3 9h4l5-4v14l-5-4H3zM16 10l5 5m0-5-5 5"/>',
        quiet: '<path d="M4 9h4l5-4v14l-5-4H4zM17 10q2 2 0 4"/>',
        refresh: '<path d="M20 10a8 8 0 1 0-1.3 7M20 4v6h-6"/>',
        send: '<path d="M12 20V4m-7 7 7-7 7 7" stroke-width="2.25"/>',
        back: '<path d="m15 5-7 7 7 7"/>',
        bin: '<path d="M4 6h16M9 6V3h6v3m-9 0 1 14h10l1-14m-8 4v6m4-6v6"/>',
        ai: '<path d="m10 3 2 6 6 2-6 2-2 7-2-7-6-2 6-2zM19 2v5m-2.5-2.5h5M19 16v5m-2.5-2.5h5"/>',
        plus: '<path d="M12 4v16M4 12h16"/>',
        search: '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5"/>',
        shuffle:
          '<path d="M3 6h2c6 0 8 12 14 12h2m-3-3 3 3-3 3M3 18h2c2 0 3.5-1.5 5-3.5M14 9c2-2 3-3 5-3h2m-3-3 3 3-3 3"/>',
        prev: '<path fill="currentColor" d="M19 5v14L9 12zM5 5h1v14H5z"/>',
        next: '<path fill="currentColor" d="M5 5v14l10-7zM18 5h1v14h-1z"/>',
        play: '<path d="M6 4a1 1 0 0 1 1.5-.85L21 11.2a1 1 0 0 1 0 1.6L7.5 20.85A1 1 0 0 1 6 20Z" fill="currentColor" stroke="none"/>',
        pause: '<path d="M6 4h4v16H6zM14 4h4v16h-4z" fill="currentColor"/>',
        repeat: '<path d="m16 2 3 3-3 3M5 14v-4a5 5 0 0 1 5-5h9M8 22l-3-3 3-3m11-6v4a5 5 0 0 1-5 5H5"/>',
        grip: '<path d="M5 8h14M5 12h14M5 16h14"/>',
      };
      const icon = (name) =>
        `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${icons[name]}</svg>`;
      all("[data-icon]").forEach((i) => (i.innerHTML = icon(i.dataset.icon)));
      const escapeText = (x) =>
        String(x ?? "").replace(
          /[&<>"']/g,
          (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
        );
      const h = escapeText,
        blank = (name, title, line = "") =>
          `<div class="blank"><i>${icon(name)}</i><b>${h(title)}</b>${h(line)}</div>`;
      const money = (n) => Number(n).toLocaleString("ru-RU") + " ₽";
      const clock = (n) =>
        n ? new Date(n * 1000).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" }) : "";
      const date = (n) =>
        n ? new Date(n * 1000).toLocaleDateString("ru-RU", { day: "numeric", month: "short" }) : "";
      const when = (n) =>
        new Date(n * 1000).toDateString() === new Date().toDateString() ? clock(n) : date(n);
      let page = "chats",
        profile = {},
        rev = 0,
        toastTimer,
        sessionOk = false,
        openId = null,
        chatList = [],
        nextChats = null,
        onlyNew = false,
        beeps = false,
        ctx;
      let lots = [],
        nextItems = null,
        selected = new Set(),
        boost = new Set(),
        configured = false,
        orders = [],
        nextOrders = null,
        finished = false,
        convo = [];
      let queue = [],
        current = null,
        randomize = false,
        repeat = 0,
        trail = [],
        remaining = [],
        drag = null,
        linkPending = "",
        audioStarted = false;
      function toast(text) {
        $("snack").textContent = text;
        $("snack").hidden = false;
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => ($("snack").hidden = true), 3500);
      }
      const report = (err) => toast(err.message || "Не удалось выполнить действие.");
      async function api(endpoint, data) {
        const opts = { credentials: "same-origin", cache: "no-store", headers: { "X-Panel": "1" } };
        if (data !== undefined) {
          opts.method = "POST";
          if (data instanceof FormData) {
            opts.body = data;
          } else {
            opts.headers["Content-Type"] = "application/json";
            opts.body = JSON.stringify(data);
          }
        }
        let response;
        try {
          response = await fetch("/api/" + endpoint, opts);
        } catch {
          throw Error("Нет связи с сервером. Повторите попытку.");
        }
        const result = await response.json().catch(() => ({ error: "Сервер не вернул данные." }));
        if (!response.ok || result.error) {
          if (response.status === 401 && sessionOk) {
            sessionOk = false;
            audio.pause();
            $("main").hidden = $("dock").hidden = true;
            $("login").hidden = false;
            $("authError").hidden = false;
            $("authError").textContent = result.error;
          }
          throw Error(result.error || "Ошибка сервера.");
        }
        return result;
      }
      async function busy(el, work) {
        if (el.disabled) return;
        el.disabled = true;
        try {
          await work();
        } catch (err) {
          report(err);
        } finally {
          el.disabled = false;
        }
      }
      function theme(t) {
        document.documentElement.dataset.theme = t;
        $("theme").innerHTML = icon(t === "light" ? "moon" : "sun");
        if (tg?.isVersionAtLeast?.("6.9")) {
          try {
            tg.setHeaderColor(t === "light" ? "#eef3fb" : "#0a101d");
            tg.setBackgroundColor(t === "light" ? "#eef3fb" : "#0a101d");
          } catch {}
        }
      }
      let storedTheme;
      try {
        storedTheme = localStorage.getItem("pm.theme");
      } catch {}
      theme(storedTheme || tg?.colorScheme || "dark");
      $("theme").onclick = () => {
        let t = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
        theme(t);
        try {
          localStorage.setItem("pm.theme", t);
        } catch {}
      };
      if (demo)
        $("authNote").textContent =
          "Локальная демонстрация на вымышленных данных. Обе кнопки открывают панель без авторизации.";
      tg?.ready();
      tg?.expand();
      async function refreshProfile() {
        profile = await api("profile");
        const s = profile.state,
          ok = s.profile && (s.ws || s.sync);
        $("account").textContent = profile.name;
        $("state").innerHTML =
          '<span class="point"></span>' +
          (demo ? "Демо" : s.ws ? "Онлайн" : s.sync ? "Сверка" : s.profile ? "Запуск" : "Нет связи");
        $("state").classList.toggle("good", ok || demo);
        $("connError").textContent =
          s.error || (!demo && !s.telegram ? "Telegram ещё не подтвердил вебхук." : "");
        $("connError").hidden = !$("connError").textContent;
        $("aiHint").textContent = profile.ai
          ? "В OpenAI отправляется только этот диалог. Не вводите пароли и ключи."
          : demo
            ? "В демонстрации внешний ИИ отключён."
            : "Для ответов задайте OPENAI_API_KEY в Render.";
      }
      async function login() {
        $("authError").hidden = true;
        $("vk").disabled = $("google").disabled = true;
        try {
          await api("session", { init: tg?.initData || "" });
          await refreshProfile();
          rev = profile.rev;
          sessionOk = true;
          $("login").hidden = true;
          $("main").hidden = $("dock").hidden = false;
          const id = new URL(location.href).searchParams.get("chat");
          if (profile.state.profile) {
            await loadChats().catch(report);
            if (id) await openChat(id).catch(report);
          } else drawChats();
          loadQueue().catch(report);
          watch();
        } catch (e) {
          $("authError").textContent = e.message;
          $("authError").hidden = false;
        } finally {
          $("vk").disabled = $("google").disabled = false;
        }
      }
      $("vk").onclick = $("google").onclick = login;
      async function refresh() {
        if (page === "chats") {
          await loadChats();
          if (openId) await openChat(openId, true);
        }
        if (page === "goods") await loadItems();
        if (page === "sales") await loadOrders();
        if (page === "music") await loadQueue();
      }
      function selectPage(id) {
        page = id;
        all(".page").forEach((x) => (x.hidden = x.id !== page));
        all("[data-page]").forEach((x) => {
          x.classList.toggle("active", x.dataset.page === page);
          x.setAttribute("aria-current", x.dataset.page === page ? "page" : "false");
        });
        $("main").classList.toggle("reading", page === "chats" && !!openId);
        mini();
        $("main").scrollTo(0, 0);
        refresh().catch(report);
      }
      all("[data-page]").forEach((b) => (b.onclick = () => selectPage(b.dataset.page)));
      all("[data-refresh]").forEach(
        (b) =>
          (b.onclick = () =>
            busy(b, async () => {
              await refreshProfile();
              await refresh();
            })),
      );
      async function watch() {
        while (sessionOk) {
          try {
            const e = await api("changes?after=" + rev);
            if (!sessionOk) return;
            const changed = e.rev !== rev;
            rev = e.rev;
            const was = profile.state.profile;
            await refreshProfile();
            if (!profile.state.profile) continue;
            if (!was) {
              await refresh();
              const id = new URL(location.href).searchParams.get("chat");
              if (id && page === "chats") await openChat(id);
              continue;
            }
            if (!changed) continue;
            const incoming = e.events.filter((x) => x.kind === "message");
            if (incoming.length) {
              beep();
              if (page !== "chats") toast("Новое сообщение покупателя");
            }
            if (e.events.some((x) => ["message", "sent", "chat", "connected", "deal"].includes(x.kind))) {
              await loadChats(
                false,
                incoming.map((x) => x.chat),
              );
              if (openId && page === "chats" && e.events.some((x) => x.chat === openId))
                await openChat(openId, true);
            }
            if (page === "sales" && e.events.some((x) => x.kind === "deal")) await loadOrders();
          } catch {
            if (sessionOk) await new Promise((r) => setTimeout(r, 4000));
          }
        }
      }
      function beep() {
        if (!beeps || !ctx) return;
        const node = ctx.createOscillator(),
          gain = ctx.createGain(),
          t = ctx.currentTime;
        node.frequency.value = 720;
        gain.gain.setValueAtTime(0.045, t);
        gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.19);
        node.connect(gain).connect(ctx.destination);
        node.start();
        node.stop(t + 0.2);
      }
      $("sound").innerHTML = icon("mute");
      $("sound").onclick = async () => {
        try {
          ctx ??= new (window.AudioContext || window.webkitAudioContext)();
          await ctx.resume();
          beeps = !beeps;
          $("sound").innerHTML = icon(beeps ? "sound" : "mute");
          $("sound").classList.toggle("active", beeps);
          beep();
          toast(beeps ? "Звук включён" : "Звук выключен");
        } catch {
          toast("WebView не разрешает звук.");
        }
      };
      // Переписки.
      const avatar = (name) =>
        `<span class="avatar" style="--h:${[198, 244, 166, 318, 26, 222][(name.codePointAt(0) || 0) % 6]}">${h(name.slice(0, 1).toUpperCase())}</span>`;
      const cursor = (r, c) => (c ? r + (r.includes("?") ? "&" : "?") + "after=" + encodeURIComponent(c) : r);
      const merge = (first, second) =>
        Array.from(new Map([...first, ...second].map((x) => [x.id, x])).values());
      async function loadChats(more = false, flash = "") {
        const data = await api(cursor("chats", more ? nextChats : null));
        chatList = merge(more ? chatList : [], data.items);
        nextChats = data.after;
        drawChats(flash);
      }
      function drawChats(flash = "") {
        let query = $("search").value.toLowerCase().trim(),
          filtered = chatList.filter(
            (c) => (!onlyNew || c.unread > 0) && (c.name + " " + c.text).toLowerCase().includes(query),
          );
        const n = chatList.reduce((acc, c) => acc + c.unread, 0);
        $("chatCount").textContent = n ? "Непрочитанных сообщений · " + n : "Нет непрочитанных сообщений";
        $("badge").textContent = n > 99 ? "99+" : n;
        $("badge").hidden = !n;
        $("people").innerHTML =
          filtered
            .map(
              (
                c,
              ) => `<button class="person ${openId === c.id ? "selected" : ""} ${flash.includes(c.id) ? "flash" : ""}" data-chat="${h(c.id)}">${avatar(c.name)}
  <span class="flex"><span class="row between"><b class="cut">${h(c.name)}</b><time>${when(c.at)}</time></span>
  <span class="row between"><span class="cut preview">${h(c.text)}</span>${c.unread ? '<span class="counter">' + Number(c.unread) + "</span>" : ""}</span></span></button>`,
            )
            .join("") ||
          blank(
            "chat",
            profile.state?.profile ? "Нет подходящих чатов" : "Чаты недоступны",
            profile.state?.error || "",
          );
        $("moreChats").hidden = !nextChats;
        all("[data-chat]").forEach((b) => (b.onclick = () => openChat(b.dataset.chat).catch(report)));
      }
      $("moreChats").onclick = () => busy($("moreChats"), () => loadChats(true));
      $("search").oninput = () => drawChats();
      function filterChats(v) {
        onlyNew = v;
        $("all").classList.toggle("active", !v);
        $("unread").classList.toggle("active", v);
        drawChats();
      }
      $("all").onclick = () => filterChats(false);
      $("unread").onclick = () => filterChats(true);
      let chatSerial = 0;
      async function openChat(id, live = false) {
        const serial = ++chatSerial;
        const result = await api("chats/" + encodeURIComponent(id));
        if (serial !== chatSerial || page !== "chats") return;
        if (id !== openId) $("reply").value = "";
        openId = id;
        $("choose").hidden = true;
        $("threadTitle").hidden = $("sendForm").hidden = $("messages").hidden = false;
        $("messageLayout").classList.add("in-chat");
        $("main").classList.add("reading");
        $("who").innerHTML = avatar(result.chat.name) + '<b class="cut">' + h(result.chat.name) + "</b>";
        $("messages").innerHTML =
          result.messages
            .map(
              (x) =>
                `<div class="bubble ${x.mine ? "mine" : ""}">${h(x.text)}<time>${clock(x.at)}</time></div>`,
            )
            .join("") || blank("chat", "Сообщений пока нет");
        $("messages").scrollTop = $("messages").scrollHeight;
        if (!live && matchMedia("(max-width:760px)").matches) $("main").scrollTo(0, 0);
        if (result.chat.unread) {
          try {
            await api("chats/" + encodeURIComponent(id) + "/read", {});
            const chat = chatList.find((c) => c.id === id);
            if (chat) chat.unread = 0;
          } catch {
            toast("Не удалось отметить прочитанным.");
          }
        }
        drawChats();
      }
      $("back").onclick = () => {
        chatSerial++;
        openId = null;
        $("main").classList.remove("reading");
        $("messageLayout").classList.remove("in-chat");
        $("choose").hidden = false;
        $("threadTitle").hidden = $("sendForm").hidden = $("messages").hidden = true;
        drawChats();
      };
      $("sendForm").onsubmit = (e) => {
        e.preventDefault();
        const id = openId,
          text = $("reply").value.trim();
        if (!text || !id) return;
        busy(e.currentTarget.querySelector("button"), async () => {
          await api("chats/" + encodeURIComponent(id) + "/send", { text });
          if (openId === id) {
            if ($("reply").value.trim() === text) $("reply").value = "";
            await openChat(id, true);
          }
          await loadChats();
        });
      };
      // Товары, помощники и история продаж.
      function toggleSet(set, id, on) {
        if (on) set.add(id);
        else set.delete(id);
      }
      function updateSelection() {
        $("selection").textContent = "Выбрано · " + selected.size;
        $("publish").disabled = selected.size === 0 || selected.size > 20;
        $("boostCount").textContent = "Автоподнятие · " + boost.size;
      }
      async function loadItems(more = false) {
        const status = $("itemStatus").value;
        const data = await api(cursor("items?status=" + status, more ? nextItems : null));
        if ($("itemStatus").value !== status) return;
        lots = merge(more ? lots : [], data.items);
        nextItems = data.after;
        $("moreItems").hidden = !nextItems;
        if (!configured) {
          configured = true;
          $("autoReply").checked = !!data.helpers.reply;
          $("deliver").checked = !!data.helpers.deliver;
          $("answer").value = data.helpers.answer ?? "Здравствуйте! Чем могу помочь?";
          boost = new Set(data.helpers.boost || []);
        }
        $("items").innerHTML =
          lots
            .map((t) => {
              const can = ["DRAFT", "EXPIRED", "DISCONTINUED"].includes(t.status);
              return `<label class="row line"><input type="checkbox" data-lot="${h(t.id)}" ${can ? "" : "disabled"} ${selected.has(t.id) ? "checked" : ""}>
   <span class="flex"><b>${h(t.title)}</b><small>${h(t.label)} · запас ${Number(t.count)}</small></span><span class="price">${money(t.price)}</span></label>`;
            })
            .join("") || blank("box", "Нет лотов");
        $("stockItem").innerHTML = lots
          .map((t) => `<option value="${h(t.id)}">${h(t.title)}</option>`)
          .join("");
        $("boost").innerHTML =
          lots
            .filter((t) => t.status === "APPROVED")
            .map(
              (t) =>
                `<label class="row line"><input type="checkbox" data-boost="${h(t.id)}" ${boost.has(t.id) ? "checked" : ""}>${h(t.title)}</label>`,
            )
            .join("") || "<small>Выберите фильтр «В продаже».</small>";
        $("ledger").innerHTML =
          data.log.map((x) => `<div class="line">${when(x.at)} · ${h(x.note)}</div>`).join("") ||
          "Действий пока нет";
        all("[data-lot]").forEach(
          (x) =>
            (x.onchange = () => {
              toggleSet(selected, x.dataset.lot, x.checked);
              updateSelection();
            }),
        );
        all("[data-boost]").forEach(
          (x) =>
            (x.onchange = () => {
              toggleSet(boost, x.dataset.boost, x.checked);
              updateSelection();
            }),
        );
        updateSelection();
      }
      $("itemStatus").onchange = () => {
        selected.clear();
        loadItems().catch(report);
      };
      $("moreItems").onclick = () => busy($("moreItems"), () => loadItems(true));
      $("resetBoost").onclick = () => {
        boost.clear();
        all("[data-boost]").forEach((x) => (x.checked = false));
        updateSelection();
      };
      $("publish").onclick = async () => {
        if (!confirm("Отправить на публикацию выбранные лоты (" + selected.size + ")?")) return;
        await busy($("publish"), async () => {
          const r = await api("items/publish", { ids: [...selected] });
          selected.clear();
          await loadItems();
          toast(
            r.results.length === 1
              ? r.results[0].result
              : "Проверено лотов · " + r.results.length + ". Подробности в журнале.",
          );
        });
        updateSelection();
      };
      $("save").onclick = () =>
        busy($("save"), async () => {
          await api("helpers", {
            ids: [...boost],
            reply: $("autoReply").checked,
            answer: $("answer").value,
            deliver: $("deliver").checked,
          });
          toast(demo ? "Сохранено в демонстрации" : "Помощники настроены");
          await loadItems();
        });
      $("stockForm").onsubmit = (e) => {
        e.preventDefault();
        busy(e.currentTarget.querySelector("button"), async () => {
          const data = await api("stock", { item: $("stockItem").value, lines: $("lines").value });
          $("lines").value = "";
          toast("Добавлено строк · " + data.count);
          await loadItems();
        });
      };
      async function loadOrders(more = false) {
        const d = await api(cursor("orders", more ? nextOrders : null));
        orders = merge(more ? orders : [], d.items);
        nextOrders = d.after;
        drawOrders();
      }
      function drawOrders() {
        $("history").classList.toggle("active", !finished);
        $("completed").classList.toggle("active", finished);
        $("moreOrders").hidden = !nextOrders;
        $("orders").innerHTML =
          orders
            .filter((x) => !finished || x.status === "CONFIRMED")
            .map(
              (x) =>
                `<div class="row line"><span class="tile">${icon("bag")}</span><div class="flex"><b>${h(x.name)}</b><small>${h(x.buyer)} · ${date(x.at)}</small></div><div class="right"><b class="price">${money(x.price)}</b><small>${h(x.label)}</small></div></div>`,
            )
            .join("") || blank("bag", "Заказов пока нет");
      }
      $("history").onclick = () => {
        finished = false;
        drawOrders();
      };
      $("completed").onclick = () => {
        finished = true;
        drawOrders();
      };
      $("moreOrders").onclick = () => busy($("moreOrders"), () => loadOrders(true));
      function drawAi() {
        $("assistantLog").innerHTML =
          convo
            .map(
              (item) => `<div class="bubble ${item.role === "user" ? "mine" : ""}">${h(item.content)}</div>`,
            )
            .join("") ||
          blank("ai", "Чем помочь?", "Могу составить описание лота или подготовить ответ покупателю.");
        $("assistantLog").scrollTop = $("assistantLog").scrollHeight;
      }
      drawAi();
      $("clearAi").onclick = () => {
        convo = [];
        drawAi();
      };
      $("askForm").onsubmit = (e) => {
        e.preventDefault();
        const text = $("question").value.trim();
        if (!text) return;
        busy(e.currentTarget.querySelector("button"), async () => {
          const history = convo.slice(-10);
          convo.push({ role: "user", content: text });
          $("question").value = "";
          drawAi();
          $("clearAi").disabled = true;
          $("assistantLog").insertAdjacentHTML("beforeend", "<small>Подбираю ответ…</small>");
          try {
            const d = await api("assistant", { text, history });
            convo.push({ role: "assistant", content: d.text });
          } catch (err) {
            convo.pop();
            if (!$("question").value) $("question").value = text;
            throw err;
          } finally {
            $("clearAi").disabled = false;
            drawAi();
          }
        });
      };

      // Один audio остаётся в DOM, пока меняются вкладки и вид очереди.
      const fmt = (value) => {
        const n = Math.floor(Number(value) || 0);
        return Math.floor(n / 60) + ":" + String(n % 60).padStart(2, "0");
      };
      const track = () => queue.find((t) => t.id === current);
      const artwork = (t) =>
        '<div class="disc"></div>' +
        (t?.cover
          ? `<img src="${h(t.cover)}" alt="" draggable="false" loading="lazy" referrerpolicy="no-referrer">`
          : "");
      const subtitle = (t) => t?.artist || "Личная медиатека";
      document.addEventListener(
        "error",
        (event) => {
          if (event.target instanceof HTMLImageElement) event.target.remove();
        },
        true,
      );
      function range(el) {
        el.style.setProperty("--pct", (100 * el.value) / (el.max || 1) + "%");
      }
      function mini() {
        const t = track(),
          show = !!t && audioStarted && page !== "music";
        $("mini").hidden = !show;
        $("main").classList.toggle("playing", show);
        if (show)
          $("miniOpen").innerHTML =
            `<span class="artwork">${artwork(t)}</span><span class="flex cut">${h(t.title)}<small class="cut">${h(subtitle(t))}</small></span>`;
      }
      function playingState() {
        const paused = audio.paused;
        $("play").innerHTML = $("miniPlay").innerHTML = icon(paused ? "play" : "pause");
        $("play").setAttribute("aria-label", paused ? "Воспроизвести" : "Пауза");
        $("player").classList.toggle("running", !paused);
        if (!paused) {
          audioStarted = true;
          $("playerError").hidden = true;
        }
        mini();
        if ("mediaSession" in navigator) navigator.mediaSession.playbackState = paused ? "paused" : "playing";
      }
      function controls() {
        const t = track();
        $("art").innerHTML = artwork(t);
        $("haze").style.backgroundImage = t?.cover ? 'url("' + t.cover.replace(/["\\\r\n]/g, "") + '")' : "";
        $("trackTitle").textContent = t?.title || "Добавьте трек";
        $("artist").textContent = t ? subtitle(t) : "MP3, M4A, FLAC, OGG или WAV";
        for (const b of ["prev", "next", "shuffle", "repeat"]) $(b).disabled = !t;
        if ("mediaSession" in navigator && window.MediaMetadata) {
          try {
            navigator.mediaSession.metadata = t
              ? new MediaMetadata({
                  title: t.title,
                  artist: subtitle(t),
                  artwork: t.cover ? [{ src: t.cover }] : [],
                })
              : null;
          } catch {}
        }
        position();
        playingState();
      }
      function position() {
        const duration = Number.isFinite(audio.duration) ? audio.duration : track()?.seconds || 0;
        $("current").textContent = fmt(audio.currentTime);
        $("total").textContent = fmt(duration);
        $("position").max = duration || 1;
        $("position").value = audio.currentTime || 0;
        $("position").disabled = !duration || !audio.getAttribute("src");
        range($("position"));
      }
      function drawQueue() {
        $("queueCount").textContent = queue.length;
        $("dragHint").hidden = queue.length < 2;
        $("queue").innerHTML =
          queue
            .map(
              (t) => `<div class="row track ${t.id === current ? "current" : ""}" data-id="${h(t.id)}">
 <button class="icon bare handle" aria-label="Переместить, стрелки вверх и вниз">${icon("grip")}</button>
 <button class="bare flex choose"><span class="artwork">${artwork(t)}</span><span class="flex cut">${h(t.title)}<small class="cut">${h(subtitle(t))}</small></span></button>
 <span class="num">${fmt(t.seconds)}</span><button class="icon bare remove" aria-label="Удалить трек">${icon("bin")}</button></div>`,
            )
            .join("") || blank("music", "Здесь будет ваша музыка", "Нажмите «Файл», чтобы загрузить запись.");
        $("match").innerHTML = queue
          .map((t) => `<option value="${h(t.id)}">${h(subtitle(t))} — ${h(t.title)}</option>`)
          .join("");
        if (current) $("match").value = current;
        $("match").hidden = $("bind").hidden = !queue.length;
        all(".track").forEach((row) => {
          const id = row.dataset.id;
          row.querySelector(".choose").onclick = () => (current === id ? toggle() : choose(id));
          row.querySelector(".remove").onclick = () => deleteTrack(id).catch(report);
          const grip = row.querySelector(".handle");
          grip.onpointerdown = (e) => {
            if (e.button !== 0 || drag) return;
            e.preventDefault();
            grip.setPointerCapture(e.pointerId);
            drag = { row, id };
            row.classList.add("drag");
          };
          grip.onpointermove = (e) => {
            if (!drag || drag.row !== row) return;
            const near = document.elementFromPoint(e.clientX, e.clientY)?.closest(".track");
            if (near && near !== row) {
              const rect = near.getBoundingClientRect();
              if (e.clientY < rect.top + rect.height / 2) near.before(row);
              else near.after(row);
              if (!grip.hasPointerCapture(e.pointerId)) grip.setPointerCapture(e.pointerId);
            }
            if (e.clientY > $("main").getBoundingClientRect().bottom - 28) $("main").scrollBy(0, 10);
            if (e.clientY < 60) $("main").scrollBy(0, -10);
          };
          grip.onpointerup = () => {
            if (!drag) return;
            drag = null;
            saveOrder().catch(report);
          };
          grip.onpointercancel = () => {
            drag = null;
            drawQueue();
          };
          grip.onkeydown = (e) => {
            if (!["ArrowUp", "ArrowDown"].includes(e.key)) return;
            e.preventDefault();
            if (e.key === "ArrowUp") row.previousElementSibling?.before(row);
            else row.nextElementSibling?.after(row);
            saveOrder()
              .then(() =>
                all(".track")
                  .find((r) => r.dataset.id === id)
                  ?.querySelector(".handle")
                  .focus(),
              )
              .catch(report);
          };
        });
      }
      async function saveOrder() {
        const order = all(".track").map((r) => r.dataset.id);
        try {
          await api("music/order", { ids: order });
          queue = order.map((id) => queue.find((t) => t.id === id));
          remaining = [];
        } catch (err) {
          await loadQueue();
          throw err;
        } finally {
          drawQueue();
        }
      }
      async function loadQueue() {
        const d = await api("music");
        queue = d.tracks;
        if (!track()) {
          current = queue[0]?.id || null;
          audio.pause();
          audio.removeAttribute("src");
          audio.load();
          audioStarted = false;
          trail = [];
          remaining = [];
        }
        if (!drag) drawQueue();
        controls();
      }
      async function deleteTrack(id) {
        if (!confirm("Удалить трек и его аудиофайл из медиатеки?")) return;
        const i = queue.findIndex((t) => t.id === id),
          resume = current === id && !audio.paused;
        await api("music/remove", { id });
        remaining = remaining.filter((x) => x !== id);
        trail = trail.filter((x) => x !== id);
        await loadQueue();
        if (resume && queue.length) choose(queue[i % queue.length].id);
      }
      function failed(text) {
        $("playerError").hidden = false;
        $("playerError").querySelector("p").textContent = text;
      }
      async function choose(id, remember = true) {
        if (!id) {
          $("file").click();
          return;
        }
        if (!queue.some((t) => t.id === id)) return;
        if (remember && current && current !== id) trail.push(current);
        if (trail.length > 100) trail.shift();
        current = id;
        $("playerError").hidden = true;
        const source = "/api/music/stream?id=" + encodeURIComponent(id);
        if (audio.getAttribute("src") !== source) {
          audio.src = source;
          audio.load();
        } else if (audio.ended) audio.currentTime = 0;
        controls();
        drawQueue();
        try {
          await audio.play();
        } catch (e) {
          if (e.name !== "AbortError" && id === current)
            failed(
              e.name === "NotAllowedError"
                ? "Для запуска звука нажмите «Воспроизвести»."
                : "Не удалось запустить трек. Проверьте соединение.",
            );
        }
      }
      function toggle() {
        if (audio.paused) choose(current, false);
        else audio.pause();
      }
      function fillRandom() {
        remaining = queue.map((t) => t.id).filter((x) => x !== current);
        for (let i = remaining.length - 1; i > 0; i--) {
          let j = Math.floor(Math.random() * (i + 1));
          [remaining[i], remaining[j]] = [remaining[j], remaining[i]];
        }
      }
      function move(direction, auto = false) {
        if (!queue.length) return;
        if (auto && repeat === 2) {
          audio.currentTime = 0;
          choose(current, false);
          return;
        }
        if (direction < 0 && audio.currentTime > 3) {
          audio.currentTime = 0;
          return;
        }
        if (randomize && direction < 0 && trail.length) {
          choose(trail.pop(), false);
          return;
        }
        if (randomize && direction > 0) {
          if (!remaining.length) {
            if (auto && repeat === 0) return;
            fillRandom();
          }
          choose(remaining.pop() || current);
          return;
        }
        let index = queue.findIndex((t) => t.id === current) + direction;
        if (auto && index >= queue.length && repeat === 0) return;
        choose(queue[(index + queue.length) % queue.length].id);
      }
      $("play").onclick = $("miniPlay").onclick = toggle;
      $("miniOpen").onclick = () => selectPage("music");
      $("next").onclick = $("miniNext").onclick = () => move(1);
      $("prev").onclick = () => move(-1);
      $("retryPlay").onclick = () => {
        audio.load();
        choose(current, false);
      };
      $("shuffle").onclick = () => {
        randomize = !randomize;
        trail = [];
        fillRandom();
        $("shuffle").classList.toggle("on", randomize);
        $("shuffle").setAttribute("aria-pressed", String(randomize));
        toast(randomize ? "Случайный порядок" : "По порядку");
      };
      $("repeat").onclick = () => {
        repeat = (repeat + 1) % 3;
        $("repeat").classList.toggle("on", repeat > 0);
        $("repeat").innerHTML = repeat === 2 ? "<b>1</b>" : icon("repeat");
        toast(["Повтор выключен", "Повтор очереди", "Повтор трека"][repeat]);
      };
      $("position").oninput = (e) => {
        audio.currentTime = Number(e.target.value);
        position();
      };
      $("volume").oninput = (e) => {
        try {
          audio.volume = Number(e.target.value);
        } catch {}
        range(e.target);
      };
      range($("volume"));
      controls();
      drawQueue();
      audio.onplay = audio.onpause = playingState;
      audio.ontimeupdate = audio.onloadedmetadata = audio.ondurationchange = position;
      audio.onended = () => move(1, true);
      audio.onerror = () => {
        if (audio.getAttribute("src")) failed("Аудио недоступно. Проверьте файл или откройте панель заново.");
      };
      if ("mediaSession" in navigator) {
        const actions = {
          play: () => choose(current, false),
          pause: () => audio.pause(),
          nexttrack: () => move(1),
          previoustrack: () => move(-1),
          seekto: (e) => {
            if (Number.isFinite(e.seekTime)) audio.currentTime = e.seekTime;
          },
        };
        for (const [key, fn] of Object.entries(actions))
          try {
            navigator.mediaSession.setActionHandler(key, fn);
          } catch {}
      }
      $("uploadButton").onkeydown = (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          $("file").click();
        }
      };
      $("file").onchange = async (e) => {
        const files = Array.from(e.target.files);
        e.target.value = "";
        if (!files.length) return;
        $("transfer").hidden = false;
        $("file").disabled = true;
        let first = null;
        try {
          for (const [index, file] of files.entries()) {
            if (file.size > 50 * 1024 * 1024) throw Error("Файл должен быть не больше 50 МБ.");
            $("transfer").textContent = "Загрузка и обработка · " + (index + 1) + " из " + files.length;
            const fd = new FormData();
            fd.append("file", file);
            const r = await api("music/upload", fd);
            first ??= r.id;
          }
        } catch (err) {
          report(err);
        } finally {
          $("transfer").hidden = true;
          $("file").disabled = false;
          try {
            await loadQueue();
            if (randomize) fillRandom();
            if (first && linkPending) {
              $("match").value = first;
              toast("Файл добавлен. Подтвердите привязку.");
            } else if (first) choose(first);
          } catch (err) {
            report(err);
          }
        }
      };
      $("link").oninput = () => {
        linkPending = "";
        $("feedback").hidden = true;
      };
      async function resolveLink(bind = false, retry = false) {
        const url = $("link").value.trim();
        if (!url || (bind && linkPending !== url)) return;
        const button = $("resolveForm").querySelector("button");
        if (button.disabled) return;
        button.disabled = $("bind").disabled = $("retryLink").disabled = true;
        $("transfer").hidden = false;
        $("transfer").textContent = "Ищу совпадение в медиатеке…";
        try {
          const d = await api("music/resolve", { url, retry, track: bind ? $("match").value : null });
          if (url !== $("link").value.trim()) return;
          if (d.track) {
            linkPending = "";
            $("link").value = "";
            $("feedback").hidden = true;
            await loadQueue();
            await choose(d.track);
          } else {
            linkPending = url;
            $("feedback").hidden = false;
            $("reason").textContent = [d.meta.artist, d.meta.title, d.issue].filter(Boolean).join(" · ");
          }
        } catch (err) {
          linkPending = "";
          $("feedback").hidden = false;
          $("reason").textContent = err.message;
          $("match").hidden = $("bind").hidden = true;
        } finally {
          $("transfer").hidden = true;
          button.disabled = $("bind").disabled = $("retryLink").disabled = false;
          if (linkPending) {
            $("match").hidden = $("bind").hidden = !queue.length;
          }
        }
      }
      $("resolveForm").onsubmit = (e) => {
        e.preventDefault();
        resolveLink();
      };
      $("bind").onclick = () => resolveLink(true);
      $("retryLink").onclick = () => resolveLink(false, true);
    </script>
  </body>
</html>
"""


@R.get("/")
async def index(request):
    demo = request.app[MON].demo
    nonce = secrets.token_urlsafe(20)
    sdk = "" if demo else '<script src="https://telegram.org/js/telegram-web-app.js?65"></script>'
    html = (
        PANEL.replace("<!--TELEGRAM-->", sdk)
        .replace("__NONCE__", nonce)
        .replace("__DEMO__", json.dumps(demo))
    )
    csp = (
        "default-src 'none'; base-uri 'none'; object-src 'none'; form-action 'none'; "
        "frame-ancestors 'self' https://web.telegram.org https://*.telegram.org; "
        f"script-src 'nonce-{nonce}' https://telegram.org; style-src 'unsafe-inline'; "
        "connect-src 'self'; media-src 'self'; img-src 'self' https://*.scdn.co https://*.mzstatic.com "
        "https://*.ytimg.com https://*.sndcdn.com https://*.dzcdn.net https://*.yandex.net https://*.userapi.com"
    )
    return web.Response(text=html, content_type="text/html", headers={"Content-Security-Policy": csp})


async def lifecycle(app):
    m = app[MON]
    m.http = aiohttp.ClientSession(
        timeout=aiohttp.ClientTimeout(total=10), cookie_jar=aiohttp.DummyCookieJar()
    )
    try:
        if not m.demo:
            if env("OPENAI_API_KEY"):
                m.ai = AsyncOpenAI(api_key=env("OPENAI_API_KEY"), timeout=35, max_retries=1)
            m.task(register(m))
            m.task(connect_player(m))
            if m.owner:
                m.task(notify(m))
        yield
    finally:
        for t in m.tasks:
            t.cancel()
        await asyncio.gather(*m.tasks, return_exceptions=True)
        if m.ai:
            await m.ai.close()
        if m.bot:
            await m.bot.session.close()
        await m.http.close()
        m.store.db.close()


def make_app(demo=False, directory=None):
    app = web.Application(middlewares=[guard], client_max_size=MAX_UPLOAD + 65536)
    app[MON] = Monitor(demo, directory)
    app.add_routes(R)
    app.cleanup_ctx.append(lifecycle)
    return app


if __name__ == "__main__":
    os.umask(0o077)
    logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.WARNING)
    LOG.setLevel(logging.INFO)
    for name in ("PlayerokAPI", "httpx", "aiogram", "aiohttp.server", "openai", "websockets"):
        logging.getLogger(name).setLevel(logging.CRITICAL)
    demo_mode = "--demo" in sys.argv
    try:
        web.run_app(
            make_app(demo_mode),
            host="127.0.0.1" if demo_mode else "0.0.0.0",
            port=int(env("PORT") or 8080),
            access_log=None,
            shutdown_timeout=6,
        )
    except Problem as exc:
        sys.exit(exc.message)
