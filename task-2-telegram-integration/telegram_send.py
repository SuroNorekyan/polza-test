import argparse
import json
import os
import sys
from pathlib import Path
from typing import Tuple
from urllib import request, error


API_TEMPLATE = "https://api.telegram.org/bot{token}/sendMessage"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Send the contents of a text file to a Telegram chat via bot API."
    )
    parser.add_argument(
        "input_file",
        help="Path to the .txt file whose content should be delivered to Telegram.",
    )
    return parser.parse_args()


def load_env() -> Tuple[str, str]:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    missing = []
    if not token:
        missing.append("TELEGRAM_BOT_TOKEN")
    if not chat_id:
        missing.append("TELEGRAM_CHAT_ID")
    if missing:
        raise RuntimeError(
            f"Missing required environment variable(s): {', '.join(missing)}"
        )
    return token, chat_id


def read_text(file_path: Path) -> str:
    if not file_path.exists():
        raise FileNotFoundError(f"Input file not found: {file_path}")
    if not file_path.is_file():
        raise IsADirectoryError(f"Input path is not a file: {file_path}")

    try:
        content = file_path.read_text(encoding="utf-8").strip("\ufeff")
    except OSError as exc:
        raise OSError(f"Unable to read {file_path}: {exc}") from exc

    if not content.strip():
        raise ValueError(f"Input file {file_path} is empty.")

    return content


def send_to_telegram(token: str, chat_id: str, text: str) -> None:
    payload = json.dumps(
        {
            "chat_id": chat_id,
            "text": text,
            "disable_web_page_preview": True,
        }
    ).encode("utf-8")

    url = API_TEMPLATE.format(token=token)
    req = request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=10) as response:
            response_body = response.read()
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Telegram API responded with HTTP {exc.code}: {detail}")
    except error.URLError as exc:
        raise RuntimeError(f"Failed to reach Telegram API: {exc}") from exc

    try:
        data = json.loads(response_body)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Telegram API returned invalid JSON") from exc

    if not data.get("ok"):
        description = data.get("description", "Unknown error")
        raise RuntimeError(f"Telegram API error: {description}")


def main() -> None:
    args = parse_args()
    file_path = Path(args.input_file)

    try:
        token, chat_id = load_env()
        message_text = read_text(file_path)
        send_to_telegram(token, chat_id, message_text)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print("Message sent successfully.")


if __name__ == "__main__":
    main()
