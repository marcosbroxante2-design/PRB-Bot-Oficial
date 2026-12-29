import discord
from discord.ext import commands
from discord import app_commands
from database import list_applications, review_application
from config import ADMIN_ROLE_ID, MEMBER_ROLE_ID, LOG_CHANNEL_ID, PARTY_NAME

def is_staff(interaction: discord.Interaction) -> bool:
    if interaction.user.guild_permissions.administrator:
        return True
    if ADMIN_ROLE_ID:
        return any(role.id == ADMIN_ROLE_ID for role in getattr(interaction.user, "roles", []))
    return False

class Admin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def log(self, guild, message):
        if LOG_CHANNEL_ID:
            channel = guild.get_channel(LOG_CHANNEL_ID)
            if channel:
                await channel.send(message)

    @app_commands.command(name="filiados", description="Lista solicitações de cadastro.")
    async def filiados(self, interaction: discord.Interaction, status: str = "Todos"):
        if not is_staff(interaction):
            await interaction.response.send_message("Você não tem permissão.", ephemeral=True)
            return
        allowed = {"Todos": None, "Pendente": "Pendente", "Aprovado": "Aprovado", "Rejeitado": "Rejeitado"}
        if status not in allowed:
            await interaction.response.send_message(
                "Status inválido. Use Todos, Pendente, Aprovado ou Rejeitado.", ephemeral=True
            )
            return
        rows = await list_applications(allowed[status])
        if not rows:
            await interaction.response.send_message("Nenhum cadastro encontrado.", ephemeral=True)
            return
        lines = []
        for r in rows:
            lines.append(
                f"**{r['full_name']}** — `{r['user_id']}`\n"
                f"{r['city']}/{r['state']} • {r['status']} • {r['created_at']}"
            )
        embed = discord.Embed(
            title=f"Solicitações — {PARTY_NAME}",
            description="\n\n".join(lines)[:4000], color=0xC8102E
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="aprovar", description="Aprova uma solicitação de cadastro pelo ID do Discord.")
    async def aprovar(self, interaction: discord.Interaction, usuario: str):
        if not is_staff(interaction):
            await interaction.response.send_message("Você não tem permissão.", ephemeral=True)
            return
        try:
            user_id = int(usuario)
        except ValueError:
            await interaction.response.send_message("Informe o ID numérico do usuário.", ephemeral=True)
            return
        ok = await review_application(user_id, "Aprovado", interaction.user.id)
        if not ok:
            await interaction.response.send_message("Cadastro não encontrado.", ephemeral=True)
            return
        if MEMBER_ROLE_ID and interaction.guild:
            member = interaction.guild.get_member(user_id)
            role = interaction.guild.get_role(MEMBER_ROLE_ID)
            if member and role:
                await member.add_roles(role, reason="Cadastro aprovado pela equipe PTB")
        await self.log(interaction.guild, f"Cadastro `{user_id}` aprovado por {interaction.user.mention}.")
        await interaction.response.send_message("Cadastro aprovado.", ephemeral=True)
        try:
            user = await self.bot.fetch_user(user_id)
            await user.send("Sua solicitação de cadastro foi aprovada no servidor.")
        except (discord.Forbidden, discord.NotFound):
            pass

    @app_commands.command(name="rejeitar", description="Rejeita uma solicitação pelo ID do Discord.")
    async def rejeitar(self, interaction: discord.Interaction, usuario: str):
        if not is_staff(interaction):
            await interaction.response.send_message("Você não tem permissão.", ephemeral=True)
            return
        try:
            user_id = int(usuario)
        except ValueError:
            await interaction.response.send_message("Informe o ID numérico do usuário.", ephemeral=True)
            return
        ok = await review_application(user_id, "Rejeitado", interaction.user.id)
        if not ok:
            await interaction.response.send_message("Cadastro não encontrado.", ephemeral=True)
            return
        await self.log(interaction.guild, f"Cadastro `{user_id}` rejeitado por {interaction.user.mention}.")
        await interaction.response.send_message("Cadastro rejeitado.", ephemeral=True)

    @app_commands.command(name="anunciar", description="Envia um comunicado em um canal.")
    @app_commands.default_permissions(administrator=True)
    async def anunciar(self, interaction: discord.Interaction, canal: discord.TextChannel, mensagem: str):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Apenas administradores podem anunciar.", ephemeral=True)
            return
        embed = discord.Embed(description=mensagem, color=0xC8102E)
        embed.set_author(name=f"{PARTY_NAME} • Comunicado oficial")
        embed.set_footer(text=f"Publicado por {interaction.user}")
        await canal.send(embed=embed)
        await interaction.response.send_message("Comunicado enviado.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Admin(bot))
