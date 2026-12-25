# mm_blacklist_commander

Módulo do ModManager para servidores de **Battlefield 2** que impede jogadores de uma lista de ficarem no cargo de Commander. Útil contra quem costuma pegar o cargo e ficar inativo.

*[English below](#english)*

> [!IMPORTANT]
> **Você não tem o `mm_admin_core`? Faça esta edição antes de usar.**
>
> O `mm_admin_core` é um módulo privado, **não está incluído** aqui e não é distribuído pelo autor. Sem ele, abra `admin/modules/mm_blacklist_commander.py`, procure `killMode` em `configDefaults` e troque:
>
> ```python
> 'killMode': 1,
> ```
>
> por:
>
> ```python
> 'killMode': 0,
> ```
>
> Assim o módulo **só remove o cargo**, avisa o jogador e anuncia no chat, sem matar ninguém e sem depender de outro módulo.

## O que faz

Quando um jogador da lista assume o comando, a pé ou em veículo, o módulo:

1. mata o jogador (só com `killMode` em `1`);
2. remove o cargo;
3. mostra um aviso no HUD dele;
4. anuncia a remoção no chat.

O módulo **não detecta inatividade**: só age sobre quem está na lista.

## Requisitos

- Servidor de Battlefield 2 com ModManager 1.6 ou superior.
- `mm_admin_core`, somente para o kill. Sem ele, use `killMode` em `0` (veja o aviso acima).

## Instalação

As pastas deste repositório são as mesmas do servidor. A **pasta raiz** é a que contém `admin` e `mods`, por exemplo `C:\Program Files (x86)\EA Games\Battlefield 2 Server`.

```
Battlefield 2 Server/
├── admin/
│   └── modules/
│       └── mm_blacklist_commander.py   <- módulo
└── mods/
    └── bf2/
        └── settings/
            ├── modmanager.con          <- já existe; adicionar 1 linha
            └── no_commanders.txt       <- lista de jogadores
```

1. Copie `mm_blacklist_commander.py` para `admin/modules/`, junto dos outros módulos `mm_*.py`.
2. Copie `no_commanders.example.txt` para `mods/bf2/settings/`, **renomeie para `no_commanders.txt`** e edite a lista.
3. Abra `mods/bf2/settings/modmanager.con` e adicione, junto das outras linhas `loadModule`:
   ```
   modmanager.loadModule "mm_blacklist_commander"
   ```
4. **Sem o `mm_admin_core`?** Mude `killMode` para `0` no módulo.
5. Reinicie o servidor. Trocar de mapa não basta.

No Windows, confira se os arquivos não ficaram com extensão dupla, como `.py.txt` ou `.txt.txt`.

## Formato da lista

`PID<TAB>NICK`, um jogador por linha. Linhas iniciadas por `#` são ignoradas.

| Linha | Quem é punido |
|---|---|
| `100000001<TAB>ExampleNick` | Quem tiver esse PID **ou** esse nick |
| `100000001` | Só quem tiver esse PID |
| `0<TAB>ExampleNick` | Quem tiver esse nick |

Escreva o nick **sem a tag do clã**. Maiúsculas e minúsculas não fazem diferença. Mudanças na lista valem sem reiniciar o servidor.

## Configuração

Valores em `configDefaults`, no início do módulo:

| Opção | Padrão | Descrição |
|---|---|---|
| `checkInterval` | `1.5` | Segundos entre as verificações |
| `resignCooldown` | `3.0` | Segundos mínimos entre punições do mesmo jogador |
| `killMode` | `1` | `1` mata via `mm_admin_core` e remove o cargo; `0` só remove o cargo |
| `debug` | `0` | `1` mostra cada passo no chat |

## Não funcionou?

Mude `debug` para `1`, reinicie o servidor, dê spawn e pegue o comando.

| Chat | Significado |
|---|---|
| Nenhuma linha `[debug]` | O módulo não está carregado; confira o `modmanager.con` |
| `lista=0` com `erro=...` | A lista não foi encontrada ou lida |
| `bate=False` | O PID e o nick não estão na lista |
| `setTeam NAO removeu o cargo` | A troca de time não tirou o cargo |

## Limitações

- Testado em servidor real apenas com Battlefield 2. O caminho da lista está fixo em `mods/bf2`; em outros jogos ou mods, altere `BLACKLIST_FILE`.
- Com `killMode` em `1` e sem o `mm_admin_core`, o módulo tenta dano direto. Isso não foi testado em servidor real e, em veículo, pode matar outros ocupantes. Use `0`.

## Autor

**SwitchGunner**, com suporte de IA (Claude, da Anthropic).

---

## English

ModManager module for **Battlefield 2** servers that keeps listed players out of the Commander role. When a listed player takes command, on foot or in a vehicle, the module kills them (only with `killMode` `1`), removes the role, warns them on the HUD and announces it in chat. It does not detect inactivity.

> [!IMPORTANT]
> **No `mm_admin_core`? Make this edit first.** It is a private module, not included here and not distributed by the author. Open `admin/modules/mm_blacklist_commander.py`, find `killMode` in `configDefaults` and change `1` to `0`. The module will then only remove the role, warn the player and announce it, with no kill and no dependency on other modules.

**Install**

1. Copy `admin/modules/mm_blacklist_commander.py` to `admin/modules/` in your server root (the folder that contains `admin` and `mods`).
2. Copy `mods/bf2/settings/no_commanders.example.txt` to `mods/bf2/settings/no_commanders.txt` and edit it.
3. Add `modmanager.loadModule "mm_blacklist_commander"` to `mods/bf2/settings/modmanager.con`.
4. Without `mm_admin_core`, set `killMode` to `0`.
5. Restart the server.

**List format:** `PID<TAB>NICK`, one player per line, nick without the clan tag. A player is matched by PID **or** nick; use PID `0` to match by nick only. List changes need no restart.

**Requirements:** ModManager 1.6+. `mm_admin_core` is needed only for the kill. With `killMode` `1` and no `mm_admin_core`, the module falls back to direct damage, which is untested on a live server and can kill other vehicle occupants.

Tested on a live server with Battlefield 2 only.

**Author:** SwitchGunner, with AI assistance (Claude, by Anthropic).
