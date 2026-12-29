# PTB Bot Oficial

Bot de Discord para organização administrativa do servidor PTB. Este projeto é uma base inicial funcional em Python com `discord.py`, comandos slash e banco SQLite.

## Recursos incluídos

- Painel de solicitação de cadastro com aviso de privacidade e consentimento explícito.
- Registro de nome, cidade, UF e contato opcional.
- Consulta individual do status (`/meus_dados`).
- Exclusão do próprio cadastro (`/excluir_meus_dados`).
- Consulta administrativa de solicitações (`/filiados`).
- Aprovação e rejeição por ID (`/aprovar` e `/rejeitar`).
- Atribuição automática de cargo ao aprovar, se `MEMBER_ROLE_ID` estiver configurado.
- Comunicados em canal escolhido (`/anunciar`).
- Registro básico de auditoria em canal configurado.

## Requisitos

- Python 3.10 ou superior.
- Aplicação/bot criado no Discord Developer Portal.
- Token do bot configurado como variável de ambiente `DISCORD_TOKEN`.

## Configuração local

1. Instale Python 3.10+.
2. Abra um terminal na pasta do projeto.
3. Instale dependências:

   ```bash
   pip install -r requirements.txt
   ```

4. Copie `.env.example` para `.env` e preencha `DISCORD_TOKEN`.
5. Configure os IDs do servidor/cargos/canal, se desejar.
6. Execute:

   ```bash
   python main.py
   ```

## Configuração no Railway

Crie um serviço a partir do repositório GitHub e adicione as variáveis:

- `DISCORD_TOKEN`: token do bot (secreto).
- `GUILD_ID`: ID do servidor Discord (opcional; recomendado para sincronizar comandos rapidamente).
- `ADMIN_ROLE_ID`: ID do cargo autorizado a revisar cadastros (opcional; administradores do servidor também podem).
- `MEMBER_ROLE_ID`: ID do cargo atribuído após aprovação (opcional).
- `LOG_CHANNEL_ID`: ID do canal de auditoria (opcional).
- `PARTY_NAME`: nome exibido nos painéis.
- `DATABASE_PATH`: caminho do SQLite; padrão `ptb.sqlite3`.

Comando de inicialização: `python main.py`.

**Persistência:** para não perder o banco SQLite em novos deploys, configure um Railway Volume e use um caminho persistente em `DATABASE_PATH` (por exemplo `/data/ptb.sqlite3`).

## Comandos

| Comando | Acesso | Função |
|---|---|---|
| `/painel_filiacao` | Administrador | Publica o painel de solicitação |
| `/meus_dados` | Usuário | Consulta o próprio cadastro |
| `/excluir_meus_dados` | Usuário | Exclui o próprio cadastro |
| `/filiados` | Equipe autorizada | Lista cadastros |
| `/aprovar usuario` | Equipe autorizada | Aprova cadastro pelo ID Discord |
| `/rejeitar usuario` | Equipe autorizada | Rejeita cadastro pelo ID Discord |
| `/anunciar canal mensagem` | Administrador | Publica comunicado |

## Permissões do bot

Ao convidar o bot, conceda no mínimo:
- View Channels
- Send Messages
- Embed Links
- Read Message History
- Use Application Commands
- Manage Roles (somente se for atribuir cargo automaticamente)

Se usar atribuição automática de cargo, o cargo do bot deve ficar acima do cargo que ele atribuirá na hierarquia do servidor.

## Segurança e privacidade

- Nunca coloque o token real no GitHub, ZIP ou arquivo `.env` versionado.
- Se o token já foi publicado, regenere-o no Discord Developer Portal.
- Restrinja acesso ao repositório e ao Railway.
- Os dados de cadastro podem revelar associação política, que é dado pessoal sensível no Brasil. Antes de usar em produção, publiquem uma política de privacidade adequada, limitem o acesso aos dados, definam prazo de retenção e obtenham consentimento válido. Coletem somente o necessário.
- A exclusão pelo comando remove o cadastro do banco deste bot. Backups e cópias externas precisam ser tratados separadamente.

## Próximas etapas

Esta é a primeira versão. Recursos como eleições/votações, diretoria, recrutamento com etapas, tickets e painéis adicionais podem ser adicionados após definirmos as regras e os cargos/canais do servidor.
