# Task 2 — Telegram Mini Integration

`telegram_send.py` reads the contents of `message.txt` (or any text file you supply) and sends them to a private Telegram chat using the official Bot API.

## Prerequisites

- Python 3.9+
- Internet connectivity
- A Telegram bot token and target chat ID (configured through environment variables)

## Create a Bot with BotFather

1. Open Telegram and start a conversation with [@BotFather](https://t.me/BotFather).
2. Send `/newbot`, follow the prompts (bot name + username), and copy the HTTP API token BotFather returns — this becomes `TELEGRAM_BOT_TOKEN`.
3. Disable privacy mode so the bot receives group messages: run `/setprivacy` in BotFather, choose your bot, then select **Disable**.

## Obtain the Chat ID

1. Add the bot to the private chat (or group) where you want to deliver messages.
2. Send at least one message in that chat with the bot present.
3. Fetch updates via `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` or use helper bots such as [@userinfobot](https://t.me/userinfobot) to read the `chat.id`. Group IDs are usually negative numbers.

## Configure Environment Variables

Export the required variables before running the script (macOS/Linux example):

```bash
export TELEGRAM_BOT_TOKEN="123456789:example-token"
export TELEGRAM_CHAT_ID="-1001234567890"
```

Use `setx`/`set` on Windows or add the exports to your shell profile if preferred.

## Prepare the Message

Edit `message.txt` with the text you want to send. The file must exist and contain at least one non-empty line.

## Run the Script

Firstly, do

```bash
cd task-2-telegram-integration
```

And from this directory:

```bash
python3 telegram_send.py message.txt
```

On success the script prints `Message sent successfully.` and the Telegram chat receives the file contents. Errors (missing env vars, file issues, or Telegram API failures) are reported via stderr and a non-zero exit code.
