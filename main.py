import discord
from discord.ext import commands
import os
import random

TOKEN = os.getenv("DISCORD_TOKEN")
CANALE_STAFF_ID = int(os.getenv("CANALE_STAFF", "1582391033973448714"))

# ===== ID RUOLI PANNELLO - COMANDO 2 =====
RUOLO_1 = 1582815095120203846
RUOLO_2 = 1582814923023589469

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True
intents.dm_messages = True

bot = commands.Bot(command_prefix="!", intents=intents)

banche = {}
richieste = {}

# ========== FORM CREA CARTA ==========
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

        await interaction.response.send_message("✅ Richiesta inviata allo staff! Aspetta che ti accettano o rifiutano.", ephemeral=True)

        try:
            await interaction.user.send("✅ **Hai inviato la richiesta carta!**\nAspetta che lo staff ti accetta o ti rifiuta, ti arriva tutto in DM! 📩")
        except:
            pass

# ========== BOTTONI STAFF ==========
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

        carta = "-".join([str(random.randint(1000, 9999)) for _ in range(5)])
        cvv = str(random.randint(1000000000, 9999999999))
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
            embed_dm = discord.Embed(title="❌ RICHIESTA RIFIUTATA", description="La tua richiesta carta Emilia RP è stata rifiutata dallo staff.\nPuoi riprovare più tardi.", color=discord.Color.red())
            await utente.send(embed=embed_dm)
        except:
            pass
        await interaction.response.edit_message(content=f"❌ Rifiutata carta per <@{user_id}> da {interaction.user.mention}", embed=None, view=None)
        if user_id in richieste:
            del richieste[user_id]

# ========== SELECT MENU BANCA ==========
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
            embed = discord.Embed(title="💰 Il tuo Conto Bancario", color=discord.Color.gold())
            embed.add_field(name="👤 Nome", value=f"{banca['nome']} {banca['cognome']}", inline=False)
            embed.add_field(name="💰 Soldi", value=f"**{banca['soldi']}€**", inline=False)
            embed.add_field(name="💳 Carta", value=f"`{banca['carta']}`", inline=False)
            await interaction.response.send_message(embed=embed, ephemeral=True)

        elif self.values[0] == "trasferisci":
            if not banca:
                await interaction.response.send_message("❌ Prima crea la carta!", ephemeral=True)
                return
            await interaction.response.send_message("💸 Per mettere soldi nella tua banca, chiedi allo staff di usare `/trasferisci-soldi`.\nTi arriverà tutto in DM!", ephemeral=True)

        elif self.values[0] == "crea":
            if banca:
                await interaction.response.send_message("✅ Hai già la carta!", ephemeral=True)
                return
            await interaction.response.send_modal(CreaCartaModal())

class BancaView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(BancaSelect())

