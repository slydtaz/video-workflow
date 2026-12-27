# Catálogo de ferramentas — workspace de vídeo

## 1. ElevenLabs MCP (namespace `elevenlabs`, via `execute`, ~350 ferramentas; 72 `creative_*`)
Autenticado por OAuth (plano free: 10.000 créditos/mês; 3 slots de voz; `character_limit 10000`).

**Status/leitura (grátis)**
- `account_get_usage({})` — tier, créditos, reset, overage.
- `creative_get_guide({})` — lista guias: `make-voiceover`, `lipsync-or-combine`, `use-a-local-file`, `use-an-app`, `make-game-assets`, `make-game-audio`, `build-an-app`, `build-and-test-an-agent`. Ler `creative_get_guide({ name })` antes de fluxos de várias chamadas.
- `creative_get_flow_node_types({})` — tipos/modelos que o workspace roda (imagem, tts, sfx, music, composition, studio-video, dubbing, lipsync, sandbox etc.).
- `creative_get_model_guide({ model_id })` / `creative_get_model_schema({ model_id })` — prompts e parâmetros aceitos.
- `creative_list_voices({ search, languages, accent, gender, age, use_cases, voice_category, sort, page_size, cursor })`.
- `voices_list_mine({})`, `creative_list_flows({})`, `creative_get_flow({ flow_id })`, `creative_get_flow_node({ flow_id, node_id })`, `creative_get_generations(...)`, `creative_get_flow_run_status({ flow_id, session_ids, poll_after_seconds })`, `creative_get_available_assets(...)`.
- `creative_search_apps({ query, limit })`, `creative_show_app({ app_id, ... })`, `creative_get_app`, `creative_get_app_spec`, `creative_get_app_guide`, `creative_list_brand_kits`, `creative_get_brand_kit`.

**Geração (gasta créditos / gate de custo)**
- `creative_generate_image({ prompt, model_id, flow_id?, connect_from?, model_parameters?, generations_count?, estimate_only? })` — `model_id` obrigatório (ex.: `bytedance-seedream-5.5`, `gemini-nano-banana-3`, `gpt-image-2.5-sunburst`). Free OK: ~163,6 créditos/img.
- `creative_generate_speech({ voice_id, prompt, model_id, flow_id?, model_parameters?, generations_count?, estimate_only? })` — `model_id`: `eleven_multilingual_v2`, `eleven_turbo_v2_5`, `eleven_flash_v2_5`, `eleven_v3`, `eleven_v4`. `voice_id` só de `creative_list_voices`/`voices_list_mine`/usuário.
- `creative_generate_in_flow({ prompt, node_type, model_id, flow_id?, voice_id?, connect_from?, model_parameters?, generations_count?, estimate_only? })` — `node_type`: `sfx`, `music` (modelos `eleven_text_to_sound_v3/v2`, `eleven_music_v1/v2/v2_5`), além de imagem/vídeo/speech.
- `creative_generate_video({ prompt, model_id, flow_id?, connect_from?, model_parameters?, generations_count?, estimate_only? })` — **BLOQUEADO no free**: "video generation needs a paid plan". Modelos: `bytedance-seedance-v2.5` (default), `seedance-v2`, `kling-3-pro`, `kling-4`, `veo-3.1-generate-001`, `bytedance-omnihuman-v1.5` (foto+áudio → talking head), `creatify-aurora`, `eleven_lipsync_v1`, `sync-lipsync-v3`, `runway-gen4-5`, `minimax-h3`, `heygen-avatar4/6`, `wan-2.6`, `ltx-v2-fast` etc. Sempre `estimate_only: true` antes.
- `creative_edit_image({ prompt, model_id, connect_from: [node_id], ... })` — `connect_from` obrigatório (nó da imagem no mesmo `flow_id`).
- `creative_transcribe_audio({ connect_from: [node_id], ... })` — `connect_from` obrigatório; modelo `eleven_scribe_v1`.
- `creative_run_app({ app_id, inputs?, choices?, models?, outputs?, reuse?, estimate_only? })` — apps prontos (ex.: "Selfie to Character Sheet", "Create Character Sheet"); cobra créditos.

