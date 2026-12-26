import os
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

# ---------- SSU: bottoni ----------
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

class SanzioneModal(discord.ui.Modal):
    nome = discord.ui.TextInput(label="Nome Roblox", required=True)
    numero = discord.ui.TextInput(label="Numero warn - ban", required=True)
    motivo = discord.ui.TextInput(label="Motivo", style=discord.TextStyle.paragraph, required=True)
    motivo_ufficiale = discord.ui.TextInput(label="Motivo ufficiale", style=discord.TextStyle.paragraph, required=True)

    def __init__(self, tipo):
        super().__init__(title=f"{tipo} - Sanzione")
        self.tipo = tipo

    async def on_submit(self, interaction: discord.Interaction):
        is_ban = self.tipo == "BAN"
        embed = discord.Embed(
            title=f"{'🔨 BAN' if is_ban else '⚠️ WARN'} - {self.nome.value}",
            color=discord.Color.red() if is_ban else discord.Color.orange()
        )
        embed.add_field(name="Nome Roblox", value=self.nome.value, inline=False)
        embed.add_field(name=f"Numero {self.tipo.lower()}", value=self.numero.value, inline=False)
        embed.add_field(name="Motivo", value=self.motivo.value, inline=False)
        embed.add_field(name="Motivo ufficiale", value=self.motivo_ufficiale.value, inline=False)
        embed.add_field(name="Firma", value=f"{interaction.user.mention} (`{interaction.user}`)", inline=False)
        embed.set_footer(text=f"Registrato da {interaction.user}")

        canale = bot.get_channel(CANALE_FORUM_SANZIONI)
        view = RevocaBanView(self.nome.value) if is_ban else None

        if isinstance(canale, discord.ForumChannel):
            await canale.create_thread(
                name=f"{self.tipo} - {self.nome.value} - #{self.numero.value}",
                embed=embed,
                view=view
            )
        elif canale:
            await canale.send(embed=embed, view=view)

        await interaction.response.send_message(f"✅ {self.tipo} registrato per **{self.nome.value}**", ephemeral=True)

class BanWarnView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Ban", style=discord.ButtonStyle.red, emoji="🔨", custom_id="btn_ban")
    async def ban(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(SanzioneModal("BAN"))

    @discord.ui.button(label="Warn", style=discord.ButtonStyle.grey, emoji="⚠️", custom_id="btn_warn")
    async def warn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(SanzioneModal("WARN"))

# ---------- COMANDI ----------
@bot.tree.command(name="ssu", description="Sessione online")
@app_commands.checks.has_permissions(manage_messages=True)
async def ssu(interaction: discord.Interaction):
    embed = discord.Embed(
        description=(
            "<a:SE_roles:1573040449940361234> ***SSU*** <a:SE_roles:1573040449940361234>\n"
            "***La Sessione e online! <a:status_online:1548427964637515857>\n"
            "Entrate game su! Per un roleplay migliore!***"
        ),
        color=discord.Color.green()
    )
    embed.set_image(url=IMG_SSU)
    await interaction.response.send_message(embed=embed, view=SSUView())

@bot.tree.command(name="ssd", description="Sessione offline")
@app_commands.checks.has_permissions(manage_messages=True)
async def ssd(interaction: discord.Interaction):
    embed = discord.Embed(
        description=(
            "<a:SE_roles:1573040449940361234> ***SSD*** <a:SE_roles:1573040449940361234>\n"
            "***La Sessione e offline!\n"
            "Per favore riposatevi e ci vedremo alla prossima apertura!***"
        ),
        color=discord.Color.red()
    )
    embed.set_image(url=IMG_SSD)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="banwarn", description="Pannello sanzioni solo moderatori")
@app_commands.checks.has_permissions(moderate_members=True)
async def banwarn(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🔨 Sistema Sanzioni",
        description="**Solo moderatori**\nPremi **Ban** o **Warn** e compila:\n• Nome Roblox\n• Numero warn - ban\n• Motivo\n• Motivo ufficiale",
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

bot.run(TOKEN)
