"""End-to-end tests for the Telegram bot written in PaithonAncientSunScript (.pai)."""

from pathlib import Path

from paithon_sunscript.cli import run_file

BOT_PAI = Path(__file__).resolve().parent.parent / "examples" / "telegram_bot.pai"


def _make_update(update_id: int, chat_id: int, text: str, first_name: str = "Николай"):
    return {
        "update_id": update_id,
        "message": {
            "message_id": update_id,
            "chat": {"id": chat_id, "type": "private"},
            "from": {"id": chat_id, "first_name": first_name},
            "text": text,
        },
    }


def test_sanskrit_telegram_bot_end_to_end():
    sent_messages = []

    def mock_transport(method: str, payload: dict):
        if method == "sendMessage":
            sent_messages.append(payload)
            return {"ok": True, "result": {"message_id": len(sent_messages)}}
        if method == "getMe":
            return {"ok": True, "result": {"username": "paithon_sanskrit_test_bot"}}
        if method == "getUpdates":
            return {
                "ok": True,
                "result": [
                    _make_update(1, 1001, "/start"),
                    _make_update(2, 1001, "/keywords"),
                    _make_update(3, 1001, '/run भवतु a = 6; अस्ति a * 7'),
                    _make_update(4, 1001, "/run आनय os"),
                    _make_update(5, 1001, 'अस्ति "прямой санскрит"'),
                    _make_update(6, 1001, "просто текст"),
                ],
            }
        raise AssertionError(f"Unexpected Telegram method: {method}")

    env = run_file(BOT_PAI, extra_globals={"AUTO_START": False})
    build_bot = env["build_bot"]
    bot = build_bot("TEST_TOKEN_DO_NOT_USE", mock_transport)

    replies = bot.poll_once()
    assert len(replies) == 6
    assert len(sent_messages) == 6

    # 1. /start
    assert "नमस्ते, Николай!" in sent_messages[0]["text"]
    assert "/run" in sent_messages[0]["text"]

    # 2. /keywords
    assert "भवतु" in sent_messages[1]["text"]
    assert "कार्यम्" in sent_messages[1]["text"]

    # 3. /run valid Sanskrit code
    assert "42" in sent_messages[2]["text"]
    assert "print((a * 7))" in sent_messages[2]["text"]

    # 4. /run blocked import in sandbox
    assert "запрещён" in sent_messages[3]["text"]

    # 5. direct Sanskrit snippet without /run
    assert "прямой санскрит" in sent_messages[4]["text"]

    # 6. plain text fallback
    assert "/help" in sent_messages[5]["text"]
