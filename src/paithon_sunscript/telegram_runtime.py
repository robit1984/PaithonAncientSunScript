"""Zero-dependency Telegram Bot API runtime callable from PaithonAncientSunScript (.pai)."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from .sandbox import SandboxError, run_safe
from .tokens import KEYWORD_REFERENCE


TransportFn = Callable[[str, Dict[str, Any]], Dict[str, Any]]


def load_env_file(env_path: str | Path = ".env") -> None:
    """Load key=value pairs from .env into os.environ (without overwriting existing vars)."""
    path = Path(env_path)
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def get_env_token(var_name: str = "TELEGRAM_BOT_TOKEN") -> str:
    """Read the Telegram bot token from environment (loading .env first if present)."""
    load_env_file()
    token = os.environ.get(var_name, "").strip()
    if not token or token == "your_bot_token_here":
        raise RuntimeError(
            f"Переменная окружения {var_name} не задана. "
            f"Скопируйте .env.example в .env и впишите токен от @BotFather."
        )
    return token


def format_keywords_table() -> str:
    """Format the Sanskrit keyword reference for Telegram messages."""
    lines = ["Словарь PaithonAncientSunScript:", ""]
    for sanskrit, translit, py_equiv, desc in KEYWORD_REFERENCE:
        lines.append(f"• {sanskrit} ({translit}) -> {py_equiv} — {desc}")
    return "\n".join(lines)


def eval_sanskrit_for_bot(code: str) -> str:
    """Execute user Sanskrit code in the sandbox and return a formatted reply."""
    snippet = code.strip()
    if not snippet:
        return (
            "Пришлите код после команды /run.\n"
            "Пример:\n"
            '/run भवतु x = 7; अस्ति x * 6'
        )
    try:
        res = run_safe(snippet)
    except (SyntaxError, SandboxError) as exc:
        return f"Ошибка:\n{exc}"

    out_text = res.stdout.strip() if res.stdout.strip() else "(пустой вывод)"
    return f"Python:\n{res.python_code}\n\nВывод:\n{out_text}"


class SanskritTelegramBot:
    """Minimal Telegram Bot API client & command router designed for .pai scripts."""

    def __init__(
        self,
        token: Optional[str] = None,
        *,
        transport: Optional[TransportFn] = None,
        api_base: str = "https://api.telegram.org",
        poll_timeout: int = 25,
    ) -> None:
        self.token = token if token is not None else os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
        self.api_base = api_base.rstrip("/")
        self.poll_timeout = poll_timeout
        self._transport = transport
        self._commands: Dict[str, Callable[[Dict[str, Any], str], Optional[str]]] = {}
        self._text_handler: Optional[Callable[[Dict[str, Any], str], Optional[str]]] = None
        self._offset: int = 0
        self._running: bool = False

    def api_call(self, method: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        body = payload or {}
        if self._transport is not None:
            return self._transport(method, body)

        if not self.token or self.token == "your_bot_token_here":
            raise RuntimeError(
                "TELEGRAM_BOT_TOKEN не задан. Укажите токен в .env или переменной окружения."
            )

        url = f"{self.api_base}/bot{self.token}/{method}"
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.poll_timeout + 10) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Telegram API HTTP {exc.code}: {detail}") from exc

    def get_me(self) -> Dict[str, Any]:
        return self.api_call("getMe")

    def send_message(self, chat_id: int, text: str) -> Dict[str, Any]:
        return self.api_call("sendMessage", {"chat_id": chat_id, "text": text})

    def on_command(self, name: str, handler: Callable[[Dict[str, Any], str], Optional[str]]) -> None:
        cmd = name.lstrip("/").lower()
        self._commands[cmd] = handler

    def on_text(self, handler: Callable[[Dict[str, Any], str], Optional[str]]) -> None:
        self._text_handler = handler

    def handle_update(self, update: Dict[str, Any]) -> Optional[str]:
        """Process a single Telegram update dict, send reply if handler returns text."""
        msg = update.get("message")
        if not isinstance(msg, dict):
            return None
        text = msg.get("text")
        chat = msg.get("chat") or {}
        chat_id = chat.get("id")
        if not isinstance(text, str) or chat_id is None:
            return None

        reply: Optional[str] = None
        stripped = text.strip()
        if stripped.startswith("/"):
            first, _, rest = stripped.partition(" ")
            # Strip optional @BotUsername suffix in group chats
            cmd_name = first[1:].split("@", 1)[0].lower()
            handler = self._commands.get(cmd_name)
            if handler is not None:
                reply = handler(msg, rest.strip())
            elif self._text_handler is not None:
                reply = self._text_handler(msg, stripped)
        elif self._text_handler is not None:
            reply = self._text_handler(msg, stripped)

        if reply is not None:
            self.send_message(int(chat_id), str(reply))
        return reply

    def poll_once(self) -> List[Optional[str]]:
        """Fetch one batch of updates and process them."""
        resp = self.api_call(
            "getUpdates",
            {"offset": self._offset, "timeout": self.poll_timeout},
        )
        replies: List[Optional[str]] = []
        for upd in resp.get("result", []):
            uid = upd.get("update_id")
            if isinstance(uid, int) and uid >= self._offset:
                self._offset = uid + 1
            replies.append(self.handle_update(upd))
        return replies

    def run_forever(self) -> None:
        """Start long-polling loop until KeyboardInterrupt."""
        me = self.get_me()
        username = (me.get("result") or {}).get("username", "unknown")
        print(f"PaithonAncientSunScript bot @{username} запущен (long polling). Нажмите Ctrl+C для выхода.")
        self._running = True
        try:
            while self._running:
                try:
                    self.poll_once()
                except KeyboardInterrupt:
                    raise
                except Exception as exc:
                    print(f"[warn] ошибка опроса Telegram API: {exc}")
                    time.sleep(3)
        except KeyboardInterrupt:
            print("\nБот остановлен.")
        finally:
            self._running = False


def create_bot(
    token: Optional[str] = None,
    transport: Optional[TransportFn] = None,
) -> SanskritTelegramBot:
    """Factory function convenient to import and call directly from .pai code."""
    if token is None and transport is None:
        token = get_env_token()
    return SanskritTelegramBot(token=token, transport=transport)
