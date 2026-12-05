# Aether Plugins

Catálogo de plugins do AetherMoments/senzuafk para exteraGram.

- **Repositório:** https://github.com/senzuafk/aether-plugin-store
- **Índice:** `extera-plugins.json`

## Como publicar

```bash
cd aether-plugin-store
git init -b main          # se ainda não existir
git remote add origin git@github.com:senzuafk/aether-plugin-store.git
git add .
git commit -m "plugins: primeira publicação"
git push -u origin main
```

O workflow `.github/workflows/index.yml` regenera o índice a cada push em `plugins/`.

## Como instalar no exteraGram

- **Catálogo nativo:** Configurações → Plugins → catálogo → adicionar repositório →
  `https://github.com/senzuafk/aether-plugin-store`
- **Plugin Hub:** instale `plugin_hub.eaf`; a URL padrão do catálogo já aponta para
  `https://raw.githubusercontent.com/senzuafk/aether-plugin-store/main/extera-plugins.json`

## Atualizar um plugin

1. Copie o novo build para `plugins/<id>/`.
2. Rode `python3 build_index.py` (ou só faça push e deixe o Actions regenerar).
3. Suba a versão no `metainfo.yml` do plugin antes de gerar o build.

## Conteúdo

| Plugin | Arquivo |
|---|---|
| Plugin Hub | `plugins/plugin_hub/plugin_hub.eaf` |
| Call Peek | `plugins/call_peek/call_peek.eaf` |
| Media Downloader | `plugins/media_downloader/media_downloader.eaf` |
| Chats Recentes | `plugins/recent_chats/recent_chats.elyx` |
| Forward Select All | `plugins/forward_select_all/forward_select_all.eaf` |

O Ghost Mode Plus (`ghost_mode_plus`) fica de fora deste catálogo.