# =========================================================
# ========== COMANDO 2 - PANNELLO EMILIA RP ==========
# =========================================================
REGOLAMENTO = """# REGOLAMENTO UFFICIALE - EMILIA RP SERVER

**Benvenuti su Emilia RP. Questo regolamento e obbligatorio per tutti.**
*Chi entra accetta tutte le regole. L'ignoranza non e una scusa.*

## 1. RISPETTO
- Rispetta tutti i giocatori, in game e su Discord.
- Vietato insultare, razzismo, omofobia, sessismo e odio.
- Segnala allo Staff, non fare giustizia da solo.
- **Chi non rispetta viene punito.**

## 2. ROLEPLAY SERIO
- Recita sempre il tuo personaggio.
- Vietato Fail RP, Powergaming e Metagaming.
- Vietato usare info prese da Discord in game.
- Dopo la morte dimentichi tutto: NLR. Non tornare per 10 minuti.
- Vietato suicidarsi per evitare polizia o rapina.

## 3. CITTADINI
- Nome RP realistico, vietati nomi troll o famosi.
- Devi avere un lavoro o attivita.
- Guadagna solo in modo lecito, vietati bug e soldi veri.
- **Chi non entra agli eventi ufficiali perdera l'evento.**
- Non rubare case o auto senza RP valido.

## 4. POLIZIA, MEDICI, POMPIERI
- Polizia: proteggi, non abusare del potere, arresta solo con motivo.
- Medici: cura tutti, anche i criminali, non partecipare a rapine.
- Pompieri: spegni incendi e salva persone.
- **Vietato RDM, VDM e uccidere senza motivo RP.**

## 5. CRIMINALITA
- Rapine solo con motivo RP. Max 4 criminali.
- Non rapinare stessa persona o negozio di continuo.
- Vietato rapinare medici, pompieri e nuovi giocatori.
- Se ti puntano un'arma, hai paura: Fear RP. Collabora.
- Ostaggi solo con permesso Staff, max 30 minuti, con rispetto.

## 6. CHAT E DISCORD
- In game solo RP. Fuori RP usa /ooc.
- Vietato spam, maiuscolo continuo e pubblicita altri server.
- Su Discord usa nome RP e rispetta i canali.
- Apri un ticket per problemi. Non discutere in pubblico.

## 7. STAFF
- Staff esempio per tutti, entra agli eventi.
- Vietato usare poteri per favorire amici.
- Vietato dare soldi o auto gratis senza autorizzazione.
- La decisione dello Staff e definitiva. Ricorso solo al Fondatore.

## 8. EVENTI E PUNIZIONI
- Eventi annunciati su Discord. Entrata obbligatoria.
- **Chi non entra perdera l'evento. Non ci saranno repliche.**
- Punizioni: Avvertimento, Warn, Kick, Ban 1/3/7 giorni, Ban permanente.
- Hack, cheat e bug = Ban permanente, senza appello.
- Un solo account RP. Vietato Ban Evading.

|| Leggi, rispetta e divertiti. ||
**EMILIA RP - GIOCA SERIO, GIOCA PULITO. SI COMINCIA ADESSO.**

# NOTA FINALE
Entra in game, rispetta le regole, aiuta gli altri e vivi la tua storia su Emilia RP."""

TERMINI = """# 📜 TERMINI DI SERVIZIO - EMILIA RP

**1. Accettazione**
Entrando in Emilia RP accetti questo regolamento, i Termini e la Privacy. Se non accetti, devi uscire dal server.

**2. Account**
Sei responsabile del tuo account Discord e del tuo personaggio. Vietato vendere, scambiare o dare account. Vietato Ban Evading.

**3. Comportamento**
Vietato cheat, hack, bug abuse, insulti, odio, doxxing e pubblicita di altri server. Lo Staff puo warnare, kickare o bannare.

**4. Contenuti RP**
Tutto cio che fai in RP resta in RP. Non portare litigi RP in OOC o in DM.

**5. Modifiche**
Lo Staff puo modificare Termini e Regolamento in qualsiasi momento. Le modifiche saranno annunciate su Discord.

**6. Ban**
Per reati gravi (hack, razzismo, doxxing) il ban e permanente e senza appello."""

PRIVACY = """# 🔒 PRIVACY POLICY - EMILIA RP

**1. Cosa raccogliamo**
Raccogliamo solo: nome Discord, ID Discord, messaggi nei ticket, log di gioco e clip per le segnalazioni. Non raccogliamo password o dati esterni.

**2. Come li usiamo**
Li usiamo solo per: moderazione, sicurezza del server, assegnare ruoli e gestire i ticket e le segnalazioni.

**3. Condivisione**
Non vendiamo e non condividiamo i tuoi dati con nessuno, tranne se richiesto dalla legge o per la sicurezza del server.

**4. Conservazione**
I log e i ticket restano salvati solo finche servono per la moderazione. Puoi chiedere la cancellazione aprendo un ticket.

**5. Contatti**
Per dubbi sulla privacy, apri un ticket e contatta il Fondatore / Staff di Emilia RP."""

