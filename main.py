# ============================================================
# EMILIA RP - 1/6 - BAN-WARN - LUNGO
# ============================================================
import discord
from discord.ext import commands, tasks
from discord import app_commands
import aiohttp
import os, json, time
from datetime import datetime
import pytz

TOKEN = os.getenv("DISCORD_TOKEN")
ITALIA = pytz.timezone("Europe/Rome")

intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# --- PERMESSI ---
def is_admin(interaction):
    return interaction.user.guild_permissions.administrator

def can_use_app(interaction):
    p = interaction.user.guild_permissions
    return p.administrator or p.use_application_commands

def carica():
    try:
        with open("config6.json") as f: return json.load(f)
    except: return {}
def salva(d):
    with open("config6.json","w") as f: json.dump(d,f)
def get_cfg(guild_id, nome):
    return carica().get(str(guild_id), {}).get(nome, {})
def set_cfg(guild_id, nome, log_id, pannello_id):
    d = carica()
    g = d.get(str(guild_id), {})
    g[nome] = {"log": log_id, "pannello": pannello_id}
    d[str(guild_id)] = g
    salva(d)

def load_db():
    try:
        with open("db.json") as f: return json.load(f)
    except: return {}
def save_db(d):
    with open("db.json","w") as f: json.dump(d,f)

