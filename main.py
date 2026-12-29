import logging
import discord
from discord.ext import commands
from config import TOKEN, GUILD_ID
from database import init_db
from cogs.membership import Membership
from cogs.admin import Admin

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
        await init_db()
        await self.add_cog(Membership(self))
        await self.add_cog(Admin(self))

        # Views persistentes: os botões continuam funcionando após reiniciar.
        from cogs.membership import RegistrationEntryView
        self.add_view(RegistrationEntryView(self))

        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            log.info("Comandos sincronizados no servidor %s", GUILD_ID)
        else:
            await self.tree.sync()
            log.info("Comandos globais sincronizados.")

    async def on_ready(self):
        log.info("Bot conectado como %s (ID: %s)", self.user, self.user.id)

bot = PTBBot(command_prefix="!", intents=intents)

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN não foi configurado. Consulte o arquivo .env.example.")

bot.run(TOKEN)
