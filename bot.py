
import discord
from discord.ext import commands
from discord import app_commands
import sqlite3
import secrets
import os

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", "0"))
ALLOWED_ROLE_ID = 1579629452101550260
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

db = sqlite3.connect("keys.db")
db.execute("""
CREATE TABLE IF NOT EXISTS keys (
    user_id INTEGER PRIMARY KEY,
    license_key TEXT UNIQUE NOT NULL,
    hwid TEXT,
    active INTEGER DEFAULT 1
)
""")
db.commit()

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


def authorized(member):
    return any(role.id == ALLOWED_ROLE_ID for role in member.roles)


class KeyPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Get Key",
        emoji="🔑",
        style=discord.ButtonStyle.success,
        custom_id="gjrls_get_key"
    )
    async def get_key(self, interaction, button):
        if not authorized(interaction.user):
            return await interaction.response.send_message(
                "You don't have permission to use this panel.",
                ephemeral=True
            )

        user_id = interaction.user.id

        result = db.execute(
            "SELECT license_key, active FROM keys WHERE user_id = ?",
            (user_id,)
        ).fetchone()

        if result and result[1]:
            key = result[0]
        else:
            key = "GJRL-" + secrets.token_hex(12).upper()
            db.execute(
                """INSERT OR REPLACE INTO keys
                   (user_id, license_key, hwid, active)
                   VALUES (?, ?, NULL, 1)""",
                (user_id, key)
            )
            db.commit()

        await interaction.response.send_message(
            f"Your key: `{key}`",
            ephemeral=True
        )

    @discord.ui.button(
        label="Reset HWID Key",
        emoji="🔄",
        style=discord.ButtonStyle.primary,
        custom_id="gjrls_reset_hwid"
    )
    async def reset_hwid(self, interaction, button):
        if not authorized(interaction.user):
            return await interaction.response.send_message(
                "You don't have permission to use this panel.",
                ephemeral=True
            )

        user_id = interaction.user.id

        result = db.execute(
            "SELECT license_key FROM keys WHERE user_id = ? AND active = 1",
            (user_id,)
        ).fetchone()

        if not result:
            return await interaction.response.send_message(
                "You don't have an active key.",
                ephemeral=True
            )

        db.execute(
            "UPDATE keys SET hwid = NULL WHERE user_id = ?",
            (user_id,)
        )
        db.commit()

        await interaction.response.send_message(
            "Your device authorization has been reset.",
            ephemeral=True
        )

    @discord.ui.button(
        label="Get Loader",
        emoji="📥",
        style=discord.ButtonStyle.secondary,
        custom_id="gjrls_get_loader"
    )
    async def get_loader(self, interaction, button):
        if not authorized(interaction.user):
            return await interaction.response.send_message(
                "You don't have permission to use this panel.",
                ephemeral=True
            )

        await interaction.response.send_message(
            "The loader hasn't been uploaded yet.",
            ephemeral=True
        )


@bot.tree.command(name="panel", description="Send the Gjrls key panel")
async def panel(interaction: discord.Interaction):
    if not authorized(interaction.user):
        return await interaction.response.send_message(
            "You don't have permission to create the panel.",
            ephemeral=True
        )

    embed = discord.Embed(
        title="GJRL'S KEY SYSTEM",
        description=(
            "Welcome to the authorization center.\n\n"
            "🔑 **Get Key** — Get your access key.\n"
            "🔄 **Reset HWID Key** — Reset your device authorization.\n"
            "📥 **Get Loader** — Receive the script loader."
        ),
        color=discord.Color.purple()
    )

    embed.set_footer(text="Gjrls Key System")

    await interaction.response.send_message(
        embed=embed,
        view=KeyPanel()
    )


@bot.event
async def on_ready():
    bot.add_view(KeyPanel())

    if GUILD_ID:
        guild = discord.Object(id=GUILD_ID)
        bot.tree.copy_global_to(guild=guild)
        await bot.tree.sync(guild=guild)
    else:
        await bot.tree.sync()

    print(f"Logged in as {bot.user}")


if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing")

bot.run(TOKEN)
