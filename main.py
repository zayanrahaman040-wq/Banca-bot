import os
import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

CANALE_RICHIESTA_STAFF = 1574012762248445953
CANALE_FORUM_SANZIONI = 1581296123115737148
CODICE = "rcait2x9"

IMG_SSU = "https://cdn.discordapp.com/attachments/1574009516545155112/1586428020845977755/IMG-20261226-WA3506.jpg?ex=6b3143ba&is=6b2ff23a&hm=b5b9803a0389dd13d81b1b8aa42d0be1d21799eb1a1a9c2dd978c1c50fac279e&"
IMG_SSD = "https://cdn.discordapp.com/attachments/1574009516545155112/1586428021441564672/IMG-20261226-WA1125.jpg?ex=6b3143ba&is=6b2ff23a&hm=11b4f550b2f52cf979dbb24084464110a11bcf9a3528150614a255f587828efb&"

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# ---------- FACCIA ROBLOX DAL NOME ----------
async def faccia_roblox(nome):
    async with aiohttp.ClientSession() as session:
        # Cerca utente dal nome
        async with session.post(
            "https://users.roblox.com/v1/usernames/users",
            json={"usernames": [nome], "excludeBannedUsers": False}
        ) as r:
            data = await r.json()
            if not data.get("data"):
                return None, None
            user_id = data["data"][0]["id"]
            nome_vero = data["data"][0]["name"]

        # Prende immagine faccia
        async with session.get(
            f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user_id}&size=420x420&format=Png&isCircular=false"
        ) as r:
            data = await r.json()
            if data.get("data"):
                return nome_vero, data["data"][0]["imageUrl"]
    return nome_vero, None

# ---------- SSU ----------
class MotivoStaff(discord.ui.Modal, title="Richiesta Staff"):
    motivo = discord.ui.TextInput(label="Motivo", style=discord.TextStyle.paragraph, required=True)

    async def on_submit(self, interaction: discord.Interaction):
        canale = bot.get_channel(CANALE_RICHIESTA_STAFF)
        embed = discord.Embed(title="📩 Richiesta Staff", color=discord.Color.green())
        embed.add_field(name="Utente", value=f"{interaction.user.mention} (`{interaction.user}`)", inline=False)
        embed.add_field(name="Motivo", value=self.motivo.value, inline=False)
        if canale:
            await canale.send(embed=embed)
        await interaction.response.send_message("✅ Richiesta staff inviata!", ephemeral=True)

