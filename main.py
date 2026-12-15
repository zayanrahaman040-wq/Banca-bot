import discord
from discord.ext import commands
from discord import app_commands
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

# DATABASE FINTO - in memoria
banche = {}  # user_id -> {nome, cognome, soldi, carta, cvv, scadenza}
richieste = {}  # user_id -> {nome, cognome, motivo}

# --- VISTA BOTTONI STAFF ---
class StaffView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=None)
        self.user_id = user_id

    @discord.ui.button(label="✅ Accetta", style=discord.ButtonStyle.success, custom_id="accetta")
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
            "nome": dati["nome"],
            "cognome": dati["cognome"],
            "soldi": 1000,
            "carta": carta,
            "cvv": cvv,
            "scadenza": scadenza
        }

        utente = await bot.fetch_user(user_id)
        try:
            await utente.send(
                f"🎉 **CARTA ACCETTATA! EMILIA RP**\n\n"
                f"💳 **Codice Carta:** `{carta}`\n"
                f"🔐 **Codice SICUREZZA:** `{cvv}`\n"
                f"📅 **Data Fine:** `{scadenza}`\n"
                f"💰 **Conto Bancario:** **1000€** (bonus prima volta)\n\n"
                f"Firma: {dati['nome']} {dati['cognome']}\n\n"
                f"⚠️ Questa è una carta RP, NON è vera!"
            )
        except:
            pass

        await interaction.response.edit_message(content=f"✅ Accettata carta per <@{user_id}>", view=None)
        del richieste[user_id]

    @discord.ui.button(label="❌ Rifiuta", style=discord.ButtonStyle.danger, custom_id="rifiuta")
    async def rifiuta(self, interaction: discord.Interaction, button: discord.ui.Button):
        user_id = self.user_id
        utente = await bot.fetch_user(user_id)
        try:
            await utente.send("❌ La tua richiesta carta Emilia RP è stata rifiutata dallo staff.")
        except:
            pass
        await interaction.response.edit_message(content=f"❌ Rifiutata carta per <@{user_id}>", view=None)
        if user_id in richieste:
            del richieste[user_id]

# --- SELECT MENU PANNELLO ---
class BancaSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Vedi soldi nel tuo conto bancario", value="vedi", emoji="💰"),
            discord.SelectOption(label="Trasferisci soldi Nella tua banca", value="trasferisci", emoji="💸"),
            discord.SelectOption(label="Crea la tua banca-carta", value="crea", emoji="💳"),
        ]
        super().__init__(placeholder="Scegli un'opzione...", options=options, custom_id="menu-banca")

    async def callback(self, interaction: discord.Interaction):
        user_id = interaction.user.id
        banca = banche.get(user_id)

        if self.values[0] == "vedi":
            if not banca:
                await interaction.response.send_message("❌ Non hai ancora una carta! Prima crea la tua banca-carta.", ephemeral=True)
                return
            await interaction.response.send_message(
                f"💰 **Il tuo conto:**\nNome: {banca['nome']} {banca['cognome']}\nSoldi: **{banca['soldi']}€**\nCarta: `{banca['carta']}`",
                ephemeral=True
            )

        elif self.values[0] == "trasferisci":
            if not banca:
                await interaction.response.send_message("❌ Prima crea la carta!", ephemeral=True)
                return
            await interaction.response.send_message(
                "💸 Per mettere soldi nella tua banca, chiedi allo staff di usare `/trasferisci-soldi`.\nLo staff ti metterà i soldi e ti arriva un DM.",
                ephemeral=True
            )

        elif self.values[0] == "crea":
            if banca:
                await interaction.response.send_message("✅ Hai già la carta!", ephemeral=True)
                return
            await interaction.response.send_message(
                "💳 **Per creare la carta scrivi qui in chat:**\n`Nome Cognome RP - Perché la vuoi?`\nEsempio: `Marco Rossi - Per il mio lavoro RP`\n\nPoi lo staff accetta o rifiuta!",
                ephemeral=True
            )

class BancaView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(BancaSelect())

# --- BOT PRONTO ---
@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    try:
        guild = discord.Object(id=GUILD_ID)
        bot.tree.copy_global_to(guild=guild)
        await bot.tree.sync(guild=guild)
        print("Comandi sincronizzati!")
    except Exception as e:
        print(e)

# --- COMANDO /pannello-banca ---
@bot.tree.command(name="pannello-banca", description="Apri il pannello della banca Emilia RP")
async def pannello_banca(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🏦 EMILIA RP - BANCA",
        description="Benvenuto nella Banca di Emilia RP!\n\nScegli cosa vuoi fare qui sotto 👇\n\n💰 Vedi soldi\n💸 Trasferisci soldi\n💳 Crea carta",
        color=discord.Color.gold()
    )
    await interaction.response.send_message(embed=embed, view=BancaView(), ephemeral=True)

# --- COMANDO SOLO STAFF /trasferisci-soldi ---
@bot.tree.command(name="trasferisci-soldi", description="[SOLO STAFF] Dai soldi a un utente")
@app_commands.describe(utente="A chi dai i soldi", soldi="Quanti soldi? anche 1000000")
async def trasferisci_soldi(interaction: discord.Interaction, utente: discord.User, soldi: int):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Solo staff!", ephemeral=True)
        return

    if utente.id not in banche:
        await interaction.response.send_message("❌ Questo utente non ha la carta! Deve prima crearla.", ephemeral=True)
        return

    banche[utente.id]["soldi"] += soldi

    try:
        await utente.send(
            f"🏦 **EMILIA RP BANCA**\nLo staff ti ha dato **{soldi}€**\nOra nel tuo conto hai: **{banche[utente.id]['soldi']}€**"
        )
    except:
        pass

    await interaction.response.send_message(
        f"✅ Hai dato {soldi}€ a {utente.mention} - Ora ha {banche[utente.id]['soldi']}€",
        ephemeral=True
    )

# --- QUANDO UTENTE SCRIVE Nome Cognome - Motivo ---
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # Se scrive "Nome Cognome - motivo" e non ha banca
    if "-" in message.content and message.author.id not in banche and message.author.id not in richieste:
        parti = message.content.split("-", 1)
        nome_cognome = parti[0].strip().split()
        if len(nome_cognome) >= 2:
            nome = nome_cognome[0]
            cognome = " ".join(nome_cognome[1:])
            motivo = parti[1].strip() if len(parti) > 1 else "Non specificato"

            richieste[message.author.id] = {"nome": nome, "cognome": cognome, "motivo": motivo}

            canale = bot.get_channel(CANALE_STAFF_ID)
            if canale:
                await canale.send(
                    f"📩 **Nuova richiesta carta!**\n"
                    f"Utente: {message.author.mention}\n"
                    f"Nome RP: {nome} {cognome}\n"
                    f"Perché: {motivo}\n"
                    f"Firma: {nome} {cognome}\n\n"
                    f"Staff, accettate o rifiutate?",
                    view=StaffView(message.author.id)
                )
            await message.reply("✅ Richiesta inviata allo staff! Aspetta la risposta.")

    await bot.process_commands(message)

bot.run(TOKEN)