async def get_roblox_data(username):
    async with aiohttp.ClientSession() as session:
        async with session.post("https://users.roblox.com/v1/usernames/users", json={"usernames":[username],"excludeBannedUsers":False}) as r:
            data = await r.json()
            if not data.get("data"): return None, None
            uid = data["data"][0]["id"]
        async with session.get(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={uid}&size=420x420&format=Png&isCircular=false") as r2:
            d2 = await r2.json()
            return uid, d2["data"][0]["imageUrl"]
    return None, None

# ============================================================
# 1) BAN-WARN - DESCRIPTION LUNGA
# ============================================================
class RevocaBanView(discord.ui.View):
    def __init__(self, nome=""):
        super().__init__(timeout=None); self.nome_giocatore=nome
    @discord.ui.button(label="✅ REVOCA BAN", style=discord.ButtonStyle.green, custom_id="revoca_ban_btn")
    async def revoca_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin(interaction):
            return await interaction.response.send_message("❌ Solo chi ha Amministratore può revocare un ban!", ephemeral=True)
        button.disabled=True; button.label="✅ BAN REVOCATO"
        await interaction.response.edit_message(view=self)
        e=discord.Embed(title="✅ BAN REVOCATO", description=f"{interaction.user.mention} ha revocato il ban di **{self.nome_giocatore}**\n\nIl giocatore **{self.nome_giocatore}** è stato **SBANNATO** e può tornare in città.", color=0x00FF00)
        e.set_footer(text=f"Revocato da: {interaction.user.display_name}")
        e.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
        await interaction.channel.send(content=f"{interaction.user.mention} ha revocato il ban di **{self.nome_giocatore}** - SBANNATO ✅", embed=e)

class BanModal(discord.ui.Modal, title="BAN - Cittadino"):
    nome=discord.ui.TextInput(label="Nome Roblox", placeholder="Es. Gigitopo17", required=True)
    motivo=discord.ui.TextInput(label="MOTIVO", placeholder="Es. Raid", required=True)
    giorni=discord.ui.TextInput(label="Giorni", placeholder="Es. 7 o perma", required=True)
    descrizione=discord.ui.TextInput(label="Cosa è successo? Spiega", placeholder="Es. Il cittadino è entrato in città e ha iniziato a...", style=discord.TextStyle.paragraph, required=True, max_length=1000)
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        cfg=get_cfg(interaction.guild.id,"banwarn")
        if not cfg.get("log"): return await interaction.followup.send("❌ Prima fai /pannello_banwarn!", ephemeral=True)
        uid, avatar = await get_roblox_data(self.nome.value)
        e=discord.Embed(title="🔨 BAN - CITTADINO ESPULSO DALLA CITTÀ", description=f"Si comunica ufficialmente che il cittadino **{self.nome.value}** è stato **BANNATO** dalla città.\n\nLa decisione è stata presa dallo staff dopo aver valutato la gravità di quanto accaduto.", color=0xFF0000)
        if avatar: e.set_thumbnail(url=avatar); e.set_image(url=avatar)
        e.add_field(name="👤 Nome Roblox", value=f"`{self.nome.value}`", inline=False)
        e.add_field(name="📅 Durata Ban", value=f"**{self.giorni.value} giorni** - Se c'è scritto perma è PERMANENTE.", inline=False)
        e.add_field(name="📝 MOTIVO UFFICIALE", value=f"**{self.motivo.value}**", inline=False)
        e.add_field(name="📖 COSA È SUCCESSO - SPIEGAZIONE COMPLETA", value=f"{self.descrizione.value}", inline=False)
        e.add_field(name="⚖️ DECISIONE DELLO STAFF", value="Dopo aver controllato prove, clip e testimonianze, lo staff ha deciso di applicare il ban per mantenere la città pulita e rispettosa per tutti i cittadini.", inline=False)
        e.set_footer(text=f"Firmato da: {interaction.user.display_name} | {interaction.user.name} | Staff Città")
        e.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
        forum=bot.get_channel(cfg["log"]) or await bot.fetch_channel(cfg["log"])
        if isinstance(forum, discord.ForumChannel): await forum.create_thread(name=f"BAN - {self.nome.value} - {self.giorni.value} giorni", embed=e, view=RevocaBanView(self.nome.value))
        else: await forum.send(embed=e, view=RevocaBanView(self.nome.value))
        await interaction.followup.send(f"✅ Ban pubblicato in {forum.mention}!", ephemeral=True)

class WarnModal(discord.ui.Modal, title="WARN - Cittadino"):
    nome=discord.ui.TextInput(label="Nome Roblox", placeholder="Es. Gigitopo17", required=True)
    numero=discord.ui.TextInput(label="Numero Warn", placeholder="Es. 1 / 2 / 3", required=True)
    motivo=discord.ui.TextInput(label="Motivo", placeholder="Es. Fail RP", required=True)
    descrizione=discord.ui.TextInput(label="Cosa è successo? Spiega", placeholder="Es. Il cittadino durante l'RP ha...", style=discord.TextStyle.paragraph, required=True, max_length=1000)
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        cfg=get_cfg(interaction.guild.id,"banwarn")
        if not cfg.get("log"): return await interaction.followup.send("❌ Prima fai /pannello_banwarn!", ephemeral=True)
        uid, avatar = await get_roblox_data(self.nome.value)
        e=discord.Embed(title="⚠️ WARN - AVVISO UFFICIALE", description=f"Si comunica ufficialmente che il cittadino **{self.nome.value}** ha ricevuto un **WARN**.\n\nQuesto è un avviso ufficiale dello staff. Il cittadino è invitato a leggere attentamente cosa è successo e a non ripetere più questo comportamento.", color=0xFFA500)
        if avatar: e.set_thumbnail(url=avatar); e.set_image(url=avatar)
        e.add_field(name="👤 Nome Roblox", value=f"`{self.nome.value}`", inline=False)
        e.add_field(name="🔢 Numero Warn", value=f"Questo è il **Warn numero {self.numero.value}**", inline=False)
        e.add_field(name="📝 MOTIVO UFFICIALE", value=f"**{self.motivo.value}**", inline=False)
        e.add_field(name="📖 COSA È SUCCESSO - SPIEGAZIONE COMPLETA", value=f"{self.descrizione.value}", inline=False)
        e.add_field(name="⚖️ COSA SUCCEDE ORA?", value="Al raggiungimento di 3 warn verrà bannato dalla città. Si consiglia di rileggere il regolamento e comportarsi correttamente in RP.", inline=False)
        e.set_footer(text=f"Firmato da: {interaction.user.display_name} | {interaction.user.name} | Staff Città")
        e.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
        forum=bot.get_channel(cfg["log"]) or await bot.fetch_channel(cfg["log"])
        if isinstance(forum, discord.ForumChannel): await forum.create_thread(name=f"WARN {self.numero.value} - {self.nome.value}", embed=e)
        else: await forum.send(embed=e)
        await interaction.followup.send(f"✅ Warn pubblicato in {forum.mention}!", ephemeral=True)

class BanWarnView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🔨 BAN", style=discord.ButtonStyle.red, custom_id="ban_btn")
    async def ban_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not can_use_app(interaction): return await interaction.response.send_message("❌ Non hai il permesso di utilizzare le app!", ephemeral=True)
        await interaction.response.send_modal(BanModal())
    @discord.ui.button(label="⚠️ WARN", style=discord.ButtonStyle.primary, custom_id="warn_btn")
    async def warn_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not can_use_app(interaction): return await interaction.response.send_message("❌ Non hai il permesso di utilizzare le app!", ephemeral=True)
        await interaction.response.send_modal(WarnModal())

@bot.tree.command(name="pannello_banwarn", description="Ban-Warn: scegli LOG e PANNELLO")
async def pannello_banwarn(interaction: discord.Interaction, log: discord.abc.GuildChannel, pannello_canale: discord.abc.GuildChannel):
    if not can_use_app(interaction): return await interaction.response.send_message("❌ Non hai il permesso di utilizzare le app o Amministratore!", ephemeral=True)
    set_cfg(interaction.guild.id,"banwarn",log.id,pannello_canale.id)
    e=discord.Embed(title="🛡️ Pannello Moderazione", description="Clicca un bottone per bannare o warnare un cittadino.", color=0x2b2d31)
    await pannello_canale.send(embed=e, view=BanWarnView())
    await interaction.response.send_message(f"✅ BAN-WARN\n📝 LOG -> {log.mention}\n🛡️ PANNELLO -> {pannello_canale.mention}", ephemeral=True)

# ============================================================
# AVVIO
# ============================================================
@bot.event
async def on_ready():
    bot.add_view(BanWarnView())
    bot.add_view(RevocaBanView())
    await bot.tree.sync()
    print(f"Bot online: {bot.user}", flush=True)

# ============================================================
# SSU / SSD - EMERALD RP
# ============================================================
@bot.tree.command(name="ssu", description="Sessione online - Emerald RP")
async def ssu(interaction: discord.Interaction):
    if not can_use_app(interaction):
        return await interaction.response.send_message("❌ Non hai il permesso di utilizzare le app!", ephemeral=True)
    e = discord.Embed(
        title="***SESSIONE E ONLINE 🟢!***",
        description="La Sessione e online IL codice andate nel canale: https://discord.com/channels/1581810454836027606/1584649587262623820\nEntrate numerosi in game!",
        color=0x00FF00
    )
    e.set_image(url="https://cdn.discordapp.com/attachments/1586484891183227050/1586702563170975744/IMG-20261227-WA9311.jpg?ex=6b32436a&is=6b30f1ea&hm=10f97837e655dd431e1f909fbbd8c62ddb9fb8ad4526b557ee236f5adbcd18bf&")
    e.set_footer(text=f"Emerald RP | Aperto da: {interaction.user.display_name}")
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="ssd", description="Sessione offline - Emerald RP")
async def ssd(interaction: discord.Interaction):
    if not can_use_app(interaction):
        return await interaction.response.send_message("❌ Non hai il permesso di utilizzare le app!", ephemeral=True)
    e = discord.Embed(
        title="***SESSIONE E OFFLINE ⛔***",
        description="La citta di Emerald Rp e chiusa\nAspettate la prossima apertura!\nBuona giornata cari cittadini!",
        color=0xFF0000
    )
    e.set_image(url="https://cdn.discordapp.com/attachments/1586484891183227050/1586702562546163732/IMG-20261227-WA1723.jpg?ex=6b32436a&is=6b30f1ea&hm=6614e813c05a89c4e119b9aa9152926da2953c35bd98841e1abe301589a6531d&")
    e.set_footer(text=f"Emerald RP | Chiuso da: {interaction.user.display_name}")
    await interaction.response.send_message(embed=e)

