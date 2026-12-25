import discord
from discord.ext import commands
from discord import app_commands
import os

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

server_creati = set()

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Online: {bot.user}")

@bot.tree.command(name="inizia", description="Crea un altro server e manda il link")
async def inizia(interaction: discord.Interaction):
    await interaction.response.defer()

    guild = await bot.create_guild(name="Server di Zayan")
    server_creati.add(guild.id)

    canale = guild.text_channels[0]
    invito = await canale.create_invite(max_age=0, max_uses=0)

    await interaction.followup.send(f"Fatto! Entra qui:\n{invito.url}")

@bot.event
async def on_member_join(member):
    if member.guild.id in server_creati:
        if member.id == bot.user.id:
            return
        await member.kick(reason="Kick automatico")
        print(f"Kickato: {member}")

bot.run(TOKEN)
