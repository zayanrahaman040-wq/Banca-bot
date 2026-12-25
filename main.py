# MATERA RP - PANNELLO BAN WARN - NOME ROBLOX
import discord
from discord.ext import commands
import aiohttp
import os

TOKEN = os.getenv("DISCORD_TOKEN")
FORUM_ID = 1581296123115737148

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

async def faccia_roblox(nome):
    try:
        async with aiohttp.ClientSession() as s:
            async with s.post("https://users.roblox.com/v1/usernames/users", json={"usernames":[nome],"excludeBannedUsers":False}) as r:
                d = await r.json()
                if not d.get("data"): return None
                uid = d["data"][0]["id"]
            async with s.get(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={uid}&size=420x420&format=Png&isCircular=false") as r2:
                d2 = await r2.json()
                return d2["data"][0]["imageUrl"]
    except:
        return None

class RevocaView(discord.ui.View):
    def __init__(self, tipo="ban"):
        super().__init__(timeout=None)
        self.tipo = tipo
        self.children[0].label = f"Revoca {tipo}"
    @discord.ui.button(label="Revoca", style=discord.ButtonStyle.green, custom_id="revoca_matera")
    async def revoca(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("🚫 Solo amministratore può revocare!", ephemeral=True)
        button.disabled = True
        button.label = f"✅ {self.tipo} revocato"
        await interaction.response.edit_message(view=self)
        await interaction.followup.send(f"✅ **{self.tipo} revocato** da {interaction.user.mention}")

class BanModal(discord.ui.Modal, title="🔨 BAN - Matera RP"):
    roblox = discord.ui.TextInput(label="Nome Roblox", placeholder="Es. Marco123", max_length=50)
    giorni = discord.ui.TextInput(label="Giorni ban o Perma", placeholder="Es. 7 giorni / Perma", max_length=50)
    specifico = discord.ui.TextInput(label="Motivo SPECIFICO", placeholder="Poche parole. Es. RDM", max_length=100)
    testuale = discord.ui.TextInput(label="Motivo TESTUALE", placeholder="Scrivi tutto lungo qui...", style=discord.TextStyle.paragraph, max_length=1000)
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        foto = await faccia_roblox(str(self.roblox))
        embed = discord.Embed(title="🔨 BAN - MATERA RP", description="Un utente è stato bannato dallo staff di Matera RP. Rispettate le regole per non fare la stessa fine!", colour=0xFF0000)
        embed.add_field(name="👤 Nome Roblox", value=str(self.roblox), inline=False)
        embed.add_field(name="⏰ Giorni ban / Perma", value=str(self.giorni), inline=False)
        embed.add_field(name="📌 Motivo SPECIFICO", value=str(self.specifico), inline=False)
        embed.add_field(name="📝 Motivo TESTUALE", value=str(self.testuale), inline=False)
        embed.set_footer(text=f"Staff: {interaction.user.name}", icon_url=interaction.user.display_avatar.url)
        if foto: embed.set_thumbnail(url=foto)
        forum = bot.get_channel(FORUM_ID)
        await forum.create_thread(name=f"🔨 BAN | {self.roblox} | {self.specifico}", embed=embed, view=RevocaView("ban"))
        await interaction.followup.send("Fatto! ✅ Ban mandato nel forum Discord!", ephemeral=True)

class WarnModal(discord.ui.Modal, title="⚠️ WARN - Matera RP"):
    roblox = discord.ui.TextInput(label="Nome Roblox", placeholder="Es. Marco123", max_length=50)
    numero = discord.ui.TextInput(label="Numero warn", placeholder="Es. 1 / 2 / 3", max_length=20)
    specifico = discord.ui.TextInput(label="Motivo SPECIFICO", placeholder="Poche parole. Es. Fail RP", max_length=100)
    testuale = discord.ui.TextInput(label="Motivo TESTUALE", placeholder="Scrivi tutto lungo qui...", style=discord.TextStyle.paragraph, max_length=1000)
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        foto = await faccia_roblox(str(self.roblox))
        embed = discord.Embed(title="⚠️ WARN - MATERA RP", description="Un utente ha ricevuto un warn dallo staff di Matera RP. Attenzione, ai prossimi warn scatta il ban!", colour=0xFFAA00)
        embed.add_field(name="👤 Nome Roblox", value=str(self.roblox), inline=False)
        embed.add_field(name="🔢 Numero warn", value=str(self.numero), inline=False)
        embed.add_field(name="📌 Motivo SPECIFICO", value=str(self.specifico), inline=False)
        embed.add_field(name="📝 Motivo TESTUALE", value=str(self.testuale), inline=False)
        embed.set_footer(text=f"Staff: {interaction.user.name}", icon_url=interaction.user.display_avatar.url)
        if foto: embed.set_thumbnail(url=foto)
        forum = bot.get_channel(FORUM_ID)
        await forum.create_thread(name=f"⚠️ WARN | {self.roblox} | {self.specifico}", embed=embed, view=RevocaView("warn"))
        await interaction.followup.send("Fatto! ✅ Warn mandato nel forum Discord!", ephemeral=True)

class PannelloView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="🔨 Ban", style=discord.ButtonStyle.red, custom_id="pannello_ban")
    async def ban_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.kick_members:
            return await interaction.response.send_message("🚫 Solo staff Matera RP!", ephemeral=True)
        await interaction.response.send_modal(BanModal())
    @discord.ui.button(label="⚠️ Warn", style=discord.ButtonStyle.blurple, custom_id="pannello_warn")
    async def warn_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.kick_members:
            return await interaction.response.send_message("🚫 Solo staff Matera RP!", ephemeral=True)
        await interaction.response.send_modal(WarnModal())

@bot.event
async def on_ready():
    bot.add_view(PannelloView())
    bot.add_view(RevocaView("ban"))
    await bot.tree.sync()
    print(f"✅ MATERA RP online come {bot.user}")

@bot.tree.command(name="pannello", description="Pannello staff Matera RP Ban e Warn")
async def pannello(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.kick_members:
        return await interaction.response.send_message("🚫 Solo staff Matera RP!", ephemeral=True)
    embed = discord.Embed(title="🛡️ PANNELLO STAFF - MATERA RP", description="Benvenuto nel pannello staff ufficiale di Matera RP.\n\nDa qui lo staff può registrare **Ban** e **Warn** in modo ordinato e professionale.\n\n🔨 **BAN**\nPremi il bottone rosso, scrivi **nome Roblox**, giorni di ban o perma, motivo specifico in poche parole e motivo testuale lungo e completo.\n\n⚠️ **WARN**\nPremi il bottone blu, scrivi **nome Roblox**, numero del warn, motivo specifico in poche parole e motivo testuale lungo e completo.\n\n📂 Tutto viene mandato automaticamente nel canale forum Discord ufficiale, con faccia Roblox dell'utente, tutti i motivi e il nome dello staff.\n\n✅ Solo un **amministratore** può premere Revoca ban o Revoca warn.", colour=0x2B2D31)
    embed.set_footer(text="Matera RP - Pannello Staff")
    await interaction.response.send_message(embed=embed, view=PannelloView())

bot.run(TOKEN)
