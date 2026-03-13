# SendGrid Email Service (FastAPI)

A minimal FastAPI service for sending emails using SendGrid.

## 🚀 Features

- Send a single email (plain text or HTML)
- Send an email using SendGrid Dynamic Templates
- Send bulk email to multiple recipients
- Built with FastAPI, Pydantic, and SendGrid Python SDK

## 🧩 Quick Start

### 1) Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 2) Configure environment variables

Copy the example `.env.example` file to `.env` and fill in your SendGrid credentials:

```bash
cp .env.example .env
```

Then edit `.env`:

- `SENDGRID_API_KEY` - your SendGrid API key
- `FROM_EMAIL` - verified sender email address
- `FROM_NAME` - sender display name

### 3) Run the app

```bash
python main.py
```

The API will be available at `http://127.0.0.1:8181` by default.

## 🧪 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/email/send` | Send a single email (plain text or HTML) |
| POST | `/api/email/send-template` | Send an email using a SendGrid Dynamic Template |
| POST | `/api/email/send-bulk` | Send the same email to multiple recipients |

### Example: Send a single email

```bash
curl -X POST http://127.0.0.1:8181/api/email/send \
  -H "Content-Type: application/json" \
  -d '{
    "to": "recipient@example.com",
    "subject": "Hello from SendGrid",
    "body": "<p>This is a test email</p>",
    "is_html": true
  }'
```

## 🧩 Project Structure

- `main.py` — app entrypoint
- `src/` — application modules
  - `email_sender/` — email endpoints, service, schemas
  - `settings.py` — environment config

## 🛠️ Notes

- FastAPI auto-generates API docs at `/docs`.
- Logging is configured in `src/logging_config.py`.

---