# Menyou Telegram Bot

A Persian-language Telegram bot for managing a cafe menu via the Menyou API.

## Features

- **Menu Browsing** - Browse categories and items with pagination
- **Item Management** - View, edit, delete, and add menu items
- **Double Price Display** - Shows 70/30 and 100% Arabica prices separately
- **Photo Gallery** - Browse local images, select, upload to Menyou, update item
- **Flavor Pricing Sync** - Fetch/edit flavor surcharges from HamGit (GitLab), auto-deploy via Darkube
- **Single User Authorization** - Only authorized Telegram user can access

## Tech Stack

- Python 3.11
- aiogram 3.x (Telegram Bot API)
- httpx (async HTTP client)
- pydantic-settings (config management)
- Fly.io deployment

## Setup

### Local Development

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your tokens

# Run
python -m bot.main
```

### Environment Variables

```env
TELEGRAM_BOT_TOKEN=your_bot_token
ALLOWED_TELEGRAM_USER_ID=your_user_id

MENYOU_API_BASE_URL=https://menyou-svc-gw.darkube.ir/api/v1
MENYOU_RESTAURANT_ID=c7f3a9e2-1b4d-4f8e-9a6c-7d2e3b9f1c84
MENYOU_API_TOKEN=

HAMGIT_BASE_URL=https://hamgit.ir/api/v4
HAMGIT_PROJECT_PATH=ariatn8204/menu-spa
HAMGIT_BRANCH=main
HAMGIT_PRICING_FILE=src/components/CategorySection.tsx
HAMGIT_ACCESS_TOKEN=your_gitlab_token
```

### Deploy to Fly.io

```bash
# Install Fly CLI
curl -L https://fly.io/install.sh | sh

# Login
fly auth signup

# Launch app
fly launch

# Set secrets
fly secrets set TELEGRAM_BOT_TOKEN=... ALLOWED_TELEGRAM_USER_ID=... HAMGIT_ACCESS_TOKEN=...

# Deploy
fly deploy

# View logs
fly logs -a menyou-telegram-bot
```

## Project Structure

```
menyou-telegram-bot/
├── bot/
│   ├── main.py              # Entry point
│   ├── config.py            # Settings (pydantic)
│   ├── middlewares/
│   │   └── authorization.py # Single-user auth
│   ├── handlers/
│   │   ├── start.py         # /start command
│   │   └── menu.py          # All menu handlers
│   ├── keyboards/
│   │   └── menu.py          # Inline keyboards
│   ├── services/
│   │   └── menyou_api.py    # Menyou REST API client
│   └── utils/
│       ├── pricing.py       # HamGit pricing sync
│       └── format.py        # Text formatting
├── data/
│   └── gallery/             # Local images for menu items
├── Dockerfile
├── fly.toml
├── requirements.txt
└── .env.example
```

## Features Detail

### Menu Browsing
- Categories with pagination (5 per page)
- Items with pagination (5 per page)
- Item detail: name, prices (70/30 & 100%), description

### Item Management
- Edit: name, description, price (separate 70/30 & 100%)
- Delete with confirmation
- Add new: category → name → description → price

### Photo Gallery
- Browse local images (10 per page)
- Preview images (replaces current message)
- Select for item → upload to Menyou → update logoIds[0]

### Flavor Pricing (HamGit Sync)
- Fetches pricing from `src/components/CategorySection.tsx`
- Edit surcharges per item/flavor
- Commits to HamGit → Darkube auto-deploys frontend

## API Endpoints Used

- `GET /restaurants/{id}/all_menus`
- `PATCH /restaurants/{id}/menu/{menu_id}/item/{item_id}`
- `DELETE /restaurants/{id}/menu/{menu_id}/item/{item_id}`
- `POST /restaurants/{id}/menu/{menu_id}/item`
- `POST /documents/upload`
- HamGit: `GET/PUT /projects/{path}/repository/files/{file}`

## License

Private - for cafe owner use only.# redeploy trigger
# force rebuild Sat Dec 12 18:48:51 +0330 2026
