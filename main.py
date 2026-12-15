import discord
from discord.ext import commands
import os
import random

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", "1582388669204009013"))
CANALE_STAFF_ID = int(os.getenv("CANALE_STAFF", "1582391033973448714"))

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

banche = {}  # user_id -> {nome, cognome, soldi, carta, cvv, scadenza}
richieste = {}  # user_id -> {nome, cognome, perche, firma}

# ========== FORM / MODAL CREA CARTA ==========
class CreaCartaModal(discord.ui.Modal, title="💳 Crea la tua Banca-Carta"):
    nome_rp = discord.ui.TextInput(label="Nome RP", placeholder="Es: Marco", required=True, max_length=20)
    cognome_rp = discord.ui.TextInput(label="Cognome RP", placeholder="Es: Rossi", required=True, max_length=20)
    perche = discord.ui.TextInput(label="Perché la vuoi?", placeholder="Es: Per il mio lavoro RP", required=True, style=discord.TextStyle.paragraph, max_length=200)
    firma = discord.ui.TextInput(label="Firma: Nome Cognome RP", placeholder="Es: Marco Rossi", required=True, max_length=40)

    async def on_submit(self, interaction: discord.Interaction):
        user_id = interaction.user.id
        richieste[user_id] = {
            "nome": self.nome_rp.value,
            "cognome": self.cognome_rp.value,
            "perche": self.perche.value,
            "firma": self.firma.value
        }

        # LOG EMBED PER LO STAFF
        embed_log = discord.Embed(
            title="📩 Nuova Richiesta Carta Banca",
            description=f"Nuova richiesta da {interaction.user.mention}",
            color=discord.Color.orange()
        )
        embed_log.add_field(name="👤 Nome RP", value=self.nome_rp.value, inline=True)
        embed_log.add_field(name="👤 Cognome RP", value=self.cognome_rp.value, inline=True)
        embed_log.add_field(name="❓ Perché la vuole?", value=self.perche.value, inline=False)
        embed_log.add_field(name="✍️ Firma", value=self.firma.value, inline=False)
        embed_log.add_field(name="🆔 Utente", value=f"{interaction.user} ({user_id})", inline=False)
        embed_log.set_thumbnail(url=interaction.user.display_avatar.url)

        canale = bot.get_channel(CANALE_STAFF_ID)
        if canale:
            await canale.send(embed=embed_log, view=StaffView(user_id))

        # DM DI CONFERMA ALL'UTENTE
        try:
            await interaction.user.send("✅ **Hai inviato la richiesta carta!**\nAspetta che lo staff ti accetta o rifiuta, ti arriva tutto in DM qui. 📩")
        except:
            pass

        await interaction.response.send_message("✅ Richiesta inviata allo staff! Ti ho mandato anche un DM di conferma. 📩", ephemeral=True)

# ========== BOTTONI STAFF ACCETTA / RIFIUTA ==========
class StaffView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=None)
        self.user_id = user_id

    @discord.ui.button(label="✅ Accetta", style=discord.ButtonStyle.success)
    async def accetta(self, interaction: discord.Interaction, button: discord.ui.Button):
        user_id = self.user_id
        dati = richieste.get(user_id)
        if not dati:
            await interaction.response.send_message("Richiesta scaduta", ephemeral=True)
            return

        # GENERA CARTA FINTA RP
        carta = "-".join([str(random.randint(1000, 9999)) for _ in range(5)])
        cvv = str(random.randint(1000000000, 9999999999))  # 10 cifre
        scadenza = f"{random.randint(1,12):02d}/{random.randint(28,32)}"

        banche[user_id] = {
            "nome": dati["nome"], "cognome": dati["cognome"],
            "soldi": 1000, "carta": carta, "cvv": cvv, "scadenza": scadenza
        }

        utente = await bot.fetch_user(user_id)
        try:
            embed_dm = discord.Embed(title="🎉 CARTA ACCETTATA! EMILIA RP", color=discord.Color.green())
            embed_dm.add_field(name="💳 Codice Carta", value=f"`{carta}`", inline=False)
            embed_dm.add_field(name="🔐 Codice SICUREZZA", value=f"`{cvv}`", inline=False)
            embed_dm.add_field(name="📅 Data Fine", value=f"`{scadenza}`", inline=False)
            embed_dm.add_field(name="💰 Conto Bancario", value="**1000€** (bonus prima volta)", inline=False)
            embed_dm.add_field(name="✍️ Firma", value=dati["firma"], inline=False)
            embed_dm.set_footer(text="⚠️ Questa è una carta RP, NON è vera!")
            await utente.send(embed=embed_dm)
        except:
            pass

        await interaction.response.edit_message(content=f"✅ Accettata carta per <@{user_id}> da {interaction.user.mention}", embed=None, view=None)
        if user_id in richieste:
            del richieste[user_id]

    @discord.ui.button(label="❌ Rifiuta", style=discord.ButtonStyle.danger)
    async def rifiuta(self, interaction: discord.Interaction, button: discord.ui.Button):
        user_id = self.user_id
        utente = await bot.fetch_user(user_id)
        try:
            await utente.send("❌ **La tua richiesta carta Emilia RP è stata rifiutata dallo staff.**\nPuoi riprovare più tardi.")
        except:
            pass
        await interaction.response.edit_message(content=f"❌ Rifiutata carta per <@{user_id}> da {interaction.user.mention}", embed=None, view=None)
        if user_id in richieste:
            del richieste[user_id]

