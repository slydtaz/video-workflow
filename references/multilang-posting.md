# Modo automático — geração em múltiplas línguas + postagem

Objetivo: a partir de UM short aprovado, gerar automaticamente versões localizadas (VO + legendas + título/descrição) e publicar em cada conta/idioma, sem refazer a animação.

## 1. Quando ativar
- Pedido explícito: "posta em várias línguas", "versão em inglês/espanhol", "multi-language", "dubla e posta".
- Ou no modo AUTÔNOMO + PUBLISH com conta nomeada: gerar `pt-BR` (master) + idiomas-alvo padrão (`en`, `es`) e publicar (se o usuário autorizou publicação; caso contrário perguntar "posto? em quais idiomas/contas?").
- Idiomas prioritários (ordem): `pt-BR`, `en`, `es`, `id`, `hi`, `fr`, `de`, `ar`, `ja`. Confirmar com o usuário se ele citou idiomas específicos.

## 2. Arquitetura: master limpo → N versões
1. **Master visual limpo**: renderizar o vídeo SEM legendas embutidas (`captions=false`/prop `showCaptions={false}`) e SEM textos que mudam por idioma (ou usar `locale` prop para on-screen words). HUD, marca, números e arte ficam iguais em todos os idiomas.
   - Em Remotion 3D: adicionar prop `captionsEnabled`/`locale`; para multi-língua é mais simples renderizar o master sem `WordCaptions` e queimar legendas por idioma com `ffmpeg-skill caption.py` (evita re-render 3D por idioma).
2. **Tradução do roteiro**: para cada idioma, traduzir as falas com V01/V05/V03 (DeepSeek/GLM/Kimi permitidos) mantendo: números, nomes próprios, hashtags, tamanho aproximado (para caber no timing) e tom emocional; salvar `script_<lang>.txt` + `captions_<lang>.srt`.
3. **Voz por idioma** (escolher 1):
   - **TTS multilíngue (recomendado, grátis no plano free)**: `elevenlabs.creative_generate_speech` com `model_id: "eleven_multilingual_v2"` (ou `eleven_v3`) e a MESMA `voice_id` (Pedro ou voz escolhida) para manter identidade — o modelo fala o texto traduzido no idioma alvo. Gerar 1 cue por frase, baixar `public/audio/<lang>/vo1..N.mp3`.
   - **Dublagem (se disponível no plano)**: `creative_generate_in_flow` com `node_type: "dubbing-video"` / `model_id: "dubbing_v2_5_video"` ou `dubbing_v2_audio` (verificar `creative_get_flow_node_types` e créditos com `estimate_only` antes).
   - **Voz local grátis** (fallback): SAPI só tem vozes instaladas (pt-BR/en-US); usar apenas para rascunho.
   - Dizer ao usuário qual `voice_id`/modelo foi usado por idioma.
4. **Timing das legendas por idioma**: a duração da VO muda por idioma. Recalcular tempos por cue: usar duração real de cada arquivo de VO (`ffprobe`), `start` do cue = janela do shot + 0.2s, `end` = start + dur; distribuir palavras proporcionalmente (mesma lógica de `buildWordCues`). Para SRT: `ffmpeg-skill caption.py --text cues.txt --write-srt captions_<lang>.srt` ou gerar SRT direto.
5. **Áudio por idioma**: reutilizar a MESMA trilha e SFX do master; trocar apenas a VO:
   - `ffmpeg`/script: vozes `<lang>` nos starts + trilha 0.16 + SFX (reuso de `build_mix.py` parametrizado por idioma) → `mix_<lang>.wav`; `loudnorm=I=-14.5:TP=-1.5`.
6. **Legendas queimadas por idioma**: `ffmpeg-skill caption.py clean_master.mp4 --srt captions_<lang>.srt --platform shorts --font "Segoe UI" --size 18 --bold --color FFFFFF --outline-color 000000 --outline 3 --highlight-color FFD200 --animate pop` → vídeo legendado; então trocar o áudio: `ffmpeg -i legendado.mp4 -i mix_<lang>.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/final_<lang>.mp4`.
   - Alternativa: se as legendas já são DOM no Remotion, renderizar o master uma vez por idioma com `captionsText[lang]` (mais caro; evitar para 3D).
7. **Metadados localizados**: `out/meta_<lang>.json` com título (≤60 chars), descrição, hashtags locais, `defaultAudioLanguage` (ex.: `en`, `es-419`, `pt-BR`), créditos. Traduzir com V01 mantendo o título curto e com número/gancho.
8. **Thumbnail**: normalmente a mesma (texto mínimo/HUD); se a thumb tiver texto, gerar variante localizada por idioma.

## 3. Postagem automática (gate: OAuth + conta/ordem)
- **YouTube** (MCP `youtube-studio`, 1 upload por idioma; cota 10.000 u/dia ≈ 6 uploads/dia):
  - `youtube_upload_video({ file: "out/final_<lang>.mp4", title: meta.title, description, tags, category_id: "24"/"28", privacy_status: "public"|"unlisted"|"scheduled", ... })`
  - `youtube_set_thumbnail({ video_id, file: "out/thumbnail.jpg" })`
  - Opcional: título/descrição localizados no mesmo vídeo via `youtube_update_video`/localizations; para canais por idioma, subir em cada canal.
  - Registrar `video_id`/URL em `out/publish-log.md`.
- **Postiz CLI** (TikTok, Instagram, YouTube e +29):
  - `postiz auth:status` → `postiz integrations:list` (descobrir IDs das contas por plataforma/idioma).
  - `postiz upload out/final_<lang>.mp4` → mídia; criar post por idioma/conta; TikTok `content_posting_method: "DIRECT_POST"`; agendar stagger (ex.: 1 a cada 12–24 h) para não floodar; limite 90 req/h.
  - Registrar IDs/links em `out/publish-log.md`.
- **Regras**: nunca publicar sem conta nomeada/ordem explícita; nunca postar/apagar sem permissão; verificar OAuth antes (`youtube_auth_status`, `postiz auth:status`); segredos nunca no chat.
- **Idioma do post**: para Shorts, o áudio dublado costuma valer mais que só legenda; para YouTube longo, preferir áudio localizado + título/descrição localizados.

## 4. Estrutura de arquivos
```
out/
  clean_master.mp4
  final_pt-BR.mp4
  final_en.mp4
  final_es.mp4
  captions_pt-BR.srt, captions_en.srt, ...
  meta_pt-BR.json, meta_en.json, ...
  publish-log.md
public/audio/<lang>/vo1..N.mp3
```
- Scripts: `build_mix.py --lang <lang>` (ou gerar `mix.wav` por pasta de idioma); `caption.py` do ffmpeg-skill; `youtube-studio` MCP / `postiz` CLI.
- Testar 1 idioma (`en`) ponta a ponta antes de rodar os demais.

## 5. Checklist multilíngue
- [ ] Master limpo (sem legenda embutida) verificado.
- [ ] Tradução revisada (nomes/números/hashtags preservados; sem invenção).
- [ ] VO gerada em cada idioma com mesma voz/modelo; duração conferida por cue; mix −14,5 LUFS TP ≤ −1.
- [ ] Legendas por idioma re-temporizadas e queimadas (ou soft track); safe zone shorts.
- [ ] Metadados localizados (título ≤60 chars, descrição, hashtags).
- [ ] Thumbnail ok (ou variante localizada).
- [ ] Publicação só com OAuth + conta/ordem; log de IDs/links; nada apagado sem ordem.