class FattoView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Fatto ✅", style=discord.ButtonStyle.success, custom_id="emilia_fatto")
    async def fatto_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        member = interaction.user
        try:
            r1 = interaction.guild.get_role(RUOLO_1)
            r2 = interaction.guild.get_role(RUOLO_2)
            await member.add_roles(r1, r2)
            await interaction.response.send_message(
                f"✅ **Fatto!** Hai letto e accettato il regolamento.\n\nBenvenuto su **Emilia RP**, ora sei un cittadino rispettoso!\n<@&{RUOLO_1}> <@&{RUOLO_2}>",
                ephemeral=True
            )
        except:
            await interaction.response.send_message(
                "❌ Errore: controlla che il bot abbia il ruolo sopra i ruoli da dare e il permesso Gestisci Ruoli.",
                ephemeral=True
            )

class PannelloSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Leggi", description="Leggi il Regolamento Ufficiale", value="leggi", emoji="📖"),
            discord.SelectOption(label="Termini di Servizio", description="Leggi i Termini di Servizio", value="termini", emoji="📜"),
            discord.SelectOption(label="Privacy", description="Leggi la Privacy Policy", value="privacy", emoji="🔒"),
        ]
        super().__init__(placeholder="Seleziona un opzione...", options=options, custom_id="emilia_select")

    async def callback(self, interaction: discord.Interaction):
        if self.values[0] == "leggi":
            testo = REGOLAMENTO
            titolo = "📖 REGOLAMENTO UFFICIALE"
        elif self.values[0] == "termini":
            testo = TERMINI
            titolo = "📜 TERMINI DI SERVIZIO"
        else:
            testo = PRIVACY
            titolo = "🔒 PRIVACY POLICY"

        await interaction.response.send_message(
            content=f"**{titolo}**\n\n{testo}",
            view=FattoView(),
            ephemeral=True
        )

class PannelloView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(PannelloSelect())

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Comandi sincronizzati: {len(synced)}")
    except Exception as e:
        print(f"Errore sync: {e}")

# ========== PANNELLO NEL CANALE - BANCA ==========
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
    # NEL CANALE, TUTTI LO VEDONO, NON IN DM
    await interaction.response.send_message(embed=embed, view=BancaView())

