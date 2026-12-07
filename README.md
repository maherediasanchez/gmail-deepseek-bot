# Gmail Priority Summarizer & Telegram Bot

An asynchronous Python microservice that monitors a priority Gmail folder via IMAP over SSL/TLS, extracts and cleans MIME email payloads, summarizes actionable information using the DeepSeek LLM API, and delivers structured briefings directly to Telegram. It also supports on-demand text summarization via direct Telegram messages.

## Architecture & Key Features

- Processes texts and emails simultaneously: Runs an async `python-telegram-bot` polling loop on the main thread while executing a background daemon thread for periodic email polling without blocking user interactions.
- Keeps Telegram responsive during API calls: Offloads DeepSeek HTTP requests via `asyncio.to_thread` to keep the Telegram event loop responsive.
- Filters unseen emails and marks them as read: Queries Gmail server-side using `(UNSEEN SINCE "<today>")` flags over port `993` (`IMAP4_SSL`) to minimize bandwidth usage, automatically marking processed messages as `\Seen`.
- Retries failed requests with exponential backoff: Implements exponential backoff retries (`5s`, `15s`, `30s`) to handle HTTP `429` (rate limit) and `503` (service unavailable) responses.
- Protects credentials and restricts access: Isolates all credentials via environment variables (`python-dotenv`), enforces strict Telegram user ID allowlisting (`AUTHORIZED_USER_ID`), and silences verbose HTTP client logs to prevent token leakage.

## Setup & Installation

### 1. Clone the repository
```bash
git clone [https://github.com/maherediasanchez/gmail-deepseek-bot.git](https://github.com/maherediasanchez/gmail-deepseek-bot.git)
cd gmail-deepseek-bot
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment variables
Copy the template file and fill in your credentials:
```bash
cp .env.example .env
```

## Required variables: 
- `TELEGRAM_TOKEN` : Bot API token generated via `@BotFather`.
- `AUTHORIZED_USER_ID` : Numeric Telegram ID allowed to interact with the bot.
- `DEEPSEEK_API_KEY` : API key from DeepSeek Platform.
- `GMAIL_USER` : Gmail address to monitor.
- `GMAIL_APP_PASSWORD` : 16-character Google App Password (requires 2FA enabled).
- `GMAIL_FOLDER` : Target IMAP mailbox (default: `"[Gmail]/Importantes"`).
- `CHECK_INTERVAL_SECONDS` : Seconds between IMAP checks (default: `300`).

### 4. Run the service
```bash
python main.py
```

## Output Schema

Every processed email or direct message is distilled into a consistent 5-point operational summary:
- **Tipo de comunicado:** Category classification (`Burocracia`, `Universidad`, `Alojamiento`, `Transporte`, `Personal`, `Informativo`).
- **Acción requerida:** Concrete action or task expected from the recipient.
- **Fecha límite (Deadline):** Strict due date/time if present.
- **Enlaces y documentación:** Relevant URLs, forms, or referenced attachments.
- **Resumen telegráfico:** Two-line executive summary.
