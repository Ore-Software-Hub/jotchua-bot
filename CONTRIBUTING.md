# Boas vindas ao Guia de Contribuição do Jotchua-Bot!

Primeiramente muito obrigado pelo interesse em contribuir com o Jotchua-Bot, esse é um projeto pessoal que está se provando cada vez mais divertido de desenvolver.

Qualquer contribuição feita neste repositório, irá fazer muita diferença no bot.

## Se liga
> [!NOTE]
> Este é um projeto público, porém é pessoal. As contribuições feitas nesse projeto passarão por revisão antes de serem aprovadas, podendo ser descartadas.

## Contribuindo

### issues

Caso você encontre algum erro no bot ou na documentação, ou então teve uma ideia divertida para adicionar às habilidades do bot, poderá criar uma issue com confiança.

Mas fique atento, antes de criar uma issue, [verifique](https://github.com/Ore-Software-Hub/jotchua-bot/issues) se já não existe uma issue criada, assim você evita duplicidades.

#### resolvendo issues
Se você encontrar uma issue e acha que pode resolvê-la, sinta-se livre para abrir um PR com a correção ou implementação.

### Organização dos comandos

Os cogs ficam em `src/comandos`:

| Categoria | Módulo | Responsabilidade |
| --- | --- | --- |
| Informações | `information.py` | Consultas sobre o bot, o servidor e os membros. |
| Diversão | `fun.py` | Escolhas aleatórias e dados. |
| Social | `social.py` | Ações entre membros, como abraços e tapas. |
| Ranking | `ranking.py` | Classificação por participação e XP. |

Novas extensões precisam de `async def setup(bot)` e de um registro na lista `cogs` de `main.py`.
Preserve as validações e restrições de servidor ao mover um comando de categoria.
Os cogs organizam o código; comandos continuam com nomes diretos, como `/tapa`.

### Verificação e documentação

Instale as dependências com `pipenv sync` e verifique a sintaxe:

```powershell
pipenv run python -m compileall -q main.py config.py src
```

Ao alterar comandos, atualize as descrições, os argumentos, os exemplos e as categorias em `readme.md` e `docs/index.html`.
Confira a navegação entre as quatro categorias em telas grandes e pequenas. As contagens exibidas são calculadas a partir dos comandos documentados.

Para visualizar o site localmente:

```powershell
pipenv run python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

