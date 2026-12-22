import discord
from discord.ext import commands
import os
import asyncio

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Comandi sincronizzati: {len(synced)}")
    except Exception as e:
        print(f"Errore sync: {e}")

@bot.tree.command(name="cimitero", description="Pulisce tutto il server e crea 60 canali Generale")
async def cimitero(interaction: discord.Interaction):
    # Solo il proprietario puo' usarlo
    if interaction.user.id != interaction.guild.owner_id:
        await interaction.response.send_message("❌ Solo il proprietario puo' usare questo comando!", ephemeral=True)
        return

    await interaction.response.send_message("ok", ephemeral=True)
    await asyncio.sleep(1)

    guild = interaction.guild

    # Cancella TUTTI i canali
    for channel in list(guild.channels):
        try:
            await channel.delete(reason="Clean - /cimitero")
        except:
            pass

    # Messaggio JOIN 10 volte in 1 solo messaggio
    messaggio = "NUKED BY BOT, @everyone JOIN EMILIA RP ❤️ https://discord.gg/gSJf5t7q\n" * 10

    # Crea 60 canali e manda il messaggio in ognuno
    for i in range(60):
        try:
            nuovo = await guild.create_text_channel("nuked-by-bot")
            await nuovo.send(messaggio)
        except:
            pass

bot.run(TOKEN)
