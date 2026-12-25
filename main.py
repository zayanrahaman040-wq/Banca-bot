import discord
from discord.ext import commands
import os

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)
attivo = set()

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Online: {bot.user}")

@bot.tree.command(name="setup", description="Attiva ban perma dal server")
async def setup(interaction: discord.Interaction):
    attivo.add(interaction.guild.id)
    await interaction.response.send_message("Fatto!")

@bot.event
async def on_member_join(member):
    if member.guild.id in attivo:
        await member.ban(reason="Ban perma dal server")

bot.run(TOKEN)