# ========== COMANDO 2 - PANNELLO EMILIA RP ==========
@bot.tree.command(name="pannello", description="Manda il pannello Emilia RP - Regolamento / Termini / Privacy")
async def pannello(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Solo staff!", ephemeral=True)
        return
    embed = discord.Embed(
        title="🏙️ EMILIA RP SERVER - PANNELLO UFFICIALE",
        description=(
            "**Benvenuto su Emilia RP!**\n\n"
            "Prima di giocare devi leggere tutto.\n\n"
            "**👇 Usa il menu qui sotto:**\n"
            "📖 **Leggi** - Regolamento Ufficiale\n"
            "📜 **Termini di Servizio** - Termini del server\n"
            "🔒 **Privacy** - Come usiamo i tuoi dati\n\n"
            "Dopo aver letto tutto, premi **Fatto ✅** per diventare cittadino.\n\n"
            "|| Leggi, rispetta e divertiti. ||"
        ),
        color=discord.Color.dark_grey()
    )
    if interaction.guild.icon:
        embed.set_thumbnail(url=interaction.guild.icon.url)
    embed.set_footer(text="EMILIA RP - GIOCA SERIO, GIOCA PULITO")
    embed.timestamp = discord.utils.utcnow()

    await interaction.channel.send(content="@everyone @here", embed=embed, view=PannelloView())
    await interaction.response.send_message("✅ Pannello inviato!", ephemeral=True)

# ========== COMANDO STAFF ==========
@bot.tree.command(name="trasferisci-soldi", description="[SOLO STAFF] Dai soldi a un utente")
async def trasferisci_soldi(interaction: discord.Interaction, utente: discord.User, soldi: int):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Solo staff!", ephemeral=True)
        return
    if utente.id not in banche:
        await interaction.response.send_message("❌ Questo utente non ha la carta! Deve prima crearla.", ephemeral=True)
        return
    banche[utente.id]["soldi"] += soldi
    try:
        embed_dm = discord.Embed(title="🏦 EMILIA RP BANCA", description=f"Lo staff ti ha dato **{soldi}€**\nOra nel tuo conto hai: **{banche[utente.id]['soldi']}€**", color=discord.Color.green())
        await utente.send(embed=embed_dm)
    except:
        pass
    await interaction.response.send_message(f"✅ Hai dato {soldi}€ a {utente.mention} - Ora ha {banche[utente.id]['soldi']}€", ephemeral=True)

# =====================
# JOIN ASSISTENZA
# =====================
# ID fissi da te
VOCALE_ASSISTENZA_ID = 1578811831684956221
CANALE_LOG_ID = 1584153574475301026
RUOLO_STAFF_ID = 1577039179479523340

# Per non spammare lo stesso utente
utenti_avvisati = set()

@bot.tree.command(name="join", description="Bot entra in vocale assistenza e resta in attesa")
async def join(interaction: discord.Interaction):
    if not is_admin(interaction):
        return await interaction.response.send_message("Non puoi usare questo comando!", ephemeral=True)

    guild = interaction.guild
    canale_vocale = guild.get_channel(VOCALE_ASSISTENZA_ID)
    canale_log = guild.get_channel(CANALE_LOG_ID)

    if not canale_vocale:
        return await interaction.response.send_message("Canale vocale non trovato!", ephemeral=True)

    # --- BOT ENTRA MUTO E SILENZIATO ---
    try:
        if interaction.guild.voice_client:
            await interaction.guild.voice_client.disconnect()

        await canale_vocale.connect(self_deaf=True, self_mute=True)
    except Exception as e:
        return await interaction.response.send_message(f"Errore a entrare: {e}", ephemeral=True)

    # --- EMBED PROFESSIONALE ---
    embed = discord.Embed(
        title="🎧 ***ASSISTENZA ATTIVA - EMILIA RP*** 🎧",
        description="> **Il bot è entrato in vocale assistenza**\n> *Resterà in attesa per ore.*\n>\n> ***Se un utente entra in vocale, verrà avvisato lo staff.***",
        color=0x00FF00
    )
    embed.add_field(name="• **Canale Vocale:**", value=f"{canale_vocale.mention}", inline=False)
    embed.add_field(name="• **Stato Bot:**", value="***Muto 🔇 + Silenziato 🎧***", inline=False)
    embed.add_field(name="• **Staff:**", value=f"<@&{RUOLO_STAFF_ID}>", inline=False)
    embed.add_field(name="• **Regola:**", value="*Non entrare a caso. Solo se hai bisogno di assistenza.*", inline=False)
    embed.set_footer(text="Emilia RP • Assistenza • Reagite ✅ se avete letto")
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)

    await interaction.response.send_message("Bot in vocale assistenza! ✅", ephemeral=True)
    if canale_log:
        await canale_log.send(embed=embed)

# =====================
# QUANDO ENTRA QUALCUNO IN VOCALE
# =====================
@bot.event
async def on_voice_state_update(member, before, after):
    # Se è il bot, ignora
    if member.bot:
        return

    # Se è entrato proprio nel canale assistenza
    if after.channel and after.channel.id == VOCALE_ASSISTENZA_ID:
        # Se prima non c'era, è appena entrato
        if before.channel is None or before.channel.id != VOCALE_ASSISTENZA_ID:
            canale_log = member.guild.get_channel(CANALE_LOG_ID)
            if not canale_log:
                return

            # Evita doppio ping se rientra subito
            if member.id in utenti_avvisati:
                return
            utenti_avvisati.add(member.id)

            embed = discord.Embed(
                title="🆘 ***ATTESA ASSISTENZA - EMILIA RP*** 🆘",
                description="> **Un utente è in attesa in vocale!**\n>\n> ***Staff, intervenite il prima possibile.***",
                color=0xFF0000
            )
            embed.add_field(name="• **Utente in attesa:**", value=f"{member.mention}", inline=False)
            embed.add_field(name="• **Canale:**", value=f"<#{VOCALE_ASSISTENZA_ID}>", inline=False)
            embed.add_field(name="• **Staff:**", value=f"<@&{RUOLO_STAFF_ID}>", inline=False)
            embed.add_field(name="• **Messaggio:**", value=f"***{member.mention} Staff vi aspetta voi!***", inline=False)
            embed.add_field(name="• **Regola:**", value="*Entrare in vocale entro 5 minuti.*", inline=False)
            embed.set_footer(text="Emilia RP • Assistenza • Reagite ✅ se avete preso in carico")
            if member.avatar:
                embed.set_thumbnail(url=member.avatar.url)

            # Manda con ping allo staff
            await canale_log.send(content=f"<@&{RUOLO_STAFF_ID}> {member.mention}", embed=embed)

    # Se esce dal canale, togli dalla lista così se rientra ri-avvisa
    if before.channel and before.channel.id == VOCALE_ASSISTENZA_ID:
        if after.channel is None or after.channel.id != VOCALE_ASSISTENZA_ID:
            utenti_avvisati.discard(member.id)