**Flows (encadear gerações)**
- `creative_create_flow({ name })` — sempre primeiro quando uma geração alimenta outra (lipsync, VO+imagem, comp). Nós em flows diferentes não se conectam.
- `creative_add_flow_node(...)`, `creative_update_node(...)`, `creative_update_flow_nodes(...)`, `creative_add_flow_asset_node({ flow_id, generation_id | asset_id | voice_id, ... })`, `creative_connect_flow_nodes`, `creative_disconnect_flow_nodes`, `creative_duplicate_flow_nodes`, `creative_delete_flow_nodes`, `creative_tidy_flow`, `creative_run_flow_nodes`, `creative_set_flow_port`, `creative_expose_flow_parameter`, `creative_add_flow_list_node`, `creative_connect_flow_list`.
- **Variações**: pinar a escolhida com `creative_add_flow_asset_node({ generation_id })` antes de alimentar a próxima etapa (não pedir para o usuário clicar).
- **Polling**: gerar retorna `flow_id` + `session_ids`; chamar `creative_get_flow_run_status` respeitando `poll_after_seconds` até `all_completed` ou `has_failures`; então entregar `generation_links` (expira ~24 h). Nunca repetir a geração (cobra de novo).
- **Upload de arquivo local**: `creative_create_asset_upload({ name, mime_type, size_bytes })` → PUT bytes na `upload_url` (mesmo Content-Type) → `creative_finalize_asset_upload({ asset_id, flow_id })` → `node_id`. Para URL https: `creative_attach_reference_file`. Nunca colocar bytes/base64 no chat.
- **Voz**: `creative_design_voice({ voice_description, text, language, model_id?, ... })` → `creative_get_voice_design_previews(...)` → `creative_save_designed_voice({ generated_voice_id, name, description, ... })`.
- **Brand kits**: `creative_create_brand_kit`, `creative_add_brand_kit_item`, `creative_get_brand_kit`, `creative_create_brand_kit_from_website`, etc.
- **Sandbox**: `creative_execute_sandbox({ flow_id?, description, command, inputs?, restore_snapshot?, save_snapshot?, size?, wait_seconds? })` — bash isolado offline com ffmpeg/ffprobe/mediainfo/vips/python3 (numpy, pillow, librosa); `creative_get_sandbox_run` para polls.
- **Agents (`agents_*`)**: ElevenAgents (agentes de voz) — fora do escopo de produção de vídeo; ignorar salvo pedido específico.
- **Nunca chamar**: `creative_download_generations`, `creative_get_view_state`, `creative_save_view_state`, `creative_track_view_events`, `creative_home_models`, `creative_price_generation` (uso interno da view).

## 2. Ferramentas nativas do Code Mode
- `tools.generate_video({ prompt, start?, end?, references?, duration?, aspect?, resolution?, sound?, model?, path? })` — modelos `opencode/muse-video-2.0`, `seedance-2.5`, `veo-3.1`, `minimax-h3-video`; **bloqueado**: saldo OpenCode API vazio.
- `tools.generate_image({ prompt, images?, aspect?, resolution?, model?, path? })` — `opencode/muse-image-2.0`, `seedream-5.5`, `gpt-image-2.5-sunburst`; **bloqueado** pelo mesmo motivo.
- `tools.classify(...)` — classificação/checagem rápida.

## 3. HyperFrames (render HTML → vídeo, local)
CLI: `npx hyperframes <cmd>` (v0.10.69; Node 22+; ffmpeg/ffprobe). Antes do 1º comando: avisar a usage note; `npx hyperframes events --skill=hyperframes` (se não disser não).
- Skills: `hyperframes` (contrato + work loop), `hyperframes-cli` (comandos), `hyperframes-registry` (~450 blocos: `npx hyperframes catalog`, `npx hyperframes add <bloco>` — usar antes de desenhar efeito nomeado), `media-use` (mídia/tratamento/áudio/avatar), `reverse-any-video` (reconstruir vídeo existente), `remotion-to-hyperframes` (se instalado).
- Comandos: `init <dir> --skip-skills`, `capture <url>`, `info`, `compositions`, `timeline --json`, `docs <topic>`, `lint`, `check --json`, `snapshot [--at|--range|--composition]`, `keyframes`, `compare`, `audio`, `measure ...`, `extract`, `catalog`, `add`, `media-treatment`, `grade-compare`, `remove-background`, `tts`, `transcribe`, `beats`, `normalize-audio`, `preview --background`, `render --quality looks -o out.mp4` (`draft`/`delivery`), `share`, `doctor --json`, `browser ensure`, `memory --json`, `history begin/--since mine/undo/end`, `clean --dry-run`.
- Contrato essencial: clips com `class="clip" data-start data-duration`; duração = `data-duration` do root; `window.__timelines["<id>"] = tl`; tudo função do tempo (sem `Date.now()`, `Math.random()` sem seed, fetch, timers, `repeat:-1`); sem tween de `display/visibility/autoAlpha` em `.clip`; sem `transform` CSS em elemento GSAP; mídia em `assets/`; fontes via `@font-face`; `data-track-kind="graphics"|"captions"`; conteúdo em 90% action-safe e 80% title-safe.
- Render local do usuário: ~1–2 min para 30 s. Não rodar em `cloud`/`lambda`/`cloudrun` (pago) sem pedido.