# ============================================================
# VERIFICA ROBLOX - EMERALD RP
# ============================================================
verifiche = {}

async def get_roblox_description(uid):
    async with aiohttp.ClientSession() as session:
        async with session.get(f"https://users.roblox.com/v1/users/{uid}") as r:
            data = await r.json()
            return data.get("description", "")

class CodiceView(discord.ui.View):
    def __init__(self, user_id, nome, uid, avatar, codice):
        super().__init__(timeout=600)
        self.user_id, self.nome, self.uid, self.avatar, self.codice = user_id, nome, uid, avatar, codice

    @discord.ui.button(label="✅ VERIFICA", style=discord.ButtonStyle.green)
    async def verifica_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            return await interaction.response.send_message("❌ Questa verifica non è tua!", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        descrizione = await get_roblox_description(self.uid)
        if self.codice not in descrizione:
            e = discord.Embed(title="❌ ERRORE - RIPROVA", description=f"Non ho trovato il codice nella description del tuo account Roblox.\n\nMetti esattamente questo codice:\n```\n{self.codice}\n```\nPoi clicca di nuovo **VERIFICA**.", color=0xFF0000)
            return await interaction.followup.send(embed=e, ephemeral=True)

        # VERIFICATO
        db = load_db()
        db[str(interaction.user.id)] = {"roblox": self.nome, "roblox_id": self.uid, "codice": self.codice}
        save_db(db)
        verifiche.pop(interaction.user.id, None)
        try:
            await interaction.user.edit(nick=self.nome)
        except:
            pass
        e = discord.Embed(title="✅ VERIFICATO!", description=f"**Verificato! Ora hai accesso a discord buon rp!**\n\n👤 Nome Roblox: **{self.nome}**", color=0x00FF00)
        if self.avatar: e.set_thumbnail(url=self.avatar)
        await interaction.followup.send(embed=e, ephemeral=True)

        # LOG
        cfg = get_cfg(interaction.guild.id, "verification")
        if cfg.get("log"):
            try:
                log = bot.get_channel(cfg["log"]) or await bot.fetch_channel(cfg["log"])
                el = discord.Embed(title="✅ NUOVO VERIFICATO - EMERALD RP", color=0x00FF00)
                if self.avatar: el.set_thumbnail(url=self.avatar)
                el.add_field(name="👤 Discord", value=f"{interaction.user.mention}\n`{interaction.user}`\nID: `{interaction.user.id}`", inline=False)
                el.add_field(name="🎮 Nome Roblox", value=f"**{self.nome}**\nID Roblox: `{self.uid}`", inline=False)
                el.add_field(name="🔑 Codice usato", value=f"`{self.codice}`", inline=False)
                el.set_footer(text=f"Verificato il {datetime.now(ITALIA).strftime('%d/%m/%Y %H:%M')}")
                await log.send(embed=el)
            except Exception as ex:
                print("ERRORE LOG VERIFICA:", repr(ex), flush=True)

    @discord.ui.button(label="❌ ANNULLA", style=discord.ButtonStyle.red)
    async def annulla_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            return await interaction.response.send_message("❌ Questa verifica non è tua!", ephemeral=True)
        verifiche.pop(interaction.user.id, None)
        await interaction.response.edit_message(content="❌ Verifica cancellata. Clicca di nuovo **ᴠᴇʀɪꜰɪᴄᴀᴛɪ** per riprovare.", embed=None, view=None)

class ConfermaView(discord.ui.View):
    def __init__(self, user_id, nome, uid, avatar):
        super().__init__(timeout=300)
        self.user_id, self.nome, self.uid, self.avatar = user_id, nome, uid, avatar

    @discord.ui.button(label="✅ Si, sono io", style=discord.ButtonStyle.green)
    async def si_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            return await interaction.response.send_message("❌ Questa verifica non è tua!", ephemeral=True)
        codice = f"CREA-{int.from_bytes(os.urandom(3), 'big') % 900000 + 100000}"
        verifiche[interaction.user.id] = codice
        e = discord.Embed(title="🔑 METTI UN CODICE", description=f"**1.** Copia questo codice:\n```\n{codice}\n```\n**2.** Vai su Roblox, apri il tuo profilo **{self.nome}**\n**3.** Metti il codice nella tua **description** e salva\n**4.** Torna qui e clicca **VERIFICA**\n\n⚠️ Se metti un codice a caso o non lo metti, ti darà errore.", color=0x00FF00)
        if self.avatar: e.set_thumbnail(url=self.avatar)
        await interaction.response.edit_message(embed=e, view=CodiceView(self.user_id, self.nome, self.uid, self.avatar, codice))

    @discord.ui.button(label="❌ No, non sono io", style=discord.ButtonStyle.red)
    async def no_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            return await interaction.response.send_message("❌ Questa verifica non è tua!", ephemeral=True)
        verifiche.pop(interaction.user.id, None)
        await interaction.response.edit_message(content="❌ Cancellato tutto. Clicca di nuovo **ᴠᴇʀɪꜰɪᴄᴀᴛɪ** e rimetti il nome giusto.", embed=None, view=None)

class VerificaModal(discord.ui.Modal, title="Verifica Roblox"):
    nome = discord.ui.TextInput(label="Metti solo il tuo nome Roblox", placeholder="Es. Gigitopo17", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        uid, avatar = await get_roblox_data(self.nome.value.strip())
        if not uid:
            return await interaction.followup.send(f"❌ Giocatore Roblox **{self.nome.value}** non trovato! Controlla il nome e riprova.", ephemeral=True)
        e = discord.Embed(title="❓ Sei tu questo giocatore?", description=f"🎮 **Nome Roblox:** {self.nome.value.strip()}\n🆔 **ID Roblox:** `{uid}`", color=0x00FF00)
        if avatar: e.set_image(url=avatar)
        await interaction.followup.send(embed=e, view=ConfermaView(interaction.user.id, self.nome.value.strip(), uid, avatar), ephemeral=True)

class VerificaView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="ᴠᴇʀɪꜰɪᴄᴀᴛɪ", style=discord.ButtonStyle.green, custom_id="verificati_btn")
    async def verificati_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(VerificaModal())

@bot.tree.command(name="pannello_verifica", description="Manda il pannello Verificati Emerald RP")
async def pannello_verifica(interaction: discord.Interaction):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Solo Amministratore!", ephemeral=True)
    e = discord.Embed(title="💚 EMERALD RP - VERIFICA", description="Benvenuto nel server **Emerald RP**!\n\nPer entrare in città devi prima verificarti con il tuo account Roblox.\n\n**Come funziona:**\n1️⃣ Clicca il bottone verde qui sotto\n2️⃣ Metti solo il tuo nome Roblox\n3️⃣ Controlla se sei tu\n4️⃣ Metti il codice nella description di Roblox\n5️⃣ Clicca VERIFICA e sei dentro!\n\n🎮 Buon RP a tutti i cittadini!", color=0x00FF00)
    e.set_footer(text="Emerald RP • Sistema di Verifica")
    await interaction.channel.send(embed=e, view=VerificaView())
    await interaction.response.send_message("✅ Pannello verifica mandato!", ephemeral=True)

@bot.tree.command(name="log_verification", description="Scegli il canale log delle verifiche")
async def log_verification(interaction: discord.Interaction, canale: discord.abc.GuildChannel):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Solo chi ha Amministratore può farlo!", ephemeral=True)
    set_cfg(interaction.guild.id, "verification", canale.id, canale.id)
    await interaction.response.send_message(f"✅ LOG VERIFICATION -> {canale.mention}\nLì vedrai chi si verifica, nome Roblox e tutto.", ephemeral=True)

bot.run(TOKEN)
