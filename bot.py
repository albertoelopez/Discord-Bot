import discord
from discord import app_commands
from discord.ext import commands
import os
import json
import asyncio
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Bot configuration
TOKEN = os.getenv("DISCORD_TOKEN")
TRANSCRIPT_DIR = os.getenv("TRANSCRIPT_DIR", "transcripts")

# Ensure transcript directory exists
os.makedirs(TRANSCRIPT_DIR, exist_ok=True)

# Bot setup with necessary intents
intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)


def sanitize_filename(name: str) -> str:
    """Remove invalid characters from filename."""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, "_")
    return name


def format_message(msg: discord.Message) -> dict:
    """Convert a Discord message to a dictionary."""
    return {
        "id": msg.id,
        "author": str(msg.author),
        "author_id": msg.author.id,
        "content": msg.content,
        "timestamp": msg.created_at.isoformat(),
        "attachments": [{"filename": a.filename, "url": a.url} for a in msg.attachments],
        "embeds": [e.to_dict() for e in msg.embeds],
        "reactions": [{"emoji": str(r.emoji), "count": r.count} for r in msg.reactions],
    }


def generate_txt_transcript(messages: list[dict], channel_name: str, guild_name: str) -> str:
    """Generate a plain text transcript."""
    lines = [
        f"Transcript of #{channel_name} from {guild_name}",
        f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Total messages: {len(messages)}",
        "=" * 60,
        "",
    ]

    for msg in messages:
        timestamp = datetime.fromisoformat(msg["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"[{timestamp}] {msg['author']}")
        if msg["content"]:
            lines.append(f"  {msg['content']}")
        for attachment in msg["attachments"]:
            lines.append(f"  [Attachment: {attachment['filename']}]")
        if msg["reactions"]:
            reactions_str = " ".join(f"{r['emoji']}x{r['count']}" for r in msg["reactions"])
            lines.append(f"  Reactions: {reactions_str}")
        lines.append("")

    return "\n".join(lines)


def generate_html_transcript(messages: list[dict], channel_name: str, guild_name: str) -> str:
    """Generate an HTML transcript with styling."""
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Transcript - #{channel_name}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #36393f;
            color: #dcddde;
            padding: 20px;
        }}
        .header {{
            background: #2f3136;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
        }}
        .header h1 {{ color: #fff; margin-bottom: 10px; }}
        .header p {{ color: #72767d; }}
        .message {{
            display: flex;
            padding: 10px 20px;
            border-radius: 4px;
        }}
        .message:hover {{ background: #32353b; }}
        .avatar {{
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: #5865f2;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #fff;
            font-weight: bold;
            margin-right: 15px;
            flex-shrink: 0;
        }}
        .content {{ flex-grow: 1; }}
        .author {{
            color: #fff;
            font-weight: 500;
            margin-right: 10px;
        }}
        .timestamp {{
            color: #72767d;
            font-size: 0.75rem;
        }}
        .text {{
            margin-top: 5px;
            line-height: 1.4;
            word-wrap: break-word;
        }}
        .attachment {{
            margin-top: 10px;
            padding: 10px;
            background: #2f3136;
            border-radius: 4px;
            border-left: 3px solid #5865f2;
        }}
        .attachment a {{ color: #00aff4; text-decoration: none; }}
        .attachment a:hover {{ text-decoration: underline; }}
        .reactions {{
            margin-top: 8px;
            display: flex;
            gap: 5px;
            flex-wrap: wrap;
        }}
        .reaction {{
            background: #2f3136;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.85rem;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>#{channel_name}</h1>
        <p>Server: {guild_name}</p>
        <p>Messages: {len(messages)} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    <div class="messages">
"""

    for msg in messages:
        timestamp = datetime.fromisoformat(msg["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
        initial = msg["author"][0].upper() if msg["author"] else "?"
        content_escaped = (
            msg["content"]
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br>")
        )

        html += f"""
        <div class="message">
            <div class="avatar">{initial}</div>
            <div class="content">
                <span class="author">{msg['author']}</span>
                <span class="timestamp">{timestamp}</span>
                <div class="text">{content_escaped}</div>
"""
        for attachment in msg["attachments"]:
            html += f"""
                <div class="attachment">
                    <a href="{attachment['url']}" target="_blank">{attachment['filename']}</a>
                </div>
"""
        if msg["reactions"]:
            html += '                <div class="reactions">\n'
            for r in msg["reactions"]:
                html += f'                    <span class="reaction">{r["emoji"]} {r["count"]}</span>\n'
            html += "                </div>\n"

        html += """
            </div>
        </div>
"""

    html += """
    </div>
</body>
</html>
"""
    return html


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    print(f"Connected to {len(bot.guilds)} guild(s)")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")


@bot.tree.command(name="transcript", description="Create a transcript of messages from this channel")
@app_commands.describe(
    limit="Number of messages to fetch (default: 100, max: 10000)",
    format="Output format: txt, json, or html",
    before_message_id="Fetch messages before this message ID (optional)",
)
@app_commands.choices(
    format=[
        app_commands.Choice(name="Text (.txt)", value="txt"),
        app_commands.Choice(name="JSON (.json)", value="json"),
        app_commands.Choice(name="HTML (.html)", value="html"),
    ]
)
async def transcript(
    interaction: discord.Interaction,
    limit: int = 100,
    format: str = "txt",
    before_message_id: str = None,
):
    """Fetch and save channel messages to a file."""
    # Validate limit
    if limit < 1:
        limit = 1
    elif limit > 10000:
        limit = 10000

    await interaction.response.defer(ephemeral=True)

    try:
        # Parse before_message_id if provided
        before = None
        if before_message_id:
            try:
                before = discord.Object(id=int(before_message_id))
            except ValueError:
                await interaction.followup.send("Invalid message ID format.", ephemeral=True)
                return

        # Fetch messages
        messages = []
        async for msg in interaction.channel.history(limit=limit, before=before, oldest_first=True):
            messages.append(format_message(msg))

        if not messages:
            await interaction.followup.send("No messages found in the specified range.", ephemeral=True)
            return

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        channel_name = sanitize_filename(interaction.channel.name)
        guild_name = sanitize_filename(interaction.guild.name) if interaction.guild else "DM"
        filename = f"{guild_name}_{channel_name}_{timestamp}.{format}"
        filepath = os.path.join(TRANSCRIPT_DIR, filename)

        # Generate content based on format
        if format == "json":
            content = json.dumps(
                {
                    "channel": interaction.channel.name,
                    "channel_id": interaction.channel.id,
                    "guild": interaction.guild.name if interaction.guild else None,
                    "guild_id": interaction.guild.id if interaction.guild else None,
                    "generated_at": datetime.now().isoformat(),
                    "message_count": len(messages),
                    "messages": messages,
                },
                indent=2,
                ensure_ascii=False,
            )
        elif format == "html":
            content = generate_html_transcript(
                messages,
                interaction.channel.name,
                interaction.guild.name if interaction.guild else "DM",
            )
        else:  # txt
            content = generate_txt_transcript(
                messages,
                interaction.channel.name,
                interaction.guild.name if interaction.guild else "DM",
            )

        # Save to file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        # Send the file to the user
        file_size = os.path.getsize(filepath)
        file_size_str = f"{file_size / 1024:.1f} KB" if file_size > 1024 else f"{file_size} bytes"

        # If file is small enough, send it directly
        if file_size < 8 * 1024 * 1024:  # 8MB Discord limit
            with open(filepath, "rb") as f:
                discord_file = discord.File(f, filename=filename)
                await interaction.followup.send(
                    f"Transcript created: **{len(messages)}** messages ({file_size_str})",
                    file=discord_file,
                    ephemeral=True,
                )
        else:
            await interaction.followup.send(
                f"Transcript saved locally (too large to upload): `{filepath}`\n"
                f"**{len(messages)}** messages ({file_size_str})",
                ephemeral=True,
            )

    except discord.Forbidden:
        await interaction.followup.send(
            "I don't have permission to read messages in this channel.", ephemeral=True
        )
    except Exception as e:
        await interaction.followup.send(f"An error occurred: {str(e)}", ephemeral=True)
        raise


@bot.tree.command(name="transcript_range", description="Create a transcript between two message IDs")
@app_commands.describe(
    start_message_id="Message ID to start from",
    end_message_id="Message ID to end at",
    format="Output format: txt, json, or html",
)
@app_commands.choices(
    format=[
        app_commands.Choice(name="Text (.txt)", value="txt"),
        app_commands.Choice(name="JSON (.json)", value="json"),
        app_commands.Choice(name="HTML (.html)", value="html"),
    ]
)
async def transcript_range(
    interaction: discord.Interaction,
    start_message_id: str,
    end_message_id: str,
    format: str = "txt",
):
    """Fetch messages between two message IDs."""
    await interaction.response.defer(ephemeral=True)

    try:
        start_id = int(start_message_id)
        end_id = int(end_message_id)
    except ValueError:
        await interaction.followup.send("Invalid message ID format.", ephemeral=True)
        return

    # Ensure start is before end
    if start_id > end_id:
        start_id, end_id = end_id, start_id

    try:
        messages = []
        async for msg in interaction.channel.history(
            limit=None, after=discord.Object(id=start_id - 1), before=discord.Object(id=end_id + 1), oldest_first=True
        ):
            messages.append(format_message(msg))

        if not messages:
            await interaction.followup.send("No messages found in the specified range.", ephemeral=True)
            return

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        channel_name = sanitize_filename(interaction.channel.name)
        guild_name = sanitize_filename(interaction.guild.name) if interaction.guild else "DM"
        filename = f"{guild_name}_{channel_name}_{timestamp}.{format}"
        filepath = os.path.join(TRANSCRIPT_DIR, filename)

        # Generate content based on format
        if format == "json":
            content = json.dumps(
                {
                    "channel": interaction.channel.name,
                    "channel_id": interaction.channel.id,
                    "guild": interaction.guild.name if interaction.guild else None,
                    "guild_id": interaction.guild.id if interaction.guild else None,
                    "generated_at": datetime.now().isoformat(),
                    "message_count": len(messages),
                    "messages": messages,
                },
                indent=2,
                ensure_ascii=False,
            )
        elif format == "html":
            content = generate_html_transcript(
                messages,
                interaction.channel.name,
                interaction.guild.name if interaction.guild else "DM",
            )
        else:
            content = generate_txt_transcript(
                messages,
                interaction.channel.name,
                interaction.guild.name if interaction.guild else "DM",
            )

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        file_size = os.path.getsize(filepath)
        file_size_str = f"{file_size / 1024:.1f} KB" if file_size > 1024 else f"{file_size} bytes"

        if file_size < 8 * 1024 * 1024:
            with open(filepath, "rb") as f:
                discord_file = discord.File(f, filename=filename)
                await interaction.followup.send(
                    f"Transcript created: **{len(messages)}** messages ({file_size_str})",
                    file=discord_file,
                    ephemeral=True,
                )
        else:
            await interaction.followup.send(
                f"Transcript saved locally: `{filepath}`\n**{len(messages)}** messages ({file_size_str})",
                ephemeral=True,
            )

    except discord.Forbidden:
        await interaction.followup.send(
            "I don't have permission to read messages in this channel.", ephemeral=True
        )
    except Exception as e:
        await interaction.followup.send(f"An error occurred: {str(e)}", ephemeral=True)
        raise


@bot.tree.command(name="transcript_help", description="Show help for transcript commands")
async def transcript_help(interaction: discord.Interaction):
    """Display help information."""
    embed = discord.Embed(
        title="Transcript Bot Help",
        description="Save channel messages to text, JSON, or HTML files.",
        color=0x5865F2,
    )
    embed.add_field(
        name="/transcript",
        value="**limit**: Number of messages (1-10000)\n"
        "**format**: txt, json, or html\n"
        "**before_message_id**: Optional message ID to fetch before",
        inline=False,
    )
    embed.add_field(
        name="/transcript_range",
        value="**start_message_id**: Starting message ID\n"
        "**end_message_id**: Ending message ID\n"
        "**format**: txt, json, or html",
        inline=False,
    )
    embed.add_field(
        name="How to get Message IDs",
        value="1. Enable Developer Mode in Discord settings\n"
        "2. Right-click on a message\n"
        "3. Click 'Copy Message ID'",
        inline=False,
    )
    embed.set_footer(text="Transcripts are sent as downloadable files")

    await interaction.response.send_message(embed=embed, ephemeral=True)


if __name__ == "__main__":
    if not TOKEN:
        print("Error: DISCORD_TOKEN not found in environment variables.")
        print("Please create a .env file with your bot token.")
        exit(1)

    bot.run(TOKEN)
