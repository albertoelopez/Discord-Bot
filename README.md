# Discord Transcript Bot

A Discord bot that creates transcripts/archives of channel messages in multiple formats (TXT, JSON, HTML).

## Features

- `/transcript` - Save the last N messages from a channel (up to 10,000)
- `/transcript_range` - Save messages between two specific message IDs
- `/transcript_help` - Display help information
- Multiple export formats: Plain text, JSON, and styled HTML
- Includes message content, attachments, embeds, and reactions
- Files are sent directly to Discord (or saved locally if too large)

## Setup

### 1. Create a Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to "Bot" section and click "Add Bot"
4. Under "Privileged Gateway Intents", enable:
   - **Message Content Intent** (required to read message content)
5. Copy the bot token

### 2. Invite the Bot to Your Server

1. Go to "OAuth2" > "URL Generator"
2. Select scopes: `bot`, `applications.commands`
3. Select permissions:
   - Read Messages/View Channels
   - Read Message History
   - Send Messages
   - Attach Files
4. Copy the generated URL and open it to invite the bot

### 3. Configure and Run

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file with your token
cp .env.example .env
# Edit .env and add your DISCORD_TOKEN

# Run the bot
python bot.py
```

## Usage

### Basic Transcript
```
/transcript limit:500 format:html
```
Saves the last 500 messages as an HTML file.

### Transcript Between Messages
```
/transcript_range start_message_id:123456789 end_message_id:987654321 format:json
```

### Getting Message IDs
1. Enable Developer Mode: User Settings > Advanced > Developer Mode
2. Right-click any message > "Copy Message ID"

## Output Formats

| Format | Description |
|--------|-------------|
| **txt** | Plain text, lightweight and readable |
| **json** | Structured data, good for processing |
| **html** | Styled like Discord, great for viewing |

## File Structure

```
discord_bot/
├── bot.py              # Main bot code
├── requirements.txt    # Python dependencies
├── .env.example        # Environment template
├── .env                # Your configuration (create this)
└── transcripts/        # Saved transcripts (auto-created)
```

## Requirements

- Python 3.10+
- discord.py 2.3+
