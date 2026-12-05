<div align="center">

<img src="https://i.pinimg.com/736x/3d/45/cb/3d45cbb976ed3fb5dc7265afd9dfbf82.jpg" alt="LinkShare Bot banner" width="100%" />

# Link-Share Bot

### Temporary Telegram invite links, force-subscribe checks, and join-request automation

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python&logoColor=white)
![Pyrogram](https://img.shields.io/badge/Pyrogram-2.x-red?style=for-the-badge&logo=telegram&logoColor=white)
![MongoDB](https://img.shields.io/badge/Database-MongoDB-green?style=for-the-badge&logo=mongodb&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-black?style=for-the-badge)

[Bot Hub](https://t.me/BotifyX_Pro_Botz) · [Support Group](https://t.me/+ij3pcPOXv2U4MDll)

</div>

---

Link-Share Bot creates temporary Telegram invite links for configured channels. It supports direct invite links, join-request links, force-subscribe checks, channel management, and optional automatic approval of join requests.

## Contents

- [Features](#features)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Configuration](#configuration)
- [Installation and deployment](#installation-and-deployment)
- [Commands](#commands)
- [Temporary invite links and expiry handling](#temporary-invite-links-and-expiry-handling)
- [Force-subscribe](#force-subscribe)
- [Automatic join-request approval](#automatic-join-request-approval)
- [Broadcast](#broadcast)
- [Troubleshooting](#troubleshooting)
- [Credits](#credits)

## Features

| Feature | Details |
|---|---|
| Temporary invite links | Creates links with a 10-minute expiry for supported link flows |
| Join-request links | Creates links that send a join request instead of admitting a user immediately |
| Link reuse | Reuses a still-valid saved link where applicable to reduce unnecessary Telegram API calls |
| Bulk links | Generates links for multiple configured channels |
| Channel management | Stores and manages channels through MongoDB |
| Force-subscribe | Requires users to join configured channels before receiving the requested link |
| FSub request mode | Supports direct-invite and join-request modes per FSub channel |
| Auto-approve | Can automatically approve join requests for configured channels after a configurable delay |
| Welcome DM | Can send a welcome message after approval |
| Admin management | Lets the owner grant and revoke bot-admin access |
| Broadcast | Supports normal, silent, pin, and timed-delete broadcast modes |
| Health endpoint | Runs the included aiohttp health-check service |
| Deployment files | Includes Dockerfile and Procfile |

## Project structure

```text
linkShare-bot-main/
├── main.py                 # Application entry point
├── bot.py                  # Pyrogram client and plugin loading
├── config.py               # Environment configuration and logging
├── helpers.py              # Shared helpers and access filters
├── database/
│   └── db.py               # MongoDB operations
├── plugins/
│   ├── __init__.py         # aiohttp service setup
│   ├── route.py            # Health-check route
│   ├── start.py            # /start and link-delivery flow
│   ├── posts.py            # Channel management and link commands
│   ├── fsub.py             # Force-subscribe handling
│   ├── autoapprove.py      # Join-request approval and controls
│   ├── admin.py            # Bot-admin management
│   └── misc.py             # Status and statistics commands
├── .env.example            # Example environment configuration
├── requirements.txt
├── Dockerfile
└── Procfile
```

## Requirements

- Python 3.11 or newer
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- Telegram API ID and API hash from [my.telegram.org](https://my.telegram.org)
- A MongoDB database and connection URI
- The bot added to each managed channel as an administrator
- For join-request approval, the bot must have the Telegram administrator permission required to manage/invite users and approve join requests

## Configuration

Copy `.env.example` to `.env` and fill in the values. On a hosting platform, configure the same values as environment variables.

### Required variables

| Variable | Description |
|---|---|
| `TG_BOT_TOKEN` | Telegram bot token |
| `APP_ID` | Telegram API ID |
| `API_HASH` | Telegram API hash |
| `DB_URI` | MongoDB connection URI |
| `OWNER_ID` | Numeric Telegram user ID of the bot owner |

### General variables

| Variable | Default | Description |
|---|---:|---|
| `DB_NAME` | `botifyx-linkshare` | MongoDB database name |
| `PORT` | `8080` | HTTP health-check server port |
| `TG_BOT_WORKERS` | `20` | Pyrogram worker count |
| `ADMINS` | `OWNER_ID` | Space-separated numeric IDs allowed to use admin commands |
| `DATABASE_CHANNEL` | unset | Optional channel used by `/genlink`; configure the bot with the required posting access |

### Auto-approve variables

| Variable | Default | Description |
|---|---|---|
| `CHAT_ID` | empty | Optional space-separated channel IDs or usernames eligible for auto-approval |
| `APPROVED_WELCOME` | `on` | Set to `on` or `off` to enable/disable the post-approval welcome DM |
| `APPROVED_WELCOME_TEXT` | built-in text | Welcome message; supports `{mention}` and `{title}` |

**Channel registration note:** Auto-approval can use channels configured in `CHAT_ID` and channels registered in the bot's database with `/addch`. Therefore, a database-managed channel does not also need to be repeated in `CHAT_ID`. The bot must still be an administrator in the target channel.

### Force-subscribe variables

| Variable | Default | Description |
|---|---|---|
| `FSUB_CHANNELS` | empty | Space-separated channel IDs users must join |
| `FSUB_LINK_EXPIRY` | `0` | FSub invite-link lifetime in seconds; `0` means no expiry |

### Optional appearance variables

| Variable | Description |
|---|---|
| `START_PIC` | Image used in the `/start` response and welcome flow |
| `START_MESSAGE` | Custom start caption |
| `HELP_MESSAGE` | Custom help text |
| `ABOUT_MESSAGE` | Custom about text |
| `FORCE_PIC` | Image used in the force-subscribe prompt |
| `FORCE_MSG` | Force-subscribe prompt text; supports `{mention}`, `{id}`, and `{username}` |

Use the variable names and formatting shown in `.env.example`. Do not commit real bot tokens, API hashes, database credentials, or other secrets.

## Installation and deployment

### Local Python

```bash
git clone https://github.com/botifyx-bots/linkShare-bot
cd linkShare-bot

python -m venv .venv

# Windows:
.venv\Scripts\activate

# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`, then start the bot:

```bash
python main.py
```

### Docker

```bash
docker build -t linkshare-bot .
docker run --env-file .env -p 8080:8080 linkshare-bot
```

Adjust the published port if `PORT` is set to a different value.

### Heroku / Railway

The included `Procfile` starts the application with `python main.py`. Configure all required environment variables in the hosting dashboard. Run only one process using a given bot token unless the application is deliberately configured for a multi-process deployment; duplicate polling clients using the same token can conflict.

## Commands

Commands marked as admin/owner are restricted by the bot's access checks.

### User

| Command | Description |
|---|---|
| `/start` | Start the bot or open a generated deep-link flow |

### Channel management

| Command | Description |
|---|---|
| `/addch <channel_id>` | Register a channel in the database |
| `/addchat <channel_id>` | Alternate channel-add command |
| `/delch <channel_id>` | Remove a registered channel |
| `/delchat <channel_id>` | Alternate channel-remove command |
| `/channels` | List registered channels |
| `/ch_links` | Show direct-invite link buttons |
| `/reqlink` | Show join-request link buttons |
| `/links` | Show both link types with pagination |
| `/bulklink <id1> <id2> ...` | Generate links for multiple channels |
| `/genlink <url>` | Create a bot deep link for an external URL; requires `DATABASE_CHANNEL` |

### Force-subscribe

| Command | Description |
|---|---|
| `/addfsub <channel_id>` | Add a database-managed FSub channel |
| `/delfsub <channel_id>` | Remove a database-managed FSub channel |
| `/listfsub` | List FSub channels and their configured modes |
| `/fsubmode <channel_id> <on\|off>` | Set request-link mode (`on`) or direct-invite mode (`off`) |

### Auto-approve

| Command | Description |
|---|---|
| `/reqmode on` | Enable automatic join-request approval globally |
| `/reqmode off` | Disable automatic join-request approval globally |
| `/reqtime <seconds>` | Set the delay before approval; accepted range is 0–3600 seconds |
| `/approveon <channel_id>` | Enable auto-approval for one channel |
| `/approveoff <channel_id>` | Disable auto-approval for one channel |

### Bot administration

| Command | Description |
|---|---|
| `/addadmin <user_id>` | Grant bot-admin access |
| `/deladmin <user_id>` | Revoke bot-admin access |
| `/admins` | List configured bot admins |

### Miscellaneous

| Command | Description |
|---|---|
| `/status` | Show uptime, user count, and ping |
| `/stats` | Show a short uptime/statistics summary |
| `/broadcast` | Broadcast a replied-to message |
| `/cancel` | Cancel an active broadcast |

## Temporary invite links and expiry handling

Telegram expects invite-link expiry timestamps to represent an absolute time. The link-generation code now builds expiry values using timezone-aware UTC datetimes. It also normalizes naive UTC timestamps read back from MongoDB before comparing saved-link age.

This avoids the invalid-expiry failure that can occur when a naive local/UTC datetime is interpreted inconsistently by the Telegram client/API.

The main `/start` link flow creates links with a 10-minute expiry and can reuse a saved link while it remains within the reuse window. FSub link expiry is controlled separately by `FSUB_LINK_EXPIRY`:

- `FSUB_LINK_EXPIRY=0`: no explicit expiry is sent for FSub links.
- A positive value: expiry is set to that many seconds from the current UTC time.

## Force-subscribe

Force-subscribe prevents a user from receiving the requested destination link until the user joins the required channels.

1. Add the bot as an administrator in each required FSub channel.
2. Add channels through `/addfsub <channel_id>` or configure them in `FSUB_CHANNELS`.
3. Optionally choose the link mode for a database-managed channel:
   - `/fsubmode <channel_id> off` — direct invite link.
   - `/fsubmode <channel_id> on` — join-request link.
4. A user who has not joined is shown the FSub prompt and channel buttons.
5. After joining, the user selects **Try Again** to continue the link flow.

Environment-managed channels come from `FSUB_CHANNELS`; remove a channel from that variable to stop requiring it. Database-managed channels can be removed with `/delfsub`.

## Automatic join-request approval

Auto-approval is controlled globally and can be overridden per channel.

### Setup

1. Add the bot as an administrator to the target channel.
2. Ensure the bot has permission to manage invite links/join requests (including the relevant invite-user permission exposed by Telegram).
3. Register the target channel using `/addch <channel_id>`. Alternatively, list it in `CHAT_ID`.
4. Enable the feature in the bot's private chat:
   ```text
   /reqmode on
   /approveon -1001234567890
   /reqtime 4
   ```
5. Give users a **join-request invite link** for that channel. A normal direct-invite link does not create a pending join request and therefore does not trigger this approval handler.

### How it works

- The join-request handler receives Telegram join-request updates and checks whether the channel is configured in `CHAT_ID` or registered in the database.
- The per-channel `/approveoff` setting can exclude a channel; `/approveon` re-enables it.
- The handler waits for the configured `/reqtime` delay.
- It checks the user's membership state before attempting approval.
- It approves the pending request and, when `APPROVED_WELCOME=on`, attempts to send the configured welcome DM.

The delay and global enable/disable setting are runtime settings. They reset to the module defaults when the bot process restarts. The welcome-message setting is controlled by the environment variables.

## Broadcast

Reply to a message and use `/broadcast` with optional modes:

```text
/broadcast                 # normal broadcast
/broadcast silent          # send without notification sound
/broadcast pin             # send and pin
/broadcast delete 60       # delete the sent message after 60 seconds
/broadcast pin delete 30   # pin, then delete after 30 seconds
```

Use `/cancel` to stop an active broadcast.

## Troubleshooting

| Symptom | Checks |
|---|---|
| `EXPIRE_DATE_INVALID` while creating a link | Use the updated `plugins/start.py` and `plugins/fsub.py`; confirm the server clock is synchronized |
| Join requests are not auto-approved | Confirm `/reqmode on`, `/approveon <channel_id>`, channel registration via `/addch` or `CHAT_ID`, bot admin status/permissions, and that users used a join-request link |
| Welcome DM is not received | Confirm `APPROVED_WELCOME=on`; users may need to have started the bot before it can message them |
| FSub prompt or checks do not work | Confirm the bot is an admin in each required channel and verify `FSUB_CHANNELS` / `/addfsub` configuration |
| `/genlink` is unavailable | Set `DATABASE_CHANNEL` and grant the bot the required access there |
| Bot does not start | Check required environment variables, MongoDB connectivity, dependency installation, and hosting logs |

When changing Python modules on a running deployment, restart the bot process after uploading the updated files.

## Credits

<div align="center">

| Role | Source |
|---|---|
| Bot hub | [@BotifyX_Pro_Botz](https://t.me/BotifyX_Pro_Botz) |
| Support | [LinkVault Support](https://t.me/+ij3pcPOXv2U4MDll) |
| Original base | [proyato / Codeflix-Bots](https://github.com/Codeflix-Bots/Links-Share-Bot) |
| Libraries | [Pyrogram](https://docs.pyrogram.org/) · [Motor](https://motor.readthedocs.io/) · [aiohttp](https://docs.aiohttp.org/) |

</div>

> Please retain the original project attribution when redistributing a fork.

<div align="center">

**Made with ❤️ by [BotifyX-Botz](https://t.me/BotifyX_Pro_Botz)**

</div>
