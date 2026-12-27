# Jotchua-Bot

Jotchua é um cachorrinho muito feio porém ele chega a ser fofo. Pensando nisso ele é o rosto do Jotchua-Bot, um bot para o [Discord](https://discord.com).

<img src="assets/jot.svg" style="border-radius: 50%; width: 100px"/>

Feio e Fofo!

### Preparação

Este projeto utiliza como base a biblioteca [Discord](https://discord.com) como base para o servidor. Utiliza também as bibliotecas [Pymongo](https://pypi.org/project/pymongo/) para abrir conexões com o banco de dados.

#### Documentação

É possível encontrar a documentação a seguir:

-   [Documentação](https://discordpy.readthedocs.io/en/stable/) do DiscordPy
-   [Documentação](https://pymongo.readthedocs.io/en/stable/) do Pymongo

## Instalação

> [!IMPORTANT]
> Para executar este projeto, verifique os requisitos de instalação presentes no arquivo `Pipfile`. Este projeto utiliza a instalação a partir do [Pipenv](https://github.com/pypa/pipenv?tab=readme-ov-file#installation).

Para executar a instalação dos pacotes necessários para o funcionamento do sistema, primeiro verifique se o `pipenv` está instalado.

```
pipenv --version
```

Caso esteja instalado em sua máquina poderá prosseguir com a instalação das dependências

```
pipenv install
```

após executar a instalação, execute o código abaixo para iniciar o servidor

```
pipenv run python main.py
```

# Documentação

A documentação do Jotchua-Bot poderá ser encontrada [neste link](https://pedrozle.github.io/jotchua-bot/), mas abaixo é possível conhecer os comando básicos:

> [!NOTE]  
> Os comandos são comandos de barra do Discord: digite `/` para selecioná-los. 😊

### Configuração e execução

Copie `.env.sample` para `.env` e preencha as credenciais do Discord e do MongoDB.
`DEBUG=true` seleciona `BOT_TOKEN_DEV`; `DEBUG=false` seleciona `BOT_TOKEN`.
`DB_NAME` define o banco (padrão: `jotchua_bot`) e `DB_AUTH_SOURCE` define o banco de autenticação (padrão: `admin`).
Ative os intents **Server Members** e **Message Content** no portal do Discord, conforme os intents usados pelo bot.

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
