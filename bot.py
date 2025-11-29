import discord
from discord.ext import tasks
from discord import app_commands
import asyncio
from datetime import datetime, timedelta
import pytz
import os
from dotenv import load_dotenv

# Cargar token del archivo .env
load_dotenv()
TOKEN = os.getenv("TOKEN")

CHANNEL_ID = 1444288072316620840   # Canal donde se enviarán las alertas
ROLE_ID = 1444288406346662031      # Rol a mencionar en las alertas

# Zona horaria Colombia
tz = pytz.timezone("America/Bogota")

# Horarios del KOTH (Colombia)
koth_schedule = {
    "00:00": ["KOTH Custom", "KOTH Superior"],
    "01:00": ["KOTH VIP"],
    "02:00": ["KOTH Inferior", "KOTH Vanilla"],

    "04:00": ["KOTH Custom", "KOTH Superior"],
    "05:00": ["KOTH VIP"],
    "06:00": ["KOTH Inferior", "KOTH Vanilla"],

    "08:00": ["KOTH Custom", "KOTH Superior"],
    "09:00": ["KOTH VIP"],
    "10:00": ["KOTH Inferior", "KOTH Vanilla"],

    "12:00": ["KOTH Custom", "KOTH Superior"],
    "13:00": ["KOTH VIP"],
    "14:00": ["KOTH Inferior", "KOTH Vanilla"],

    "16:00": ["KOTH Custom", "KOTH Superior"],
    "17:00": ["KOTH VIP"],
    "18:00": ["KOTH Inferior", "KOTH Vanilla"],

    "20:00": ["KOTH Custom", "KOTH Superior"],
    "21:00": ["KOTH VIP"],
    "22:00": ["KOTH Inferior", "KOTH Vanilla"],
}


class MyBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()


client = MyBot()


# ==========================
#         READY EVENT
# ==========================
@client.event
async def on_ready():
    print(f"Bot conectado como {client.user}")
    check_koth.start()


# ==========================
#        KOTH ALERTAS
# ==========================
@tasks.loop(seconds=30)
async def check_koth():
    now = datetime.now(tz)
    current_time = now.strftime("%H:%M")

    for koth_time, koths in koth_schedule.items():
        koth_dt = datetime.strptime(koth_time, "%H:%M").time()
        koth_datetime = tz.localize(datetime.combine(now.date(), koth_dt))

        # 10 minutos antes
        before_time = (koth_datetime - timedelta(minutes=10)).strftime("%H:%M")

        # Aviso 10 minutos antes
        if current_time == before_time:
            channel = client.get_channel(CHANNEL_ID)
            if channel:
                for koth in koths:
                    await channel.send(
                        f"<@&{ROLE_ID}> ⚠ **{koth} empieza en 10 minutos!** Prepárense para el PvP! ⚔️"
                    )

        # Aviso en la hora exacta
        if current_time == koth_time:
            channel = client.get_channel(CHANNEL_ID)
            if channel:
                for koth in koths:
                    await channel.send(
                        f"<@&{ROLE_ID}> 🚩 **{koth} ha iniciado!** ¡Corran al KOTH! 🏃🔥"
                    )


# ==========================
#     COMANDO /horarios
# ==========================
@client.tree.command(name="horarios", description="Muestra todos los horarios del KOTH (Colombia)")
async def horarios(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📅 Horarios KOTH (Colombia)",
        color=discord.Color.blue()
    )

    for hour, koths in koth_schedule.items():
        embed.add_field(name=hour, value="\n".join(koths), inline=False)

    await interaction.response.send_message(embed=embed)


# ==========================
#    COMANDO /nextkoth
# ==========================
@client.tree.command(name="nextkoth", description="Muestra el próximo KOTH que viene")
async def next_koth(interaction: discord.Interaction):
    now = datetime.now(tz)
    current_minutes = now.hour * 60 + now.minute

    next_event = None

    for hour, koths in koth_schedule.items():
        h, m = map(int, hour.split(":"))
        total_mins = h * 60 + m
        if total_mins >= current_minutes:
            next_event = (hour, koths)
            break

    if not next_event:  # Si ya pasó todo, toma el primero del día siguiente
        first = list(koth_schedule.items())[0]
        next_event = (first[0], first[1])

    hour, koths = next_event
    embed = discord.Embed(
        title="⏭ Próximo KOTH",
        description=f"🕒 **{hour}**\n" + "\n".join(koths),
        color=discord.Color.green()
    )

    await interaction.response.send_message(embed=embed)


client.run(TOKEN)