# ========== SELECT MENU ==========
class BancaSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Vedi soldi nel tuo conto bancario", value="vedi", emoji="💰"),
            discord.SelectOption(label="Trasferisci soldi Nella tua banca", value="trasferisci", emoji="💸"),
            discord.SelectOption(label="Crea la tua banca-carta", value="crea", emoji="💳"),
        ]
        super().__init__(placeholder="Scegli un'opzione...", options=options)

    async def callback(self, interaction: discord.Interaction):
        user_id = interaction.user.id
        banca = banche.get(user_id)

        if self.values[0] == "vedi":
            if not banca:
                await interaction.response.send_message("❌ Non hai ancora una carta! Prima crea la tua banca-carta.", ephemeral=True)
                return
            await interaction.response.send_message(f"💰 **Il tuo conto:**\nNome: {banca['nome']} {banca['cognome']}\nSoldi: **{banca['soldi']}€**\nCarta: `{banca['carta']}`", ephemeral=True)

        elif self.values[0] == "trasferisci":
            if not banca:
                await interaction.response.send_message("❌ Prima crea la carta!", ephemeral=True)
                return
            await interaction.response.send_message("💸 Per mettere soldi nella tua banca, chiedi allo staff di usare `/trasferisci-soldi`.\nLo staff ti metterà i soldi e ti arriva un DM.", ephemeral=True)

        elif self.values[0] == "crea":
            if banca:
                await interaction.response.send_message("✅ Hai già la carta!", ephemeral=True)
                return
            await interaction.response.send_modal(CreaCartaModal())

class BancaView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(BancaSelect())

# ========== BOT PRONTO ==========
@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    try:
        guild = discord.Object(id=GUILD_ID)
        bot.tree.copy_global_to(guild=guild)
        await bot.tree.sync(guild=guild)
        print("Comandi sincronizzati!")
    except Exception as e:
        print(f"Errore sync: {e}")
        print("Il bot non è nel server o mancano i permessi!")

# ========== COMANDO /pannello-banca ==========
@bot.tree.command(name="pannello-banca", description="Apri il pannello della banca Emilia RP")
async def pannello_banca(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🏦 EMILIA RP - BANCA",
        description=(
            "**Benvenuto nella Banca Ufficiale di Emilia RP!**\n\n"
            "Qui puoi gestire tutti i tuoi soldi RP in totale sicurezza.\n\n"
            "**💰 Vedi soldi**\nControlla quanti soldi hai nel tuo conto bancario.\n\n"
            "**💸 Trasferisci soldi**\nMetti i tuoi soldi nella tua banca.\n\n"
            "**💳 Crea la tua banca-carta**\nCompila il form, lo staff lo controlla e se ti accetta ti arriva la tua carta personale con 1000€ di bonus!\n\n"
            "👇 **Scegli un'opzione qui sotto** 👇"
        ),
        color=discord.Color.gold()
    )
    embed.set_footer(text="Emilia RP • Banca Ufficiale • Carta RP non reale")

    # PROVA A MANDARE IN DM
    try:
        await interaction.user.send(embed=embed, view=BancaView())
        await interaction.response.send_message("✅ Controlla i tuoi **DM**! Ti ho mandato il pannello della banca! 📩", ephemeral=True)
    except:
        # Se ha i DM chiusi
        await interaction.response.send_message("⚠️ Hai i DM chiusi! Apri i DM e riprova, oppure uso questo:", embed=embed, view=BancaView(), ephemeral=True)

# ========== COMANDO STAFF /trasferisci-soldi ==========
@bot.tree.command(name="trasferisci-soldi", description="[SOLO STAFF] Dai soldi a un utente")
async def trasferisci_soldi(interaction: discord.Interaction, utente: discord.User, soldi: int):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Solo staff!", ephemeral=True)
        return
    if utente.id not in banche:
        await interaction.response.send_message("❌ Questo utente non ha la carta! Deve prima crearla.", ephemeral=True)
        return

    banche[utente.id]["soldi"] += soldi

    # DM ALL'UTENTE
    try:
        await utente.send(f"🏦 **EMILIA RP BANCA**\nLo staff ti ha dato **{soldi}€**\nOra nel tuo conto hai: **{banche[utente.id]['soldi']}€**")
    except:
        pass

    await interaction.response.send_message(f"✅ Hai dato {soldi}€ a {utente.mention} - Ora ha {banche[utente.id]['soldi']}€", ephemeral=True)

bot.run(TOKEN)