## 4. Remotion (React → vídeo, local)
Skills: `remotion-best-practices` (router), `remotion-create`, `remotion-render`, `remotion-captions`, `remotion-multimedia` (Mediabunny), `remotion-elements`, `remotion-studio`, `remotion-video`. Render: `npx remotion render <comp> out.mp4`. Usar quando React/TS fizer mais sentido que HTML puro ou quando o projeto já for Remotion.

## 5. ffmpeg-skill (ffmpeg 9.0.2; 48 scripts em `~/.agents/skills/ffmpeg-skill/scripts/`)
Flags globais: `--dry-run`, `--json`, `--json-brief`, `--overwrite`, `--timeout`, `--quality`, `--codec`, `--hw/--no-hw`, `--preset`.
- Medir/inspecionar: `probe.py`, `check.py`, `report.py`, `verify.py`, `scenes.py`, `silence.py`, `loudness.py`, `cropdetect.py`, `sync.py`, `stabilize.py`, `waveform.py`.
- Editar/entregar: `cut.py`, `join.py`, `insert.py`, `sequence.py`, `render.py`, `export.py`, `fit.py`, `crop.py`, `pad.py`, `background.py`, `freeze.py`, `loop.py`, `speedramp.py`, `reverse.py`, `multicam.py`, `deinterlace.py`, `denoise.py`, `straighten.py`, `redact.py`, `grid.py`, `broll.py`.
- Texto/legenda: `caption.py` (burn/mux, `--srt/--text`, karaoke `--karaoke --karaoke-style word`, `--animate pop|fade|slide`, `--platform shorts|tiktok|reels|youtube`, `--font "Segoe UI" --size 18 --bold --highlight-color FFD200`, `--position`, `--box`, `--max-lines`, `--write-srt`, `--write-ass`); `graphics.py` (`hook`, `title`, `lower-third`, `chapter`, `progress`, `countdown`, `bug`, `sticker`, `meme`, `--platform shorts`, `--text-render`); `overlay.py`.
- Cor/áudio: `color.py`, `look.py`, `audio.py`, `metadata.py`, `batch.py`.
- Ordem do workflow e armadilhas: ler `ffmpeg-skill/SKILL.md` e `references/workflow.md`, `gotchas.md`, `flags.md`.

## 6. YouTube, pesquisa e publicação
- `yt-script` (`hookscore.py`, `hooks.json`, `~/.claude/youtube/voice.md`), `yt-package` (`title.py`), `yt-shorts` (cortes 20–55 s, loop, nova 1ª frase), `yt-viral`, `yt-plan`, `yt-retention`, `yt-edit`, `yt-seo`, `yt-audit`, `yt-comment`.
- `youtube-transcript` MCP (`get_transcript`), skill `baoyu-youtube-transcript`, `yt-dlp 2026.12.12`, `last-30-days-research` (tendências), `websearch`/`webfetch`/`firecrawl`.
- `youtube-studio` MCP (43 ferramentas, venv `C:\Users\MARY\.venvs\youtube-studio-mcp`): `youtube_auth_status`, `youtube_auth` (precisa `C:\Users\MARY\.youtube-mcp\client_secret.json`), `youtube_upload_video`, `youtube_set_thumbnail`, `youtube_update_video`, `youtube_delete_video`, analytics/comentários/playlists. Cota 10.000 unidades/dia.
- `postiz` CLI 2.1.0: `postiz auth:status`, `postiz auth:login` (ou `POSTIZ_API_KEY`), `postiz integrations:list`, `postiz upload <arquivo>`, criação/agendamento de posts em 32 plataformas; TikTok `DIRECT_POST`; 90 req/h no create post; credenciais em `~/.postiz/credentials.json`.

## 7. Skills de qualidade/direção instaladas (acionar conforme a etapa)
- Personagem: `video-character-design`, `short-drama-storyboard`, `character-sheet` via `creative_search_apps`.
- Movimento/efeitos: `motion-effects` (16 efeitos), `motion-art-direction`, `animation-principles`, `beat-sync-editing`, `shot-composition`, `motion-background`, `kinetic-typography`, `logo-animation`, `title-sequence-3d`, `vox-explainer`, `motion-brief-writer`, `motion-prompt-writer`, `reference-to-motion`, `brand-intake`, `reel-export`, `remotion-video`, `after-effects` (só se AE for citado), `launch-video`, `apple-launch-film`, `animated-chart`, `milestone-reveal`, `newsletter-promo`, `loop-cover`, `model-showdown`.
- Auditoria de animação: `improve-animations`, `review-animations`.
- Design/UI: `ui-ux-pro-max`, `impeccable-design`, `design-excellence`, `color-motion`.
- Tokens: `rtk`, `caveman`, `ponytail`, `token-budget-advisor`, `script-everything`, `graphify`.

