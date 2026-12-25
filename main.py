import discord
from discord.ext import commands
from discord import app_commands
import os

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Online: {bot.user}")

@bot.tree.command(name="segnala", description="Segnala un utente per cose gravi")
@app_commands.describe(tipo="Che cosa ha fatto?", utente="Nome o ID utente", motivo="Spiega cosa hai visto")
@app_commands.choices(tipo=[
    app_commands.Choice(name="Molestie", value="Molestie"),
    app_commands.Choice(name="Minacce", value="Minacce"),
    app_commands.Choice(name="Truffa / Scam", value="Truffa / Scam"),
    app_commands.Choice(name="Contenuti illegali", value="Contenuti illegali"),
    app_commands.Choice(name="Altro grave", value="Altro grave"),
])
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def segnala(interaction: discord.Interaction, tipo: app_commands.Choice[str], utente: str, motivo: str):
    embed = discord.Embed(
        title="🚨 SEGNALAZIONE PRONTA",
        description=f"**Tipo:** {tipo.value}\n**Utente:** {utente}\n**Motivo:** {motivo}",
        colour=0xFF0000
    )
    embed.add_field(name="Ora mandala a Discord qui:", value="https://dis.gd/report", inline=False)
    embed.set_footer(text=f"Segnalato da {interaction.user.name}")
    await interaction.response.send_message(embed=embed, ephemeral=True)

bot.run(TOKEN)
