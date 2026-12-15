import os
import secrets
import discord
from discord.ext import commands
from discord import app_commands
import database

TOKEN = os.environ["DISCORD_TOKEN"]
GUILD_ID = int(os.environ["GUILD_ID"])
ALLOWED_ROLE_ID = 1579629452101550260
ADMIN_ROLE_ID = int(os.getenv("ADMIN_ROLE_ID", str(ALLOWED_ROLE_ID)))
LOADER_URL = os.getenv(
    "LOADER_URL",
    "https://raw.githubusercontent.com/jaycedoll/vaut/refs/heads/main/loader.lua"
)

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

def has_role(member, role_id):
    return isinstance(member, discord.Member) and any(
        role.id == role_id for role in member.roles
    )

def can_use(member):
    return has_role(member, ALLOWED_ROLE_ID)

def can_admin(member):
    return has_role(member, ADMIN_ROLE_ID)

class KeyPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Get Key", emoji="🔑",
        style=discord.ButtonStyle.success,
        custom_id="gjrls_panel_get_key"
    )
    async def get_key(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not can_use(interaction.user):
            return await interaction.response.send_message(
                "You need the authorized role to use this panel.", ephemeral=True
            )

        row = database.get_license_by_user(interaction.user.id)
        if row and row["active"]:
            key = row["license_key"]
        else:
            key = "GJRL-" + secrets.token_hex(12).upper()
            database.create_or_replace_license(interaction.user.id, key)

        await interaction.response.send_message(
            f"Your Gjrls key: `{key}`\nKeep it private.",
            ephemeral=True
        )

    @discord.ui.button(
        label="Reset HWID Key", emoji="🔄",
        style=discord.ButtonStyle.primary,
        custom_id="gjrls_panel_reset_device"
    )
    async def reset_device(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not can_use(interaction.user):
            return await interaction.response.send_message(
                "You need the authorized role to use this panel.", ephemeral=True
            )

        if database.reset_device(interaction.user.id):
            message = "Your device binding has been reset. Your next successful verification will bind the key again."
        else:
            message = "You don't have an active key to reset."
        await interaction.response.send_message(message, ephemeral=True)

    @discord.ui.button(
        label="Get Loader", emoji="📥",
        style=discord.ButtonStyle.secondary,
        custom_id="gjrls_panel_get_loader"
    )
    async def get_loader(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not can_use(interaction.user):
            return await interaction.response.send_message(
                "You need the authorized role to use this panel.", ephemeral=True
            )

        code = f'loadstring(game:HttpGet("{LOADER_URL}"))()'
        await interaction.response.send_message(
            f"Your loader command:\n```lua\n{code}\n```",
            ephemeral=True
        )

@bot.event
async def on_ready():
    database.init_db()
    bot.add_view(KeyPanel())
    guild = discord.Object(id=GUILD_ID)
    bot.tree.copy_global_to(guild=guild)
    await bot.tree.sync(guild=guild)
    print(f"Logged in as {bot.user}")

@bot.tree.command(name="panel", description="Post the Gjrls key panel")
async def panel(interaction: discord.Interaction):
    if not can_admin(interaction.user):
        return await interaction.response.send_message(
            "You need the configured admin role to post the panel.", ephemeral=True
        )
    embed = discord.Embed(
        title="GJRL'S KEY SYSTEM",
        description=(
            "Use the buttons below:\n\n"
            "🔑 **Get Key** — receive your access key.\n"
            "🔄 **Reset HWID Key** — clear your device binding.\n"
            "📥 **Get Loader** — receive the loader command."
        ),
        color=discord.Color.from_rgb(190, 105, 255)
    )
    embed.set_footer(text="Gjrls Key System")
    await interaction.response.send_message(embed=embed, view=KeyPanel())

@bot.tree.command(name="revoke", description="Admin: revoke a license key")
@app_commands.describe(key="The license key to revoke")
async def revoke(interaction: discord.Interaction, key: str):
    if not can_admin(interaction.user):
        return await interaction.response.send_message("Not authorized.", ephemeral=True)
    found = database.revoke_key(key.strip())
    await interaction.response.send_message(
        "Key revoked." if found else "Key not found.", ephemeral=True
    )

if __name__ == "__main__":
    bot.run(TOKEN)
