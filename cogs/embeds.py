import re
import discord
from discord import app_commands
from discord.ext import commands


class Embeds(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(
        name="embed",
        description="Cria e publica uma mensagem personalizada em formato embed.",
    )
    @app_commands.default_permissions(administrator=True)
    @app_commands.describe(
        titulo="Título exibido no embed (máximo de 256 caracteres).",
        descricao="Texto principal do embed (máximo de 4.000 caracteres).",
        cor="Cor hexadecimal, por exemplo #B22222. Padrão: #2B2D31.",
        rodape="Texto pequeno exibido no rodapé (opcional).",
        imagem="URL de uma imagem grande (opcional).",
        miniatura="URL de uma imagem pequena no canto (opcional).",
        canal="Canal onde o embed será publicado. Se vazio, usa o canal atual.",
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def embed(
        self,
        interaction: discord.Interaction,
        titulo: app_commands.Range[str, 1, 256],
        descricao: app_commands.Range[str, 1, 4000],
        cor: str = "#2B2D31",
        rodape: app_commands.Range[str, 1, 2048] | None = None,
        imagem: str | None = None,
        miniatura: str | None = None,
        canal: discord.TextChannel | None = None,
    ):
        cor_limpa = cor.strip().removeprefix("#")
        if not re.fullmatch(r"[0-9A-Fa-f]{6}", cor_limpa):
            await interaction.response.send_message(
                "Cor inválida. Use o formato hexadecimal, por exemplo: #B22222.",
                ephemeral=True,
            )
            return

        for nome, url in (("imagem", imagem), ("miniatura", miniatura)):
            if url and not url.strip().lower().startswith(("https://", "http://")):
                await interaction.response.send_message(
                    f"A URL da {nome} precisa começar com https:// ou http://.",
                    ephemeral=True,
                )
                return

        embed = discord.Embed(
            title=titulo,
            description=descricao,
            color=int(cor_limpa, 16),
        )
        if rodape:
            embed.set_footer(text=rodape)
        if imagem:
            embed.set_image(url=imagem.strip())
        if miniatura:
            embed.set_thumbnail(url=miniatura.strip())

        destino = canal or interaction.channel
        if not isinstance(destino, (discord.TextChannel, discord.Thread)):
            await interaction.response.send_message(
                "Não consegui identificar um canal de texto para publicar o embed.",
                ephemeral=True,
            )
            return

        try:
            await destino.send(embed=embed, allowed_mentions=discord.AllowedMentions.none())
        except discord.Forbidden:
            await interaction.response.send_message(
                "Não tenho permissão para enviar mensagens e embeds nesse canal.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            f"Embed publicado em {destino.mention}.",
            ephemeral=True,
        )

    @embed.error
    async def embed_error(
        self,
        interaction: discord.Interaction,
        error: app_commands.AppCommandError,
    ):
        if isinstance(error, app_commands.MissingPermissions):
            mensagem = "Você precisa da permissão Administrador para usar este comando."
        else:
            mensagem = "Ocorreu um erro ao criar o embed. Verifique as permissões do bot e tente novamente."

        if interaction.response.is_done():
            await interaction.followup.send(mensagem, ephemeral=True)
        else:
            await interaction.response.send_message(mensagem, ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(Embeds(bot))
