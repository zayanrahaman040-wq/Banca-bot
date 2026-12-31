# ============================================================
# EMILIA RP - 1/6 - BAN-WARN - LUNGO
# /ban-warn <log_warn> <log_ban> <pannello_ban_warn>
# ============================================================
import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import os, json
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

def set_cfg(guild_id, nome, log_warn_id, log_ban_id, pannello_id):
    d = carica()
    g = d.get(str(guild_id), {})
    g[nome] = {"log_warn": log_warn_id, "log_ban": log_ban_id, "pannello": pannello_id}
    d[str(guild_id)] = g
    salva(d)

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
        if not cfg.get("log_ban"): return await interaction.followup.send("❌ Prima fai /ban-warn!", ephemeral=True)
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
        forum=bot.get_channel(cfg["log_ban"]) or await bot.fetch_channel(cfg["log_ban"])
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
        if not cfg.get("log_warn"): return await interaction.followup.send("❌ Prima fai /ban-warn!", ephemeral=True)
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
        forum=bot.get_channel(cfg["log_warn"]) or await bot.fetch_channel(cfg["log_warn"])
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

@bot.tree.command(name="ban-warn", description="Ban-Warn: scegli LOG WARN, LOG BAN e PANNELLO")
@app_commands.describe(log_warn="Canale dove vanno i WARN", log_ban="Canale dove vanno i BAN", pannello_ban_warn="Canale dove va il pannello")
async def ban_warn(interaction: discord.Interaction, log_warn: discord.abc.GuildChannel, log_ban: discord.abc.GuildChannel, pannello_ban_warn: discord.abc.GuildChannel):
    if not can_use_app(interaction): return await interaction.response.send_message("❌ Non hai il permesso di utilizzare le app o Amministratore!", ephemeral=True)
    set_cfg(interaction.guild.id,"banwarn",log_warn.id,log_ban.id,pannello_ban_warn.id)
    e=discord.Embed(title="🛡️ Pannello Moderazione", description="Clicca un bottone per bannare o warnare un cittadino.", color=0x2b2d31)
    await pannello_ban_warn.send(embed=e, view=BanWarnView())
    await interaction.response.send_message(f"✅ BAN-WARN\n⚠️ LOG WARN -> {log_warn.mention}\n🔨 LOG BAN -> {log_ban.mention}\n🛡️ PANNELLO -> {pannello_ban_warn.mention}", ephemeral=True)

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

# =========================
# === VERIFICA CITTA ===
# =========================

verifica_sessioni = {}

# =========================
# === ROBLOX USER ===
# =========================

async def roblox_user(username):
    async with aiohttp.ClientSession() as s:
        async with s.post("https://users.roblox.com/v1/usernames/users", json={"usernames": [username], "excludeBannedUsers": True}) as r:
            data = await r.json()
        if not data.get("data"):
            return None
        user = data["data"][0]
        async with s.get(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user['id']}&size=420x420&format=Png&isCircular=false") as r:
            thumb = await r.json()
        user["avatar"] = thumb["data"][0]["imageUrl"] if thumb.get("data") else None
        return user

# =========================
# === MODAL CODICE ===
# =========================

