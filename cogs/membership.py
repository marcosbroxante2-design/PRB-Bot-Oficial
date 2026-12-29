import discord
from discord.ext import commands
from discord import app_commands
from database import create_application, get_application, delete_application
from config import PARTY_NAME

PRIVACY_NOTICE = (
    "Este formulário registra uma solicitação de contato/filiação ao PTB neste servidor. "
    "Os dados informados serão acessíveis apenas à equipe autorizada para analisar a solicitação. "
    "Informe somente o necessário. Você pode solicitar a exclusão usando /excluir_meus_dados. "
    "Ao continuar, você declara que leu este aviso e autoriza o tratamento dos dados enviados "
    "para esta finalidade."
)

class ApplicationModal(discord.ui.Modal, title="Solicitação de cadastro"):
    full_name = discord.ui.TextInput(
        label="Nome completo", placeholder="Digite seu nome", max_length=100
    )
    city = discord.ui.TextInput(
        label="Cidade", placeholder="Sua cidade", max_length=80
    )
    state = discord.ui.TextInput(
        label="Estado (UF)", placeholder="Ex.: RO", max_length=2
    )
    contact = discord.ui.TextInput(
        label="Contato (opcional)", placeholder="Informe apenas se desejar", required=False,
        max_length=100
    )

    def __init__(self, bot):
        super().__init__()
        self.bot = bot

    async def on_submit(self, interaction: discord.Interaction):
        await create_application(
            interaction.user.id, str(interaction.user), self.full_name.value.strip(),
            self.city.value.strip(), self.state.value.strip().upper(),
            self.contact.value.strip() if self.contact.value else None
        )
        await interaction.response.send_message(
            "Sua solicitação foi registrada como **Pendente**. A equipe responsável fará a análise.",
            ephemeral=True
        )

class RegistrationEntryView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(
        label="Li o aviso e quero continuar", style=discord.ButtonStyle.primary,
        custom_id="ptb:consent:open"
    )
    async def consent(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ApplicationModal(self.bot))

class Membership(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="painel_filiacao", description="Publica o painel de solicitação de cadastro.")
    @app_commands.default_permissions(administrator=True)
    async def painel_filiacao(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title=f"📋 {PARTY_NAME}",
            description=(
                "Use o botão abaixo para enviar uma solicitação de cadastro.\n\n"
                f"**Aviso de privacidade:** {PRIVACY_NOTICE}"
            ),
            color=0xC8102E
        )
        embed.set_footer(text="Cadastro sujeito à análise da equipe responsável.")
        await interaction.channel.send(embed=embed, view=RegistrationEntryView(self.bot))
        await interaction.response.send_message("Painel publicado.", ephemeral=True)

    @app_commands.command(name="meus_dados", description="Consulta o status do seu cadastro.")
    async def meus_dados(self, interaction: discord.Interaction):
        row = await get_application(interaction.user.id)
        if not row:
            await interaction.response.send_message("Não encontrei cadastro seu.", ephemeral=True)
            return
        await interaction.response.send_message(
            f"**Status:** {row['status']}\n**Nome:** {row['full_name']}\n"
            f"**Cidade/UF:** {row['city']}/{row['state']}\n"
            f"**Solicitado em:** {row['created_at']}",
            ephemeral=True
        )

    @app_commands.command(name="excluir_meus_dados", description="Solicita a exclusão do seu cadastro.")
    async def excluir_meus_dados(self, interaction: discord.Interaction):
        row = await get_application(interaction.user.id)
        if not row:
            await interaction.response.send_message("Não há cadastro para excluir.", ephemeral=True)
            return
        await delete_application(interaction.user.id)
        await interaction.response.send_message(
            "Seu cadastro foi excluído do banco de dados deste bot.", ephemeral=True
        )

async def setup(bot):
    await bot.add_cog(Membership(bot))