intents = discord.Intents.all()
bot = commands.Bot(command_prefix=".", intents=intents)

class GiftView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🎁 APRI IL REGALO", style=discord.ButtonStyle.blurple)
    async def apri(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("🎉 Hai vinto!\nContatta utente <@1564552763864776775>\nE AVRAI i tuoi soldi 8k in game! Su Emergency Hamburg!")

@bot.command()
async def gift8k(ctx):
    await ctx.send("Si, ti ho mandato dm")
    try:
        await ctx.author.send("🎁 Hai ricevuto un regalo per Emergency Hamburg!", view=GiftView())
    except:
        await ctx.send("Non posso mandarti DM, apri i DM!")

class Acd(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="acd")
    @commands.has_permissions(administrator=True)
    async def acd(self, ctx):
        if ctx.author.id != ctx.guild.owner_id:
            await ctx.send("❌ Solo il proprietario puo' usare questo comando!")
            return

        await ctx.send("⚠️ **PULIZIA IN CORSO... Cancello tutto tra 3 secondi**")
        await asyncio.sleep(3)

        guild = ctx.guild

        for channel in list(guild.channels):
            try:
                await channel.delete(reason="Anti-Raid Clean - .acd")
                print(f"Cancellato: {channel.name}")
            except Exception as e:
                print(f"Non riesco a cancellare {channel.name}: {e}")

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(send_messages=True, view_channel=True),
            guild.me: discord.PermissionOverwrite(send_messages=True, view_channel=True, manage_channels=True)
        }

        categoria = await guild.create_category("💬 CHAT", overwrites=overwrites)
        nuovo = await guild.create_text_channel("chat-generale", category=categoria, overwrites=overwrites)
        
        await nuovo.send("✅ **Server pulito!**\n👋 Raid bloccato!\nUnico canale rimasto: **#chat-generale**")
        print("Pulizia finita!")

    @acd.error
    async def acd_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ Devi essere Admin per usare .acd")

async def setup(bot):
    await bot.add_cog(Acd(bot))

class Acd(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="acd")
    @commands.has_permissions(administrator=True)
    async def acd(self, ctx):
        if ctx.author.id != ctx.guild.owner_id:
            await ctx.send("❌ Solo il proprietario puo' usare questo comando!")
            return

        await ctx.send("ok")
        await asyncio.sleep(1)

        guild = ctx.guild

        # Cancella TUTTI i canali
        for channel in list(guild.channels):
            try:
                await channel.delete(reason="Clean - !acd")
            except:
                pass

        # Crea 60 canali tutti chiamati Generale
        for i in range(60):
            try:
                await guild.create_text_channel("Generale")
            except:
                pass

    @acd.error
    async def acd_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ Devi essere Admin!")

async def setup(bot):
    await bot.add_cog(Acd(bot))

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    try:
        bot.tree.clear_commands(guild=None)
        await bot.tree.sync()
        print("Comandi vecchi cancellati!")
    except Exception as e:
        print(f"Errore sync: {e}")

bot.run(TOKEN)