class SSUView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Richiesta staff", style=discord.ButtonStyle.green, custom_id="richiesta_staff")
    async def richiesta(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(MotivoStaff())

    @discord.ui.button(label="Codice?", style=discord.ButtonStyle.blurple, custom_id="codice_ssu")
    async def codice(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"🔑 Codice: `{CODICE}`", ephemeral=True)

# ---------- BAN / WARN ----------
class RevocaBanView(discord.ui.View):
    def __init__(self, nome_roblox=""):
        super().__init__(timeout=None)
        self.nome_roblox = nome_roblox

    @discord.ui.button(label="Revoca ban", style=discord.ButtonStyle.red, custom_id="revoca_ban")
    async def revoca(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("❌ Solo chi ha Amministratore può revocare.", ephemeral=True)
        nome = self.nome_roblox
        if not nome and interaction.message.embeds:
            nome = interaction.message.embeds[0].title.replace("🔨 BAN - ", "").strip()
        await interaction.message.edit(view=None)
        await interaction.response.send_message(
            f"{interaction.user.mention} ha revocato ban di **@{nome}**\nPuoi ritornare in città!"
        )

class BanModal(discord.ui.Modal, title="Ban - Sanzione"):
    nome = discord.ui.TextInput(label="Nome Roblox", required=True)
    durata = discord.ui.TextInput(label="Numero giorni o perma", placeholder="Es: 3 giorni / perma", required=True)
    motivo = discord.ui.TextInput(label="Motivo (corto)", placeholder="Es: RDM", max_length=30, required=True)
    motivo_ufficiale = discord.ui.TextInput(label="Motivo ufficiale (lungo)", style=discord.TextStyle.paragraph, required=True)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        nome_vero, faccia = await faccia_roblox(self.nome.value.strip())
        if not nome_vero:
            return await interaction.followup.send(f"❌ Nome Roblox **{self.nome.value}** non trovato!", ephemeral=True)

        embed = discord.Embed(title=f"🔨 BAN - {nome_vero}", color=discord.Color.red())
        embed.add_field(name="Nome Roblox", value=nome_vero, inline=False)
        embed.add_field(name="Durata", value=self.durata.value, inline=False)
        embed.add_field(name="Motivo", value=self.motivo.value, inline=False)
        embed.add_field(name="Motivo ufficiale", value=self.motivo_ufficiale.value, inline=False)
        embed.add_field(name="Firma", value=f"{interaction.user.mention} (`{interaction.user}`)", inline=False)
        if faccia:
            embed.set_thumbnail(url=faccia)
            embed.set_image(url=faccia)

        canale = bot.get_channel(CANALE_FORUM_SANZIONI)
        if isinstance(canale, discord.ForumChannel):
            await canale.create_thread(name=f"BAN - {nome_vero} - {self.durata.value}", embed=embed, view=RevocaBanView(nome_vero))
        elif canale:
            await canale.send(embed=embed, view=RevocaBanView(nome_vero))
        await interaction.followup.send(f"✅ BAN registrato per **{nome_vero}**", ephemeral=True)

class WarnModal(discord.ui.Modal, title="Warn - Sanzione"):
    nome = discord.ui.TextInput(label="Nome Roblox", required=True)
    numero = discord.ui.TextInput(label="Numero warn (max 3)", placeholder="1, 2 o 3", required=True)
    motivo = discord.ui.TextInput(label="Motivo (corto)", placeholder="Es: RDM", max_length=30, required=True)
    motivo_ufficiale = discord.ui.TextInput(label="Motivo ufficiale (lungo)", style=discord.TextStyle.paragraph, required=True)

    async def on_submit(self, interaction: discord.Interaction):
        # Controllo max 3
        try:
            n = int(self.numero.value.strip())
        except:
            return await interaction.response.send_message("❌ Rifiutato: scrivi solo un numero, max è 3 warns!", ephemeral=True)
        if n > 3 or n < 1:
            return await interaction.response.send_message("❌ Rifiutato: non si può, max è 3 warns!", ephemeral=True)

        await interaction.response.defer(ephemeral=True)
        nome_vero, faccia = await faccia_roblox(self.nome.value.strip())
        if not nome_vero:
            return await interaction.followup.send(f"❌ Nome Roblox **{self.nome.value}** non trovato!", ephemeral=True)

        embed = discord.Embed(title=f"⚠️ WARN - {nome_vero}", color=discord.Color.orange())
        embed.add_field(name="Nome Roblox", value=nome_vero, inline=False)
        embed.add_field(name="Numero warn", value=f"{n}/3", inline=False)
        embed.add_field(name="Motivo", value=self.motivo.value, inline=False)
        embed.add_field(name="Motivo ufficiale", value=self.motivo_ufficiale.value, inline=False)
        embed.add_field(name="Firma", value=f"{interaction.user.mention} (`{interaction.user}`)", inline=False)
        if faccia:
            embed.set_thumbnail(url=faccia)
            embed.set_image(url=faccia)

        canale = bot.get_channel(CANALE_FORUM_SANZIONI)
        if isinstance(canale, discord.ForumChannel):
            await canale.create_thread(name=f"WARN - {nome_vero} - {n}/3", embed=embed)
        elif canale:
            await canale.send(embed=embed)
        await interaction.followup.send(f"✅ WARN {n}/3 registrato per **{nome_vero}**", ephemeral=True)

class BanWarnView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Ban", style=discord.ButtonStyle.red, emoji="🔨", custom_id="btn_ban")
    async def ban(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(BanModal())

    @discord.ui.button(label="Warn", style=discord.ButtonStyle.grey, emoji="⚠️", custom_id="btn_warn")
    async def warn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(WarnModal())

# ---------- COMANDI ----------
@bot.tree.command(name="ssu", description="Sessione online")
@app_commands.checks.has_permissions(manage_messages=True)
async def ssu(interaction: discord.Interaction):
    embed = discord.Embed(
        description="<a:SE_roles:1573040449940361234> ***SSU*** <a:SE_roles:1573040449940361234>\n***La Sessione e online! <a:status_online:1548427964637515857>\nEntrate game su! Per un roleplay migliore!***",
        color=discord.Color.green()
    )
    embed.set_image(url=IMG_SSU)
    await interaction.response.send_message(embed=embed, view=SSUView())

@bot.tree.command(name="ssd", description="Sessione offline")
@app_commands.checks.has_permissions(manage_messages=True)
async def ssd(interaction: discord.Interaction):
    embed = discord.Embed(
        description="<a:SE_roles:1573040449940361234> ***SSD*** <a:SE_roles:1573040449940361234>\n***La Sessione e offline!\nPer favore riposatevi e ci vedremo alla prossima apertura!***",
        color=discord.Color.red()
    )
    embed.set_image(url=IMG_SSD)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="banwarn", description="Pannello sanzioni solo moderatori")
@app_commands.checks.has_permissions(moderate_members=True)
async def banwarn(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🔨 Sistema Sanzioni",
        description="**Solo moderatori**\nPremi **Ban** o **Warn** e compila tutto.",
        color=discord.Color.dark_red()
    )
    await interaction.response.send_message(embed=embed, view=BanWarnView())

@bot.event
async def on_ready():
    bot.add_view(SSUView())
    bot.add_view(BanWarnView())
    bot.add_view(RevocaBanView())
    await bot.tree.sync()
    print(f"Online come {bot.user}")

# ========================================
# ⚠️ WARN STAFF - Matera Rp ❤️
# ========================================

RUOLI_WARN = {
    1: 1577324512846946304,
    2: 1577324569805725737,
    3: 1577324608737116330,
}

@bot.tree.command(name="warn-staff", description="Warn a uno staff di Matera Rp")
@app_commands.describe(utente="Utente staff da warnare", numero="Numero warn, max 3", motivo="Motivo del warn")
@app_commands.checks.has_permissions(moderate_members=True)
async def warn_staff(interaction: discord.Interaction, utente: discord.Member, numero: int, motivo: str):
    if numero > 3 or numero < 1:
        return await interaction.response.send_message("❌ non posso max e 3 numero warn a uno staff di Matera Rp ❤️", ephemeral=True)

    ruolo = interaction.guild.get_role(RUOLI_WARN[numero])
    if not ruolo:
        return await interaction.response.send_message("❌ Ruolo warn non trovato!", ephemeral=True)

    for n, ruolo_id in RUOLI_WARN.items():
        r = interaction.guild.get_role(ruolo_id)
        if r and r in utente.roles and n != numero:
            try:
                await utente.remove_roles(r)
            except:
                pass

    try:
        await utente.add_roles(ruolo)
    except discord.Forbidden:
        return await interaction.response.send_message("❌ Non posso dare il ruolo: ruolo bot troppo basso!", ephemeral=True)

    nome = utente.display_name
    for n in [1, 2, 3]:
        nome = nome.replace(f"[W.{n}] ", "").replace(f"[W.{n}]", "").strip()
    try:
        await utente.edit(nick=f"[W.{numero}] {nome}"[:32])
    except:
        pass

    embed = discord.Embed(title=f"⚠️ WARN STAFF {numero}/3", color=discord.Color.orange())
    embed.add_field(name="Utente", value=f"{utente.mention} (`{utente}`)", inline=False)
    embed.add_field(name="Numero warn", value=f"{numero}/3", inline=False)
    embed.add_field(name="Motivo", value=motivo, inline=False)
    embed.add_field(name="Firma", value=f"{interaction.user.mention} (`{interaction.user}`)", inline=False)
    await interaction.response.send_message(embed=embed)
# ========================================
# 🎤 SETUP CANTA IN VOCALE - Matera Rp ❤️
# ========================================
TESTO_CANZONE = "ce maes frantu grams, i più forti, non so come funziona, ma possibileeee"
FILE_AUDIO = "canzone.mp3"
asyncio = __import__("asyncio")
gTTS = __import__("gtts").gTTS
FFMPEG = __import__("imageio_ffmpeg").get_ffmpeg_exe()

def crea_canzone():
    gTTS(text=TESTO_CANZONE, lang="it").save(FILE_AUDIO)

async def canta_loop(vc):
    try:
        crea_canzone()
        print("File canzone creato:", os.path.exists(FILE_AUDIO), flush=True)
    except Exception as e:
        print("ERRORE gTTS:", e, flush=True)
        return
    while vc.is_connected():
        if not vc.is_playing():
            try:
                vc.play(discord.FFmpegPCMAudio(FILE_AUDIO, executable=FFMPEG), after=lambda e: print("ERRORE AUDIO:", e, flush=True))
                print("Sto cantando...", flush=True)
            except Exception as e:
                print("ERRORE FFMPEG:", e, flush=True)
                return
        await asyncio.sleep(1)

class SceltaCanale(discord.ui.Select):
    def __init__(self, canali):
        options = [discord.SelectOption(label=c.name[:100], value=str(c.id), emoji="🔊") for c in canali[:25]]
        super().__init__(placeholder="Dove lo metto? Scegli il canale...", options=options)
    async def callback(self, interaction: discord.Interaction):
        canale = interaction.guild.get_channel(int(self.values[0]))
        await interaction.response.defer(ephemeral=True)
        if interaction.guild.voice_client:
            await interaction.guild.voice_client.disconnect(force=True)
            await asyncio.sleep(1)
        vc = await canale.connect(self_deaf=True, self_mute=False)
        bot.loop.create_task(canta_loop(vc))
        await interaction.followup.send(f"✅ Spostato in **{canale.name}**\n🎤 Canto da solo: *{TESTO_CANZONE} ♪*", ephemeral=True)

class SetupView(discord.ui.View):
    def __init__(self, canali):
        super().__init__(timeout=60)
        self.add_item(SceltaCanale(canali))

@bot.tree.command(name="setup", description="Sposta il bot in vocale e fallo cantare")
@app_commands.checks.has_permissions(manage_channels=True)
async def setup(interaction: discord.Interaction):
    await interaction.response.send_message("🎤 **Dove lo metto?**\nScegli il canale, es. **ASSISTENZA 1**", view=SetupView(interaction.guild.voice_channels), ephemeral=True)

@bot.tree.command(name="stop", description="Fallo uscire dal vocale")
@app_commands.checks.has_permissions(manage_channels=True)
async def stop(interaction: discord.Interaction):
    if interaction.guild.voice_client:
        await interaction.guild.voice_client.disconnect(force=True)
        await interaction.response.send_message("👋 Uscito dal vocale!", ephemeral=True)
    else:
        await interaction.response.send_message("❌ Non sono in nessun vocale!", ephemeral=True)
        
bot.run(TOKEN)
