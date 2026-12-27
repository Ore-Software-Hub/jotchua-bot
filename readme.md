# Jotchua-Bot

Jotchua é um cachorrinho muito feio porém ele chega a ser fofo. Pensando nisso ele é o rosto do Jotchua-Bot, um bot para o [Discord](https://discord.com).

<img src="assets/jot.svg" style="border-radius: 50%; width: 100px"/>

Feio e Fofo!

### Preparação

O bot utiliza `discord.py` para os comandos do Discord, PyMongo para armazenar XP no MongoDB, `aiohttp` para consultar imagens e `python-dotenv` para carregar a configuração do arquivo `.env`.

#### Documentação

É possível encontrar a documentação a seguir:

-   [Documentação](https://discordpy.readthedocs.io/en/stable/) do DiscordPy
-   [Documentação](https://pymongo.readthedocs.io/en/stable/) do Pymongo

## Instalação

> [!IMPORTANT]
> Use a versão de Python indicada no `Pipfile` (atualmente 3.14.6), Pipenv e uma instância do MongoDB. O Docker Compose incluído pode iniciar o banco localmente.

Para executar a instalação dos pacotes necessários para o funcionamento do sistema, primeiro verifique se o `pipenv` está instalado.

```
pipenv --version
```

Instale as dependências a partir do lockfile:

```
pipenv sync
```

Copie o exemplo de configuração no PowerShell e preencha suas credenciais:

```powershell
Copy-Item .env.sample .env
```

Para usar o MongoDB local definido no projeto:

```powershell
docker compose up -d mongo
```

Com o banco disponível e o `.env` configurado, inicie o bot:

```
pipenv run python main.py
```

# Documentação

O catálogo de comandos fica em [docs/index.html](docs/index.html). Para visualizá-lo localmente:

```powershell
pipenv run python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Abra `http://127.0.0.1:8000` no navegador. O site usa arquivos estáticos e não precisa do bot em execução.

### Publicação no GitHub Pages

O workflow [pages.yml](.github/workflows/pages.yml) publica apenas o conteúdo de `docs/`.
Ele executa em pushes na `main` quando pelo menos um arquivo em `docs/**` é alterado.
Mudanças somente no código do bot, no README ou no próprio workflow não iniciam a publicação.

No repositório, em **Settings → Pages → Build and deployment → Source**, selecione **GitHub Actions**.
Essa seleção substitui a publicação por branch e permite que o filtro de caminhos do workflow controle os deploys.
Veja a [configuração de workflows para Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

> [!NOTE]
> Os comandos são comandos de barra do Discord: digite `/` para selecioná-los. 😊

### Configuração e execução

Copie `.env.sample` para `.env` e preencha as credenciais do Discord e do MongoDB.
O exemplo usa `DEBUG=false`, que seleciona `BOT_TOKEN`. Para separar o token de desenvolvimento, adicione `BOT_TOKEN_DEV` ao `.env` e altere para `DEBUG=true`.
`DB_NAME` define o banco (padrão: `jotchua_bot`) e `DB_AUTH_SOURCE` define o banco de autenticação (padrão: `admin`).
Com o Docker Compose incluído, use `DB_SERVER=localhost:27017`. Preencha `DB_USER` e `DB_PASS` com as credenciais usadas pelo serviço MongoDB.
As variáveis já definidas no ambiente têm prioridade sobre o `.env`.
Ative os intents **Server Members** e **Message Content** no portal do Discord, conforme os intents usados pelo bot.
Convide a aplicação com os escopos `bot` e `applications.commands` e permita ao bot ver o canal, enviar mensagens e incorporar links onde os comandos serão usados.

O serviço opcional `mongo-express` pode ser iniciado com `docker compose up -d mongo-express` após definir `ME_USER` e `ME_PASS` no `.env`.

Os logs do bot, do Discord e dos serviços usam `logging`, com a configuração padrão do `discord.py`.
Falhas de inicialização são registradas e propagadas; falhas durante comandos recebem uma resposta de erro sem responder novamente à interação inicial.

### Comandos disponíveis

Os comandos são organizados por responsabilidade nos cogs de `src/comandos`:

| Grupo | Arquivo | Comandos |
| --- | --- | --- |
| Informações | `information.py` | `/ping`, `/membros`, `/info` |
| Diversão | `fun.py` | `/decida`, `/dado` |
| Social | `social.py` | `/abracar`, `/tapa` |
| Ranking | `ranking.py` | `/rank` |

Os grupos organizam os módulos internamente. Os comandos continuam sendo chamados diretamente, como `/tapa` e `/dado`.

| Comando | Uso e validação |
| --- | --- |
| `/ping` | Exibe a latência do bot. |
| `/membros` | Lista os membros do servidor, dividindo listagens longas em mensagens. |
| `/info [user]` | Exibe o avatar e o tempo no servidor de você ou do membro informado. |
| `/decida choices` | Escolhe entre opções separadas por `ou`; opções vazias são rejeitadas. |
| `/dado [dice]` | Usa `1d6` por padrão; aceita `XdY`, com 1 a 100 dados e 1 a 100000000 lados. Resultados longos são divididos em mensagens. |
| `/abracar user` | Abraça o membro informado com uma imagem da API. |
| `/tapa user` | Dá um tapa no membro informado com uma imagem da API. |
| `/rank` | Exibe o ranking de XP, inclusive em servidores com menos de três usuários cadastrados. |

`/membros`, `/info`, `/abracar`, `/tapa` e `/rank` estão disponíveis apenas em servidores.
As mensagens e frases existentes dos comandos foram mantidas; novas respostas cobrem entradas inválidas e falhas dos serviços.

### Serviços externos

O `ImageService`, em `src/services/images.py`, compartilha uma única sessão `aiohttp` criada na inicialização e encerrada junto com o bot.
O timeout padrão é de 10 segundos no total, 3 para conexão e 5 para leitura.
O serviço aceita JSON com o campo `url` ou respostas diretas `image/*`, como o GIF de `/tapa`; neste caso usa a URL final da resposta, incluindo redirecionamentos, sem tentar ler JSON.
Respostas HTTP com erro, problemas de conexão, JSON inválido, ausência de `url` e URLs inválidas são registrados e usam uma imagem alternativa.
Configure `IMAGE_FALLBACK_URL` com uma URL HTTP(S) direta de imagem; o serviço também aceita um fallback por chamada.
O fallback é usado diretamente, sem uma requisição adicional ou tentativa de interpretá-lo como JSON.

As operações síncronas do PyMongo são executadas em threads com `asyncio.to_thread`, fora do event loop.
O cadastro e as atualizações de XP são serializados por servidor para preservar os dados durante mensagens simultâneas.

### Verificação

Após instalar as dependências, verifique a sintaxe dos módulos sem iniciar o bot:

```powershell
pipenv run python -m compileall -q main.py config.py src
```

As extensões de `src/comandos` são carregadas na inicialização conforme a lista `cogs` de `main.py`.

### Adicionar comandos

Escolha o cog conforme a responsabilidade do comando: consultas em `information.py`, brincadeiras em `fun.py`, interações entre membros em `social.py` e classificação por XP em `ranking.py`.
Ao criar uma categoria, forneça a função assíncrona `setup(bot)` e registre o módulo na lista `cogs` de `main.py`.
Atualize este catálogo e o site em `docs/` junto com a mudança.

### Comando desatualizado no Discord

Reinicie o bot após alterar os comandos. A inicialização carrega os quatro cogs e sincroniza os oito comandos com o Discord.
Se o cliente ainda mostrar uma versão antiga, recarregue o Discord e selecione o comando novamente no menu `/`.
Confira os logs de sincronização caso o problema continue.
