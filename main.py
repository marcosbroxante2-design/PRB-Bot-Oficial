import logging
import discord
from discord.ext import commands
from config import TOKEN, GUILD_ID
from database import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
log = logging.getLogger("ptb-bot")

intents = discord.Intents.default()
intents.guilds = True
intents.members = True


class PTBBot(commands.Bot):
    async def setup_hook(self):
        # Mantém a inicialização do banco, sem apagar nem modificar registros.
        await init_db()

        # Remove os comandos globais antigos do Discord.
        self.tree.clear_commands(guild=None)
        await self.tree.sync()
        log.info("Comandos globais antigos removidos.")

        # Remove também os comandos antigos do servidor configurado.
        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            self.tree.clear_commands(guild=guild)
            await self.tree.sync(guild=guild)
            log.info("Comandos antigos removidos do servidor %s.", GUILD_ID)

    async def on_ready(self):
        log.info("Bot conectado como %s (ID: %s)", self.user, self.user.id)


bot = PTBBot(command_prefix="!", intents=intents)

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN não foi configurado. Consulte o arquivo .env.example.")

bot.run(TOKEN)
