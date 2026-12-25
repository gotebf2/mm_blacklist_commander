# mm_blacklist_commander

Módulo do ModManager para servidores de **Battlefield 2** que impede jogadores de uma lista de ficarem no cargo de Commander. Útil contra quem costuma pegar o cargo e ficar inativo.

*[English below](#english)*

## O que faz

Quando um jogador da lista assume o comando, a pé ou em veículo, o módulo:

1. mata o jogador;
2. remove o cargo;
3. mostra um aviso no HUD dele;
4. anuncia a remoção no chat.

O módulo **não detecta inatividade**: só age sobre quem está na lista.

## Requisitos

- Servidor de Battlefield 2 com ModManager 1.6 ou superior.
- Opcional: um módulo `mm_admin_core` com `doKillPlayer()` que aceite o objeto do jogador. Ele **não está incluído** aqui. Sem ele, o módulo aplica dano direto.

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
4. Reinicie o servidor. Trocar de mapa não basta.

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
- Sem o `mm_admin_core`, o dano direto atinge o veículo inteiro e pode matar outros ocupantes.

---

## English

ModManager module for **Battlefield 2** servers that keeps listed players out of the Commander role. When a listed player takes command, on foot or in a vehicle, the module kills them, removes the role, warns them on the HUD and announces it in chat. It does not detect inactivity.

**Install**

1. Copy `admin/modules/mm_blacklist_commander.py` to `admin/modules/` in your server root (the folder that contains `admin` and `mods`).
2. Copy `mods/bf2/settings/no_commanders.example.txt` to `mods/bf2/settings/no_commanders.txt` and edit it.
3. Add `modmanager.loadModule "mm_blacklist_commander"` to `mods/bf2/settings/modmanager.con`.
4. Restart the server.

**List format:** `PID<TAB>NICK`, one player per line, nick without the clan tag. A player is matched by PID **or** nick; use PID `0` to match by nick only. List changes need no restart.

**Requirements:** ModManager 1.6+. A `mm_admin_core` module whose `doKillPlayer()` accepts a player object is optional and not included; without it, damage is applied directly, which in a vehicle can kill the other occupants.

Tested on a live server with Battlefield 2 only.