class CodiceModal(discord.ui.Modal, title="ᴠᴇʀɪꜰɪᴄᴀ ᴄᴏᴅɪᴄᴇ"):
    codice = discord.ui.TextInput(label="ɪɴꜱᴇʀɪꜱᴄɪ ɪʟ ᴄᴏᴅɪᴄᴇ", placeholder="Esempio: CHDJCYO", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        dati = verifica_sessioni.get(interaction.user.id)
        if not dati:
            return await interaction.response.send_message("❌ ꜱᴇꜱꜱɪᴏɴᴇ ꜱᴄᴀᴅᴜᴛᴀ, ʀɪᴘʀᴏᴠᴀ.", ephemeral=True)
        if self.codice.value.strip().upper() != dati["codice"]:
            verifica_sessioni.pop(interaction.user.id, None)
            return await interaction.response.send_message("❌ ᴄᴏᴅɪᴄᴇ ꜱʙᴀɢʟɪᴀᴛᴏ. ᴛᴜᴛᴛᴏ ᴄᴀɴᴄᴇʟʟᴀᴛᴏ, ʀɪᴘʀᴏᴠᴀ ᴅᴀ ᴄᴀᴘᴏ.", ephemeral=True)
        verifica_sessioni.pop(interaction.user.id, None)
        try:
            await interaction.user.edit(nick=f"{dati['nome_rp']} | {dati['roblox']['name']}")
        except:
            pass
        ruolo = discord.utils.get(interaction.guild.roles, name="Verificato") or discord.utils.get(interaction.guild.roles, name="Cittadino")
        if ruolo:
            try:
                await interaction.user.add_roles(ruolo)
            except:
                pass
        embed = discord.Embed(title="✅ ᴠᴇʀɪꜰɪᴄᴀ ᴄᴏᴍᴘʟᴇᴛᴀᴛᴀ!", description="ᴏʀᴀ ʜᴀɪ ᴀᴄᴄᴇꜱꜱᴏ ᴀʟ ꜱᴇʀᴠᴇʀ!\n\n**ʙᴇɴᴠᴇɴᴜᴛᴏ ɪɴ ᴄɪᴛᴛÀ!**", color=0x2ecc71)
        if dati["roblox"].get("avatar"):
            embed.set_thumbnail(url=dati["roblox"]["avatar"])
        await interaction.response.send_message(embed=embed, ephemeral=True)

# =========================
# === VIEW CODICE ===
# =========================

class CodiceView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
    @discord.ui.button(label="ᴠᴇʀɪꜰɪᴄᴀ", emoji="✅", style=discord.ButtonStyle.success)
    async def verifica(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(CodiceModal())

# =========================
# === MODAL DATI RP ===
# =========================

class DatiRPModal(discord.ui.Modal, title="ᴅᴀᴛɪ ʀᴘ"):
    nome_rp = discord.ui.TextInput(label="ɴᴏᴍᴇ ᴇ ᴄᴏɢɴᴏᴍᴇ ʀᴘ", placeholder="Esempio: Mario Rossi", required=True)
    id_discord = discord.ui.TextInput(label="ɪᴅ ᴅɪꜱᴄᴏʀᴅ", placeholder="Esempio: 123456789012345678", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        dati = verifica_sessioni.get(interaction.user.id)
# =========================
# === VERIFICA CITTA ===
# =========================

verifica_sessioni = {}

# =========================
# === ROBLOX USER ===
# =========================

async def roblox_user(username):
    async with aiohttp.ClientSession() as s:
        async with s.post("https://users.roblox.com/v1/usernames/users", json={"usernames": [username], "excludeBannedUsers": True}) as r:
            data = await r.json()
        if not data.get("data"):
            return None
        user = data["data"][0]
        async with s.get(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user['id']}&size=420x420&format=Png&isCircular=false") as r:
            thumb = await r.json()
        user["avatar"] = thumb["data"][0]["imageUrl"] if thumb.get("data") else None
        return user

# =========================
# === MODAL CODICE ===
# =========================

class CodiceModal(discord.ui.Modal, title="ᴠᴇʀɪꜰɪᴄᴀ ᴄᴏᴅɪᴄᴇ"):
    codice = discord.ui.TextInput(label="ɪɴꜱᴇʀɪꜱᴄɪ ɪʟ ᴄᴏᴅɪᴄᴇ", placeholder="Esempio: CHDJCYO", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        dati = verifica_sessioni.get(interaction.user.id)
        if not dati:
            return await interaction.response.send_message("❌ ꜱᴇꜱꜱɪᴏɴᴇ ꜱᴄᴀᴅᴜᴛᴀ, ʀɪᴘʀᴏᴠᴀ.", ephemeral=True)
        if self.codice.value.strip().upper() != dati["codice"]:
            verifica_sessioni.pop(interaction.user.id, None)
            return await interaction.response.send_message("❌ ᴄᴏᴅɪᴄᴇ ꜱʙᴀɢʟɪᴀᴛᴏ. ᴛᴜᴛᴛᴏ ᴄᴀɴᴄᴇʟʟᴀᴛᴏ, ʀɪᴘʀᴏᴠᴀ ᴅᴀ ᴄᴀᴘᴏ.", ephemeral=True)
        verifica_sessioni.pop(interaction.user.id, None)
        try:
            await interaction.user.edit(nick=f"{dati['nome_rp']} | {dati['roblox']['name']}")
        except:
            pass
        ruolo = discord.utils.get(interaction.guild.roles, name="Verificato") or discord.utils.get(interaction.guild.roles, name="Cittadino")
        if ruolo:
            try:
                await interaction.user.add_roles(ruolo)
            except:
                pass
        embed = discord.Embed(title="✅ ᴠᴇʀɪꜰɪᴄᴀ ᴄᴏᴍᴘʟᴇᴛᴀᴛᴀ!", description="ᴏʀᴀ ʜᴀɪ ᴀᴄᴄᴇꜱꜱᴏ ᴀʟ ꜱᴇʀᴠᴇʀ!\n\n**ʙᴇɴᴠᴇɴᴜᴛᴏ ɪɴ ᴄɪᴛᴛÀ!**", color=0x2ecc71)
        if dati["roblox"].get("avatar"):
            embed.set_thumbnail(url=dati["roblox"]["avatar"])
        await interaction.response.send_message(embed=embed, ephemeral=True)

# =========================
# === VIEW CODICE ===
# =========================

class CodiceView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
    @discord.ui.button(label="ᴠᴇʀɪꜰɪᴄᴀ", emoji="✅", style=discord.ButtonStyle.success)
    async def verifica(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(CodiceModal())

# =========================
# === MODAL DATI RP ===
# =========================

class DatiRPModal(discord.ui.Modal, title="ᴅᴀᴛɪ ʀᴘ"):
    nome_rp = discord.ui.TextInput(label="ɴᴏᴍᴇ ᴇ ᴄᴏɢɴᴏᴍᴇ ʀᴘ", placeholder="Esempio: Mario Rossi", required=True)
    id_discord = discord.ui.TextInput(label="ɪᴅ ᴅɪꜱᴄᴏʀᴅ", placeholder="Esempio: 123456789012345678", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        dati = verifica_sessioni.get(interaction.user.id)
        if not dati:
            return await interaction.response.send_message("❌ ꜱᴇꜱꜱɪᴏɴᴇ ꜱᴄᴀᴅᴜᴛᴀ, ʀɪᴘʀᴏᴠᴀ.", ephemeral=True)
        dati["nome_rp"] = self.nome_rp.value.strip()
        dati["id_discord"] = self.id_discord.value.strip()
        dati["codice"] = "".join(random.choices(string.ascii_uppercase, k=7))
        embed = discord.Embed(title="📋 ᴅᴀᴛɪ ʀᴘ", description=f"**ɴᴏᴍᴇ ʀᴘ:** {dati['nome_rp']}\n**ɪᴅ ᴅɪꜱᴄᴏʀᴅ:** `{dati['id_discord']}`\n**ʀᴏʙʟᴏx:** {dati['roblox']['name']} (`{dati['roblox']['id']}`)\n\n🔑 **ɪʟ ᴛᴜᴏ ᴄᴏᴅɪᴄᴇ:**\n```{dati['codice']}```\nᴄᴏᴘɪᴀʟᴏ, ᴘᴏɪ ᴘʀᴇᴍɪ ɪʟ ʙᴏᴛᴛᴏɴᴇ ꜱᴏᴛᴛᴏ ᴇ ʀɪꜱᴄʀɪᴠɪʟᴏ.", color=0x3498db)
        if dati["roblox"].get("avatar"):
            embed.set_thumbnail(url=dati["roblox"]["avatar"])
        await interaction.response.send_message(embed=embed, view=CodiceView(), ephemeral=True)

# =========================
# === VIEW CONFERMA ===
# =========================

class ConfermaView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
    @discord.ui.button(label="ꜱÌ, ꜱᴏɴᴏ ɪᴏ", emoji="✅", style=discord.ButtonStyle.success)
    async def si(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(DatiRPModal())
    @discord.ui.button(label="ɴᴏ, ɴᴏɴ ꜱᴏɴᴏ ɪᴏ", emoji="❌", style=discord.ButtonStyle.danger)
    async def no(self, interaction: discord.Interaction, button: discord.ui.Button):
        verifica_sessioni.pop(interaction.user.id, None)
        await interaction.response.edit_message(content="❌ ᴛᴜᴛᴛᴏ ᴄᴀɴᴄᴇʟʟᴀᴛᴏ. ᴘʀᴇᴍɪ ᴅɪ ɴᴜᴏᴠᴏ **ᴠᴇʀɪꜰɪᴄᴀ** ᴘᴇʀ ʀɪᴘʀᴏᴠᴀʀᴇ.", embed=None, view=None)

# =========================
# === MODAL ROBLOX ===
# =========================

class RobloxModal(discord.ui.Modal, title="ᴠᴇʀɪꜰɪᴄᴀ ʀᴏʙʟᴏx"):
    username = discord.ui.TextInput(label="ɴᴏᴍᴇ ᴇꜱᴀᴛᴛᴏ ʀᴏʙʟᴏx", placeholder="Esempio: Builderman", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        user = await roblox_user(self.username.value.strip())
        if not user:
            return await interaction.followup.send("❌ ᴀᴄᴄᴏᴜɴᴛ ʀᴏʙʟᴏx ɴᴏɴ ᴛʀᴏᴠᴀᴛᴏ. ᴄᴏɴᴛʀᴏʟʟᴀ ɪʟ ɴᴏᴍᴇ ᴇ ʀɪᴘʀᴏᴠᴀ.", ephemeral=True)
        verifica_sessioni[interaction.user.id] = {"roblox": user}
        embed = discord.Embed(title="👤 È ǫᴜᴇꜱᴛᴏ ɪʟ ᴛᴜᴏ ᴀᴄᴄᴏᴜɴᴛ?", description=f"**ɴᴏᴍᴇ ʀᴏʙʟᴏx:** {user['name']}\n**ᴅɪꜱᴘʟᴀʏ ɴᴀᴍᴇ:** {user.get('displayName', user['name'])}\n**ɪᴅ ʀᴏʙʟᴏx:** `{user['id']}`", color=0xe74c3c)
        if user.get("avatar"):
            embed.set_thumbnail(url=user["avatar"])
        await interaction.followup.send(embed=embed, view=ConfermaView(), ephemeral=True)

# =========================
# === VERIFICA CITTA ===
# =========================

verifica_sessioni = {}

# =========================
# === ROBLOX USER ===
# =========================

async def roblox_user(username):
    async with aiohttp.ClientSession() as s:
        async with s.post("https://users.roblox.com/v1/usernames/users", json={"usernames": [username], "excludeBannedUsers": True}) as r:
            data = await r.json()
        if not data.get("data"):
            return None
        user = data["data"][0]
        async with s.get(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user['id']}&size=420x420&format=Png&isCircular=false") as r:
            thumb = await r.json()
        user["avatar"] = thumb["data"][0]["imageUrl"] if thumb.get("data") else None
        return user

# =========================
# === MODAL CODICE ===
# =========================

class CodiceModal(discord.ui.Modal, title="ᴠᴇʀɪꜰɪᴄᴀ ᴄᴏᴅɪᴄᴇ"):
    codice = discord.ui.TextInput(label="ɪɴꜱᴇʀɪꜱᴄɪ ɪʟ ᴄᴏᴅɪᴄᴇ", placeholder="Esempio: CHDJCYO", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        dati = verifica_sessioni.get(interaction.user.id)
        if not dati:
            return await interaction.response.send_message("❌ ꜱᴇꜱꜱɪᴏɴᴇ ꜱᴄᴀᴅᴜᴛᴀ, ʀɪᴘʀᴏᴠᴀ.", ephemeral=True)
        if self.codice.value.strip().upper() != dati["codice"]:
            verifica_sessioni.pop(interaction.user.id, None)
            return await interaction.response.send_message("❌ ᴄᴏᴅɪᴄᴇ ꜱʙᴀɢʟɪᴀᴛᴏ. ᴛᴜᴛᴛᴏ ᴄᴀɴᴄᴇʟʟᴀᴛᴏ, ʀɪᴘʀᴏᴠᴀ ᴅᴀ ᴄᴀᴘᴏ.", ephemeral=True)
        verifica_sessioni.pop(interaction.user.id, None)
        try:
            await interaction.user.edit(nick=f"{dati['nome_rp']} | {dati['roblox']['name']}")
        except:
            pass
        ruolo = discord.utils.get(interaction.guild.roles, name="Verificato") or discord.utils.get(interaction.guild.roles, name="Cittadino")
        if ruolo:
            try:
                await interaction.user.add_roles(ruolo)
            except:
                pass
        embed = discord.Embed(title="✅ ᴠᴇʀɪꜰɪᴄᴀ ᴄᴏᴍᴘʟᴇᴛᴀᴛᴀ!", description="ᴏʀᴀ ʜᴀɪ ᴀᴄᴄᴇꜱꜱᴏ ᴀʟ ꜱᴇʀᴠᴇʀ!\n\n**ʙᴇɴᴠᴇɴᴜᴛᴏ ɪɴ ᴄɪᴛᴛÀ!**", color=0x2ecc71)
        if dati["roblox"].get("avatar"):
            embed.set_thumbnail(url=dati["roblox"]["avatar"])
        await interaction.response.send_message(embed=embed, ephemeral=True)

# =========================
# === VIEW CODICE ===
# =========================

class CodiceView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
    @discord.ui.button(label="ᴠᴇʀɪꜰɪᴄᴀ", emoji="✅", style=discord.ButtonStyle.success)
    async def verifica(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(CodiceModal())

# =========================
# === MODAL DATI RP ===
# =========================

class DatiRPModal(discord.ui.Modal, title="ᴅᴀᴛɪ ʀᴘ"):
    nome_rp = discord.ui.TextInput(label="ɴᴏᴍᴇ ᴇ ᴄᴏɢɴᴏᴍᴇ ʀᴘ", placeholder="Esempio: Mario Rossi", required=True)
    id_discord = discord.ui.TextInput(label="ɪᴅ ᴅɪꜱᴄᴏʀᴅ", placeholder="Esempio: 123456789012345678", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        dati = verifica_sessioni.get(interaction.user.id)
        if not dati:
            return await interaction.response.send_message("❌ ꜱᴇꜱꜱɪᴏɴᴇ ꜱᴄᴀᴅᴜᴛᴀ, ʀɪᴘʀᴏᴠᴀ.", ephemeral=True)
        dati["nome_rp"] = self.nome_rp.value.strip()
        dati["id_discord"] = self.id_discord.value.strip()
        dati["codice"] = "".join(chr(65 + int(c)) for c in str(interaction.id)[-7:])
        embed = discord.Embed(title="📋 ᴅᴀᴛɪ ʀᴘ", description=f"**ɴᴏᴍᴇ ʀᴘ:** {dati['nome_rp']}\n**ɪᴅ ᴅɪꜱᴄᴏʀᴅ:** `{dati['id_discord']}`\n**ʀᴏʙʟᴏx:** {dati['roblox']['name']} (`{dati['roblox']['id']}`)\n\n🔑 **ɪʟ ᴛᴜᴏ ᴄᴏᴅɪᴄᴇ:**\n```{dati['codice']}```\nᴄᴏᴘɪᴀʟᴏ, ᴘᴏɪ ᴘʀᴇᴍɪ ɪʟ ʙᴏᴛᴛᴏɴᴇ ꜱᴏᴛᴛᴏ ᴇ ʀɪꜱᴄʀɪᴠɪʟᴏ.", color=0x3498db)
        if dati["roblox"].get("avatar"):
            embed.set_thumbnail(url=dati["roblox"]["avatar"])
        await interaction.response.send_message(embed=embed, view=CodiceView(), ephemeral=True)

# =========================
# === VIEW CONFERMA ===
# =========================

class ConfermaView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
    @discord.ui.button(label="ꜱÌ, ꜱᴏɴᴏ ɪᴏ", emoji="✅", style=discord.ButtonStyle.success)
    async def si(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(DatiRPModal())
    @discord.ui.button(label="ɴᴏ, ɴᴏɴ ꜱᴏɴᴏ ɪᴏ", emoji="❌", style=discord.ButtonStyle.danger)
    async def no(self, interaction: discord.Interaction, button: discord.ui.Button):
        verifica_sessioni.pop(interaction.user.id, None)
        await interaction.response.edit_message(content="❌ ᴛᴜᴛᴛᴏ ᴄᴀɴᴄᴇʟʟᴀᴛᴏ. ᴘʀᴇᴍɪ ᴅɪ ɴᴜᴏᴠᴏ **ᴠᴇʀɪꜰɪᴄᴀ** ᴘᴇʀ ʀɪᴘʀᴏᴠᴀʀᴇ.", embed=None, view=None)

# =========================
# === MODAL ROBLOX ===
# =========================

class RobloxModal(discord.ui.Modal, title="ᴠᴇʀɪꜰɪᴄᴀ ʀᴏʙʟᴏx"):
    username = discord.ui.TextInput(label="ɴᴏᴍᴇ ᴇꜱᴀᴛᴛᴏ ʀᴏʙʟᴏx", placeholder="Esempio: Builderman", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        user = await roblox_user(self.username.value.strip())
        if not user:
            return await interaction.followup.send("❌ ᴀᴄᴄᴏᴜɴᴛ ʀᴏʙʟᴏx ɴᴏɴ ᴛʀᴏᴠᴀᴛᴏ. ᴄᴏɴᴛʀᴏʟʟᴀ ɪʟ ɴᴏᴍᴇ ᴇ ʀɪᴘʀᴏᴠᴀ.", ephemeral=True)
        verifica_sessioni[interaction.user.id] = {"roblox": user}
        embed = discord.Embed(title="👤 È ǫᴜᴇꜱᴛᴏ ɪʟ ᴛᴜᴏ ᴀᴄᴄᴏᴜɴᴛ?", description=f"**ɴᴏᴍᴇ ʀᴏʙʟᴏx:** {user['name']}\n**ᴅɪꜱᴘʟᴀʏ ɴᴀᴍᴇ:** {user.get('displayName', user['name'])}\n**ɪᴅ ʀᴏʙʟᴏx:** `{user['id']}`", color=0xe74c3c)
        if user.get("avatar"):
            embed.set_thumbnail(url=user["avatar"])
        await interaction.followup.send(embed=embed, view=ConfermaView(), ephemeral=True)

# =========================
# === VIEW VERIFICA ===
# =========================

class VerificaView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="ᴠᴇʀɪꜰɪᴄᴀ", emoji="✅", style=discord.ButtonStyle.success, custom_id="verifica_citta")
    async def verifica(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(RobloxModal())

# =========================
# === COMANDO /SETUPVERIFICA ===
# =========================

@bot.tree.command(name="setupverifica", description="ᴍᴀɴᴅᴀ ʟ'ᴇᴍʙᴇᴅ ᴠᴇʀɪꜰɪᴄᴀ ᴄɪᴛᴛÀ")
@discord.app_commands.checks.has_permissions(administrator=True)
async def setupverifica(interaction: discord.Interaction):
    embed = discord.Embed(title="🏙️ ᴠᴇʀɪꜰɪᴄᴀ • ᴄɪᴛᴛÀ", description="ᴘʀᴇᴍɪ ɪʟ ʙᴏᴛᴛᴏɴᴇ ꜱᴏᴛᴛᴏ ᴘᴇʀ ᴠᴇʀɪꜰɪᴄᴀʀᴛɪ.\n\n**1.** ɪɴꜱᴇʀɪꜱᴄɪ ɪʟ ᴛᴜᴏ ɴᴏᴍᴇ ᴇꜱᴀᴛᴛᴏ ʀᴏʙʟᴏx\n**2.** ᴄᴏɴꜰᴇʀᴍᴀ ᴄʜᴇ ꜱᴇɪ ᴛᴜ\n**3.** ɪɴꜱᴇʀɪꜱᴄɪ ɴᴏᴍᴇ ᴇ ᴄᴏɢɴᴏᴍᴇ ʀᴘ\n**4.** ɪɴꜱᴇʀɪꜱᴄɪ ɪʟ ᴄᴏᴅɪᴄᴇ ᴄʜᴇ ᴛɪ ᴅÀ ɪʟ ʙᴏᴛ", color=0x2ecc71)
    embed.set_footer(text="ᴄɪᴛᴛÀ • ᴠᴇʀɪꜰɪᴄᴀ")
    await interaction.channel.send(embed=embed, view=VerificaView())
    await interaction.response.send_message("✅ ᴇᴍʙᴇᴅ ᴠᴇʀɪꜰɪᴄᴀ ᴍᴀɴᴅᴀᴛᴏ!", ephemeral=True)

# ===== PADOVA RP SSU =====

@bot.tree.command(name="ssu", description="Annuncia la sessione online")
async def ssu(interaction: discord.Interaction, giocatori: int = 50, codice: str = "vr2r2ann"):
    embed = discord.Embed(
        description=(
            "<:Notification_On:1586778427422281809> **Padova RP | Sessione Online (SSU)**\n"
            "<:Stats:1586778430014488816> **Stato attuale:** *Online*\n"
            f"<:game:1586543875936493789> **Giocatori attuali:** `{giocatori}`\n"
            f"<a:lockk:1586778433218813993> **Codice di accesso:** `{codice}`\n\n"
            "<a:razzo:1586778436293230776> **Buon divertimento e buon RolePlay a tutti!**\n"
            "**ⓘ | COME ENTRARE?**\n\n"
            "<a:ticket12:1586778439107739910> *Apri un ticket per ricevere assistenza dal nostro Staff oppure [**clicca qui per entrare**](https://www.roblox.com/share?v=v2&code=5ihdm3h6hdpx7g).*\n"
            "<a:Rules:1586778445038231733> *Ricorda di rispettare il [**Regolamento di Padova RP**](https://discord.com/channels/1360653631874928891/1360711368826683506) per evitare sanzioni.*"
        ),
        color=discord.Color.green()
    )

    embed.set_image(url="https://cdn.discordapp.com/attachments/1424888816535343145/1587804166867390556/padova_server_online.gif?ex=6b36455d&is=6b34f3dd&hm=511e87be29854bd9e491f0bf2ac35f79fedf8def29347e3e87049775565cb444&.gif")

    await interaction.response.send_message(embed=embed)

# ==================================================
# CONFIG
# ==================================================
CODICE_SERVER = "sc1i0prx"
CANALE_NOTIFICHE_ID = 1588075060420415568
RUOLO_STAFF_ID = 1578394340697313310

IMG_SSU = "https://cdn.discordapp.com/attachments/1577795554329501726/1588079636116537436/4605ebf4-fef8-481f-a901-ffe7ad806ecc.gif?ex=6b3745ea&is=6b35f46a&hm=31077ae194b9b11c32a86f888461f6619aa32ed15d9633602cb41ad301b31a62&"
IMG_SSD = "https://cdn.discordapp.com/attachments/1577795554329501726/1588080973143212187/aebbe0c3-6dd0-4cf1-a94f-cece86d076e4.gif?ex=6b374729&is=6b35f5a9&hm=9c5a4cc0f1235c595569ba27af4b8a15a9cbdb78140273ab83ff00a106404f1a&"

# ==================================================
# MODAL RICHIESTA STAFF
# ==================================================
class StaffModal(discord.ui.Modal, title="Richiesta Staff"):
    motivazione = discord.ui.TextInput(
        label="Motivazione",
        placeholder="Scrivi perché vuoi lo staff in game...",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=1000
    )

    async def on_submit(self, interaction: discord.Interaction):
        canale = interaction.client.get_channel(CANALE_NOTIFICHE_ID)
        if canale is None:
            canale = await interaction.client.fetch_channel(CANALE_NOTIFICHE_ID)

        embed = discord.Embed(
            title="Richiesta Staff in Game",
            description=f"{interaction.user.mention} **{interaction.user.name}** richiede lo staff in game!\n\n**Motivazione:**\n{self.motivazione.value}",
            color=discord.Color.gold()
        )
        embed.set_thumbnail(url=interaction.user.display_avatar.url)

        await canale.send(content=f"<@&{RUOLO_STAFF_ID}>", embed=embed)
        await interaction.response.send_message("✅ Richiesta staff inviata con successo!", ephemeral=True)

# ==================================================
# VIEW SSU - BOTTONI CODICE + RICHIESTA STAFF
# ==================================================
class SSUView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Codice", style=discord.ButtonStyle.blurple, emoji="📋", custom_id="ssu_codice")
    async def codice(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"**Codice Server:** `{CODICE_SERVER}`", ephemeral=True)

    @discord.ui.button(label="Richiesta Staff", style=discord.ButtonStyle.green, emoji="🛡️", custom_id="ssu_staff")
    async def richiesta_staff(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(StaffModal())

# ==================================================
# VIEW SSD - BOTTONE RICHIEDI APERTURA
# ==================================================
class SSDView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="RICHIEDI APERTURA", style=discord.ButtonStyle.green, emoji="🟢", custom_id="ssd_apertura")
    async def richiedi_apertura(self, interaction: discord.Interaction, button: discord.ui.Button):
        canale = interaction.client.get_channel(CANALE_NOTIFICHE_ID)
        if canale is None:
            canale = await interaction.client.fetch_channel(CANALE_NOTIFICHE_ID)

        embed = discord.Embed(
            title="Richiesta Apertura Server",
            description=f"{interaction.user.mention} richiede apertura del server",
            color=discord.Color.green()
        )
        embed.set_thumbnail(url=interaction.user.display_avatar.url)

        await canale.send(content=f"<@&{RUOLO_STAFF_ID}>", embed=embed)
        await interaction.response.send_message("✅ Richiesta apertura inviata allo staff!", ephemeral=True)

# ==================================================
# COMANDO /SSU
# ==================================================
@bot.tree.command(name="ssu", description="Apri la sessione Emilia Roleplay")
async def ssu(interaction: discord.Interaction):
    embed_img = discord.Embed(color=discord.Color.green())
    embed_img.set_image(url=IMG_SSU)

    embed = discord.Embed(
        title="Emilia Roleplay 🎁❤️",
        description=(
            "<:Simbolo_Staff:1580569596317147186> ***Giocatori***: N/A\n\n"
            "<:Discord:1585964175472074795> ***Codice***: `sc1i0prx`\n\n"
            "<:Staff1:1581277719180607559> ***Status***: Online Con successo\n\n"
            "<a:SE_roles:1573040449940361234> ***Nota***: La Sessione e online potrete entrare tranquillamente, Entrate numerosi in game\n\n"
            "***Ping***: @everyone"
        ),
        color=discord.Color.green()
    )

    await interaction.response.send_message(
        content="@everyone",
        embeds=[embed_img, embed],
        view=SSUView(),
        allowed_mentions=discord.AllowedMentions(everyone=True)
    )

# ==================================================
# COMANDO /SSD
# ==================================================
@bot.tree.command(name="ssd", description="Chiudi la sessione Emilia Roleplay")
async def ssd(interaction: discord.Interaction):
    embed_img = discord.Embed(color=discord.Color.red())
    embed_img.set_image(url=IMG_SSD)

    embed = discord.Embed(
        title="Emilia Roleplay 🎁❤️",
        description=(
            "<:Simbolo_Staff:1580569596317147186> ***Giocatori***: Chiuso\n\n"
            "<:Discord:1585964175472074795> ***Codice***: `sc1i0prx`\n\n"
            "<:Staff1:1581277719180607559> ***Status***: Offline Con successo\n\n"
            "<a:SE_roles:1573040449940361234> ***Nota***: La Sessione e offline riposatevi e aspettate apertura dallo staff di Emilia RP\n\n"
            "***Ping***: @everyone"
        ),
        color=discord.Color.red()
    )

    await interaction.response.send_message(
        content="@everyone",
        embeds=[embed_img, embed],
        view=SSDView(),
        allowed_mentions=discord.AllowedMentions(everyone=True)
    )
# ==================================================
# FINE
# ==================================================
    
bot.run(TOKEN)
