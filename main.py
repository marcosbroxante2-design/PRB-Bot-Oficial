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

        # Remove os comandos antigos dos escopos global e do servidor.
        self.tree.clear_commands(guild=None)
        await self.tree.sync()
        log.info("Comandos globais antigos removidos.")

        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            self.tree.clear_commands(guild=guild)
            await self.tree.sync(guild=guild)
            log.info("Comandos antigos removidos do servidor %s.", GUILD_ID)

        # Registra o comando novo somente depois da limpeza.
        await self.load_extension("cogs.embeds")

        # Publica a nova lista global e, se configurado, no servidor.
        await self.tree.sync()
        if GUILD_ID:
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            log.info("Novo comando sincronizado no servidor %s.", GUILD_ID)

    async def on_ready(self):
        log.info("Bot conectado como %s (ID: %s)", self.user, self.user.id)


bot = PTBBot(command_prefix="!", intents=intents)

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN não foi configurado. Consulte o arquivo .env.example.")

bot.run(TOKEN)
