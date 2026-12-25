# Changelog

## 1.6
- Nova opção `killMode`: `0` só remove o cargo, para quem não tem o `mm_admin_core`.

## 1.5
- Modo `debug`: mostra cada passo no chat (desligado por padrão).
- Confere se o cargo foi mesmo removido antes de anunciar.
- A trava contra reentrada é sempre liberada, mesmo em caso de erro.

## 1.4
- Passa o objeto do jogador ao `mm_admin_core`, sem busca por nome.

## 1.3
- Corrigida a identificação por nick (tag do clã e espaço inicial).
- Aceita linha contendo só o nick e arquivo UTF-8 com BOM.
- Cooldown gravado antes da punição, evitando kills repetidos.
- `checkInterval` agora vale em todas as verificações.
- Erro de leitura da lista é registrado no log.
- O arquivo só é lido quando necessário.
- O timer é destruído no `shutdown()`.

## 1.2
- Versão inicial deste histórico.
