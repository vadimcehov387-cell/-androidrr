import asyncio
import json
import logging
import time
from pathlib import Path

from telethon import TelegramClient, events, functions, errors

BASE = Path(__file__).resolve().parent
CONFIG_PATH = BASE / "config.json"
STATE_PATH = BASE / "seen_posts.json"
SESSION_PATH = BASE / "telegram_user"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("telegram-comment-bot")


def load_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


config = load_json(CONFIG_PATH, {})
api_id = int(config.get("api_id", 0))
api_hash = str(config.get("api_hash", "")).strip()
channels = config.get("authorized_channels", [])
cooldown_seconds = max(60, int(config.get("cooldown_seconds", 120)))
auto_comment = bool(config.get("auto_comment", False))
comment_template = str(config.get(
    "comment_template",
    "Интересная публикация. Какой вывод вы считаете здесь самым важным?"
)).strip()

if not api_id or not api_hash or not channels:
    raise SystemExit(
        "Заполните bot/config.json: api_id, api_hash и authorized_channels."
    )

client = TelegramClient(str(SESSION_PATH), api_id, api_hash)
seen = load_json(STATE_PATH, {})
last_comment_at = 0.0


def save_seen():
    STATE_PATH.write_text(
        json.dumps(seen, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


@client.on(events.NewMessage(chats=channels))
async def on_new_post(event):
    global last_comment_at

    if not event.is_channel:
        return

    channel_id = str(event.chat_id)
    post_id = str(event.id)
    key = f"{channel_id}:{post_id}"

    if key in seen:
        return

    seen[key] = {"status": "detected", "timestamp": int(time.time())}
    save_seen()
    log.info("Обнаружена новая публикация: %s", key)

    if not auto_comment:
        log.info("Тестовый режим: комментарий не отправлен.")
        return

    if not comment_template:
        log.warning("Шаблон комментария пуст; отправка пропущена.")
        return

    pause = cooldown_seconds - (time.time() - last_comment_at)
    if pause > 0:
        await asyncio.sleep(pause)

    try:
        discussion = await client(
            functions.messages.GetDiscussionMessageRequest(
                peer=event.chat,
                msg_id=event.id,
            )
        )

        discussion_peer = None
        discussion_message_id = None
        for message in discussion.messages:
            peer = getattr(message, "peer_id", None)
            if peer is not None and getattr(message, "id", None):
                discussion_peer = peer
                discussion_message_id = message.id
                break

        if discussion_peer is None or discussion_message_id is None:
            seen[key]["status"] = "no_discussion"
            save_seen()
            log.info("Не удалось найти привязанное обсуждение для %s", key)
            return

        await client.send_message(
            discussion_peer,
            comment_template,
            reply_to=discussion_message_id,
        )
        last_comment_at = time.time()
        seen[key]["status"] = "commented"
        save_seen()
        log.info("Ответ отправлен в обсуждение: %s", key)

    except errors.FloodWaitError as exc:
        seen[key]["status"] = "rate_limited"
        save_seen()
        log.warning("Telegram ограничил частоту. Ожидание %s секунд.", exc.seconds)
        await asyncio.sleep(exc.seconds)
    except Exception:
        seen[key]["status"] = "error"
        save_seen()
        log.exception("Ошибка при обработке публикации %s", key)


async def main():
    await client.start()
    me = await client.get_me()
    log.info(
        "Вход выполнен. Аккаунт: %s",
        getattr(me, "username", None) or me.id,
    )
    log.info("Мониторинг запущен. Автокомментарии: %s", auto_comment)
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
