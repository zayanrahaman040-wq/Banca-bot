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

bot.run(TOKEN)