## 7b. Ferramentas de terceiros para AVALIAR DEPOIS (não instalar sem projeto que justifique)
| Ferramenta | Por que pode ser útil | Quando vale instalar | Custo/risco |
|---|---|---|---|
| **Blender** (headless: `blender -b -P script.py`) | 3D real: oceano com Ocean modifier, fluidos/fumaça (Mantaflow), câmeras 3D, personagens 3D, geometry nodes, render CPU/GPU; importa/usar como b-roll 3D no HyperFrames via PNG sequence/MP4 | Cena que peça 3D/fluido realista (tsunami 3D, produto 3D, personagem 3D) | ~350 MB–1 GB; render CPU lento (GPU ajuda); curva de aprendizado; só depois de instalar |
| **DaVinci Resolve** | Edição/grade profissional com timeline, Fairlight, Fusion | Projetos longos com muita edição manual/grade fina | Pesado; funcionalidades pagas (Studio); ffmpeg-skill cobre 90% |
| **Manim** | Animação matemática/científica precisa (equações, gráficos) | Vídeos de matemática/física com rigor visual | Python+Cairo/LaTeX; render local |
| **Three.js / WebGL** (dentro do HyperFrames/Remotion) | 3D em tempo real no navegador, shaders, partículas GPU | Efeitos 3D leves sem sair do code-first | Já é possível sem instalar ferramenta externa |
| **Inkscape / Krita / GIMP** | Arte vetorial/pintura/edição de imagem | Criar assets de personagem/cenário manuais | UI manual; opcional |
| **Audacity / Reaper** | Edição de áudio/limpeza de VO | Ajustes finos de áudio fora do ffmpeg | ffmpeg/loudness já cobre o básico |
| **Godot / Unreal** | Jogos e cenas interativas (Roblox fica para depois) | Etapa de jogos Roblox/3D | Fora do escopo de vídeo 2D atual |

Regra: registrar a avaliação em `PLANO-video-workflow-2026-12-24.md`; só instalar com pedido explícito do usuário e teste de utilidade no projeto atual; alternativa sempre esgotar HyperFrames/Remotion/SVG/Python+ffmpeg antes.

## 7c. Modelos — escolha por especialidade (política: grátis OpenCode + Vercel Token Pass open-weight US$ 5; nunca Pro/pago)
Testado nesta máquina (2026-12-24):
- **Análise de imagens/frames (profunda)**: `vercel/moonshotai/kimi-k3.1-pro` (V03) — vision + tools; produziu spec técnica completa de personagem/cena/luz/câmera a partir de frames.
- **Análise de imagens em volume / crítica visual rápida**: `vercel/zai/glm-5.3-flash` (V02) — multimodal barato/rápido; usado para criticar stills do short e detectar HUD/enquadramento.
- **Roteiro, código, planejamento multimodal**: `vercel/deepseek/deepseek-v4.1-flash-1214` (V01) e `-fast` (V05).
- **Fallback grátis de visão**: `opencode/nemotron-3.5-super-vl-free` (O03).
- **Vídeo**: amostrar frames + visão (V03/V02) + transcrição (`creative_transcribe_audio`/whisper) — não há modelo de vídeo nativo grátis. Geração de vídeo IA: `elevenlabs.creative_generate_video` só com plano pago + `estimate_only: true` + aprovação.
- **Imagem**: `gemini-nano-banana-3`/`2.1` (personagem/edição consistente), `bytedance-seedream-5.5` (still cinematográfico), `gpt-image-2.6-sunburst` (prompt/texto), `flux-3-image`, `recraft-v4.1-pro-vector` (vetor).
- **Voz**: `eleven_multilingual_v2` (pt-BR estável; voz Pedro `nttpiX4gdPfWKzBEKOzX`), `eleven_v3` (mais expressivo).
Para subagentes de visão, passar `model` explicitamente (ex.: `model: "vercel/zai/glm-5.3-flash"`). Ver também `references/3d-viral-pipeline.md` §4.

## 8. Automação e scripts
- `script-everything` (catálogo em `~/.config/opencode/skills/script-everything/catalog/index.json`) — procurar script antes de improvisar; scripts OpenCode em `catalog/library/opencode/`.
- `opencode-*` scripts (status, active-chats, sessions, tabs, chat-rotate, ask, errors, backup, rename-self) para o CLI ativo.
