---
name: video-workflow
description: "Use when o usuário pedir para criar, animar, editar, empacotar ou publicar qualquer vídeo (Shorts/Reels/TikTok/YouTube, What-If / cenário hipotético com simulações, animação de personagem, explainer, faceless, motion graphics, vídeo longo) — inclusive quando apenas invocar `video-workflow` ou disser \"cria um short\" sem tema: interpreta o pedido exato, avalia a ideia com conteúdos semelhantes dos últimos 30 dias, escolhe um tema promissor sozinho, produz o vídeo code-first (winner HyperFrames/Remotion/ffmpeg renderizado no PC), empacota e só pergunta se/onde postar (ou publica direto se a conta foi dada). Cobre ElevenLabs creative MCP, HyperFrames, Remotion, ffmpeg-skill, yt-*, youtube-studio MCP, Postiz, yt-dlp, last-30-days-research, com gates de custo/OAuth e QA obrigatório. Também prepara o PC/workspace na primeira execução (bootstrap automático de skills extras, pillow/numpy, addon/MCP do Blender, template e pastas; checklist do que o usuário instala: Blender, Penpot, Node/FFmpeg/uv, OAuth) e organiza produção simultânea de vários agentes/vídeos em várias contas com locks de recursos."
---

# video-workflow

Workflow único de produção de vídeo deste workspace. **Code-first por padrão**: o agente escreve o código (HyperFrames HTML/CSS/JS/Canvas/SVG/GSAP ou Remotion React), **o PC do usuário renderiza os frames** (browser headless) e o `ffmpeg` monta o MP4. Sem gerador de vídeo pago, determinístico, personagem 100% consistente e custo ~zero.

## Modos de acionamento (detecte antes de tudo)
| Pedido do usuário | Modo | O que faz | Pergunta? |
|---|---|---|---|
| Só invocou `video-workflow` / "cria um short" / "faz um vídeo aí" (sem tema) | **AUTÔNOMO** | Escolhe tema promissor, valida em 30 dias, produz o short completo e empacota sozinho | Só ao final: "posto? em qual conta/plataforma?" |
| Pedido com tema/estilo/formato ("short What-If sobre X", "vídeo de personagem Y") | **DIRECIONADO** | Segue o pedido; otimiza ângulo com dados de 30 dias | Só ao final: "posto? onde?" |
| Pedido já nomeia conta/plataforma ("cria um short e posta nessa conta: @x" / "posta no canal Y") | **AUTÔNOMO + PUBLISH** | Faz tudo e **publica direto** na conta indicada (OAuth) | **Nenhuma** — só relata o que publicou |
| Pedido de múltiplas línguas ("posta em várias línguas", "versão em en/es", "dubla e posta") | **MULTILÍNGUE** | Gera master limpo + versões localizadas (VO + legendas + metadados) por idioma e publica nas contas/idiomas | Sem conta nomeada: pergunta "posto? onde e em quais idiomas?"; com conta/ordem: publica direto |
| Pedido só de parte (roteiro, legenda, thumbnail, análise, editar) | **PONTUAL** | Faz só o pedido | Não |

Na dúvida entre AUTÔNOMO e DIRECIONADO, trate o que o usuário escreveu como intenção exata (não amplie nem reduza o pedido). Em AUTÔNOMO, **nunca pergunte tema, formato ou estilo** — decida com base em dados e produza.

## Fase -1 — Bootstrap automático (1ª vez na máquina, ou quando faltar ferramenta/estrutura)
A skill é uma **extensão do workspace**: ao ser chamada num PC novo (ou quando `--verify` falhar), ANTES de qualquer produção:
1. `python "$env:USERPROFILE\.agents\skills\video-workflow\scripts\bootstrap_workspace.py" --mode check` (wrapper: `scripts\bootstrap.ps1 -Mode check`) → leia o relatório (tools, workspace, MCP, addon Blender, skills, USER ACTION REQUIRED, bloqueantes).
2. Se houver algo que o agente pode instalar, rode `--mode apply` **sem pedir permissão** (local/reversível): cria pastas-base do workspace (`.locks/`, `state/`, `CONTAS/_MODELO/`, `CATALOGO/{videos,pesquisa,planos}/`, `FERRAMENTAS/...`), instala `pillow`/`numpy` (e `manim` com `--with-manim`), instala/atualiza as **43 skills externas** do manifest (`npx -y skills add <repo> -g -y --copy --skill ...`: Remotion oficial, Three.js 18, Blender 30, HyperFrames, Manim, motion-design, yt-*, ElevenLabs...), instala o addon `blender_mcp` via `uvx mcp-for-blender install-addon` + habilita headless, e adiciona `mcp.servers.blender` no `opencode.json` (merge com backup `opencode.json.bak-pre-bootstrap-*`).
3. Itens que **o usuário precisa instalar/fornecer** (nunca tente instalar sozinho): **Blender 5.3** (blender.org/download), **Penpot** (conta em penpot.app ou self-host — opcional, design/UI), Node.js/FFmpeg/uv se faltarem (winget), `TEMPLATE-REMOTION` (copiar/clonar), `CONTAS/<CONTA>/CREDENCIAIS.txt` (campos OAuth; **sem senhas**), OAuth de publicação (YouTube/SocialAPI/Postiz) e chaves de IA (ElevenLabs). Entregue um checklist numerado curto com links/comandos; nunca peça senha/token no chat.
4. Feche com `--verify` (código 2 = item bloqueante faltando → pare e peça). Opcionais pendentes (Penpot, Manim, ElevenLabs) **não** bloqueiam a produção.
5. **Toda a especificação** (matriz quem-instala-o-quê, árvore do workspace, orçamento de GPU/RAM, protocolo de locks, portas, recuperação de falhas, segurança, portabilidade) está em `references/workspace-bootstrap-multiagent.md`. Scripts: `scripts/bootstrap_workspace.py`, `scripts/bootstrap.ps1`, `scripts/lock.py`, `scripts/skills_manifest.json`.

## Multi-agentes e multi-contas (regras de convivência — resumo)
- **1 agente = 1 vídeo = 1 pasta de projeto** (`CONTAS/<CONTA>/SHORTS|LONGOS/<slug>/`); nunca escreva em `out/`, `frames/`, `src/` de outro projeto. Leitura (pesquisa/QA/revisão) é livre.
- **Locks** em `<WORKSPACE>/.locks/` via `scripts/lock.py` (`acquire|heartbeat|release|status|doctor`, TTL + PID/host): `gpu-1`/`gpu-2` por processo de render Blender; `cpu-1`/`cpu-2` por chunk Remotion/HyperFrames; `account-<CONTA>-publish` para publicar; `graphify` para `graphify update .`; `bootstrap` para editar `opencode.json`/skills; `plan-<NN>` ao assumir um plano; `catalog` para editar `CATALOGO/00-INDICE.md`. Sempre solte no fim; lock órfão → `lock.py doctor`.
- **Orçamento** (16 threads/16 GB RAM/RTX 3070 8 GB): no máximo 2 renders Blender full-res + 1–2 chunks Remotion ao mesmo tempo; cheque `lock.py status` e processos `blender.exe` antes de renderizar; nunca mate processo de outro agente.
- **Portas**: Blender GUI + MCP = 9876 (única, do usuário; headless `blender -b` não usa); Remotion/HyperFrames usam portas efêmeras. Nunca toque no Blender aberto do usuário.
- **Fila**: `CATALOGO/planos/00-INDICE-planos.md` é a fonte de verdade dos planos; publicar só com ordem explícita e com o lock da conta.

## Regras de ouro (não negociar)
1. **Code-first**: animação visual = código renderizado localmente (HyperFrames > Remotion > ffmpeg). Geração de vídeo por IA só com pedido explícito e aprovação de custo.
2. **Gates de custo**: antes de `creative_generate_video` ou de várias imagens, chame com `estimate_only: true` e informe o custo; gere só depois do "sim". **No plano free do ElevenLabs, vídeo é bloqueado** ("video generation needs a paid plan"); imagem/TTS/SFX/música funcionam por créditos (imagem ≈ 163,6 créditos ≈ US$ 0,016). Nunca repetir geração para "tentar de novo" (cobra de novo); se vier "Free generations are busy", avise em 1 frase e tente de novo depois de ~1 min.
3. **Segredos**: nunca pedir/colar API keys, tokens ou `client_secret.json` no chat; nunca ler bytes de arquivo para o contexto. Em `CONTAS\<CONTA>\CREDENCIAIS.txt`, **senha/2FA/tokens NUNCA são lidos** (usar parser que redige/descarta chaves sensíveis); só campos não sensíveis (e-mail, @, URL, observações) podem ser lidos. A maioria das contas é **OAuth** (anotado em `observacoes`).
4. **Publicação é ação externa**: em AUTÔNOMO/DIRECIONADO só depois da única pergunta ("posto? onde?") ou direto quando a conta foi nomeada; nunca apagar/alterar vídeo existente sem ordem.
5. **Fatos**: número, data ou afirmação científica no roteiro/na tela precisa de fonte real em `sources.md`; sem fonte, reescreva sem o número. Em simulações, rotular "cenário hipotético".
6. **Créditos**: mídia de terceiros exige licença (Wikimedia Commons/CC/PD ou própria); registrar em `CREDITS.md`.
7. **Tokens**: batching no Code Mode, `rtk` no shell, `--json-brief`, estado salvo em arquivo; não despejar saída gigante.
8. **Verificação antes de declarar pronto**: `ffmpeg-skill/verify.py` PASS, `loudness.py` ≈ −14 LUFS (Shorts), `ffprobe` confere duração/resolução/fps, preview frames extraídos.
9. **Saída sempre em 1440p (política permanente, 2026-12-25)**: vertical **1440×2560** (9:16) e horizontal **2560×1440** (16:9), **60 fps** (política 2026-12-25: todos os vídeos em 60 fps; Remotion ps={60} e durationInFrames={segundos*60}; ferramentas 2D/HyperFrames usar -r 60/fps 60; interpolar animações por 	=frame/fps para não mudar timing ao dobrar fps), H.264 High, CRF 18–20, AAC 48 kHz 192–256 kbps, −14 LUFS TP ≤ −1. Nos projetos Remotion 3D: `width=1440 height=2560` no `<Composition>` e overlays DOM (HUD, legendas, cards) desenhados em 1080×1920 dentro de wrapper `transform: scale(1.3333333)` (crisp, sem reflow).
10. **Legendas sem erros (obrigatório)**: toda legenda passa por `python ~/.agents/skills/video-workflow/scripts/caption_qa.py --lines captions.json --duration <s> --write-srt out/captions_<lang>.srt` → `ok:true`, 0 erros; revisar acentos/ortografia PT-BR (proibido "MAE/NAO/VOCE/VIDEO/EDICAO/..." sem acento), sem palavra >16 caracteres na tela, sem corte/sobreposição, dentro da safe zone, sincronizada com a VO; QA visual confirma legibilidade no MP4 final.

## Pipeline padrão (Fase 0 → 14)

### Fase 0 — Preflight (1 chamada em lote)
- **Bootstrap**: se 1ª vez na máquina ou item faltando: `python "$env:USERPROFILE\.agents\skills\video-workflow\scripts\bootstrap_workspace.py" --mode check` → `--mode apply` (instala o que o agente pode) → checklist do usuário → `--verify`. Ver Fase -1 e `references/workspace-bootstrap-multiagent.md`.
- `tools["elevenlabs"].account_get_usage({})` → plano/créditos; anotar se vídeo está liberado (free = não).
- `tools["elevenlabs"].creative_list_voices({ page_size: 10 })` → vozes disponíveis (nunca inventar `voice_id`).
- OAuth: `youtube_auth_status` e `postiz auth:status` — checar cedo; se a conta foi nomeada e OAuth falta, avisar o que falta (sem pedir segredo no chat) e pedir o `client_secret.json` no caminho.
- Ferramentas: `npx hyperframes doctor --json` (gate em `.ok`), `ffmpeg -version`, `python --version`.
- Projeto: `WORKSPACE\CONTAS\<CONTA>\SHORTS\<slug>` (short) ou `WORKSPACE\CONTAS\<CONTA>\LONGOS\<slug>` (longo 5–20 min), copiado de `WORKSPACE\FERRAMENTAS\TEMPLATE-REMOTION` (sem `out/`; `node_modules` por junction), com `assets/`, `audio/`, `seg/`, `out/`, `preview/`, `src/`, `idea-eval.md`, `sources.md`, `metadata.md`, `CREDITS.md`. Ver `references/workspace-contas-graphify.md`.
- Gravar o pedido em `~/.opencode-requests/AAAA-MM-DD-<slug>.md` e o brief em `brief.md`; registrar o vídeo em `WORKSPACE\CATALOGO\videos\<video>.md` + `CATALOGO\00-INDICE.md`.

### Fase 1 — Interpretar o pedido + avaliar a ideia (ÚLTIMOS 30 DIAS) — OBRIGATÓRIO
1. **Interpretar exatamente como pedido**: escreva em `brief.md` uma linha `Pedido: ...` com objetivo, tema (se houver), formato/estilo (se houver), plataforma, conta (se houver), prazo e se pode postar. Não invente requisito nem ignore restrição; se o usuário não especificou, decida pelo modo AUTÔNOMO.
2. **Pesquisar conteúdos semelhantes dos últimos 30 dias** (nada mais antigo conta como evidência de atenção):
   - `last-30-days-research` (Reddit, X/Twitter e web aberta; consensus, pain points, sinais, ângulos contrários, confiança) — skill obrigatória quando houver tema/tendência a validar.
   - `yt-viral` (vídeos do nicho no YouTube ranqueados por outlier vs. o próprio canal; fórmula) + `websearch`/`webfetch` para TikTok/Shorts/Reels e notícias recentes; `yt-dlp`/`youtube-transcript`/`baoyu-youtube-transcript` para checar transcrição/estrutura de referências públicas.
   - Filtrar por data de publicação/histórico ≤30 dias; registrar em `idea-eval.md`: título/URL, data, views (ou proxy), velocidade (views/dia), engajamento, outlier ratio, ângulo, por que funcionou.
3. **Pontuar a ideia** (0–10 cada): atenção (views/dia + outlier ratio), crescimento (sinais dos últimos 30 dias), diferenciação do ângulo, viabilidade de produção no workspace, potencial de retenção/loop. Média ≥6 = promissora.
4. **Decidir**:
   - AUTÔNOMO sem tema: gerar 5–7 temas candidatos a partir dos dados dos últimos 30 dias, pontuar e escolher o vencedor; registrar os descartados e o motivo. **Prosseguir sem perguntar.**
   - Ideia do usuário fraca (<6) ou sem dados recentes: manter o tema (é pedido dele) e melhorar o ângulo/formato com base no que performou; informar o ajuste em 2 linhas.
   - Se os dados de 30 dias forem inacessíveis: declarar a limitação em `idea-eval.md`, usar melhor proxy recente disponível e não fingir métrica.
5. **Guardrails**: nunca inventar views/números (se não tiver, escreva "não disponível"); citar fonte+data de cada dado; não copiar vídeo de terceiro (ideia/estrutura sim, mídia não).
6. **Detalhes e rubrica**: `references/idea-evaluation-30d.md`.

### Fase 2 — Formato, estilo e duração
9:16 1440×2560 **60 fps** (Shorts/Reels/TikTok) ou 16:9 1920×1080 (YouTube). Estilos: **What-If/simulação** (ver `references/whatif-and-character.md`), personagem 2D/mascote, motion-comic, explainer Vox, esquete 2 vozes, faceless. Duração alvo: Shorts 25–45 s; longo 6–12 min. Em AUTÔNOMO: 9:16, 33–45 s, pt-BR, estilo que melhor casa com o tema (What-If para hipóteses/ciência/medo; personagem para história/lore; explainer para curiosidade).

### Fase 3 — Pesquisa factual e referências de estilo
`websearch`/`webfetch` (+ `firecrawl`/`search-console` quando útil); `yt-dlp`/`youtube-transcript`/`baoyu-youtube-transcript` para referências públicas; `reverse-any-video` para reconstruir/estudar um vídeo. Salvar `sources.md` com links + dado exato. Não reutilizar mídia protegida.

### Fase 4 — Roteiro e hook
- 5 hooks contra `yt-script/hooks.json` → `python ~/.agents/skills/yt-script/hookscore.py hooks.txt`; escolher o maior VERDICT.
- Estrutura: hook (0–2 s) → promessa → virada/desenvolvimento → clímax → loop/CTA (última frase puxa a primeira).
- Se existir `~/.claude/youtube/voice.md`, seguir a voz; senão, pt-BR direto na 2ª pessoa.
- `yt-shorts` para recortes de vídeos longos; `yt-script` para roteiro completo.

### Fase 5 — Pacote (título + thumbnail)
`python ~/.agents/skills/yt-package/title.py titles.txt` (≤60 chars desktop, ≤40 mobile, sem repetir a thumb). Thumb = frame com big type de 3–5 palavras (ou `thumbnail.jpg` extraído). Salvar `metadata.md` com título, descrição, hashtags e `CREDITS.md`.

### Fase 6 — Personagem e direção visual (se houver)
- Skill `video-character-design`: escreve `{char}.md` (bible: traços, roupa, paleta, proporções, personalidade, expressões) e depois gera `{char}.png` (character sheet/turnaround).
- Paleta e grade: `color-motion`; direção: `motion-art-direction` + `shot-composition`; sistema de movimento: `brand-intake` (`brand.md`/`MOTION.md`).
- Imagens: `creative_generate_image` (`model_id` obrigatório; ex.: `bytedance-seedream-5.5`; usar `estimate_only: true` se várias) ou arte vetorial em código (SVG/Canvas — preferida para rig e What-If).

### Fase 7 — Storyboard / shot list / simulação
- Tabela por cena: `t0–t1 | visual | animação/movimento | texto na tela | VO | SFX | música`.
- What-If: ver `references/whatif-and-character.md` (batimento de 33–40 s, receitas de tsunami/atmosfera/contador/onda de choque).
- Drama/personagem: `short-drama-storyboard`.
- Cortes/ritmo: `beat-sync-editing`; ideias de efeito: `motion-effects` (16 efeitos), `motion-background`, `kinetic-typography`.

### Fase 8 — Voz (ElevenLabs TTS)
- `creative_create_flow({ name })` primeiro se a VO alimentar outra etapa (lipsync/vídeo/comp).
- `creative_generate_speech({ voice_id, prompt: "<texto>", model_id: "eleven_multilingual_v2" | "eleven_v3" | "eleven_flash_v2_5", flow_id?, estimate_only? })`.
- Poll até `all_completed`/`has_failures`: `creative_get_flow_run_status({ flow_id, session_ids, poll_after_seconds })` (respeitar `poll_after_seconds`; não repetir a geração).
- Guardar `generation_links[].download_url` (expira ~24 h) e baixar para `audio/vo_<n>.mp3` imediatamente.
- Nova voz: `creative_design_voice({ voice_description, text, language })` → `creative_save_designed_voice(...)`; alternativas: `creative_list_voices({ search, languages, gender, use_case })`. Dizer qual voz foi usada.
- Rascunho grátis offline: SAPI pt-BR (`Microsoft Maria`) só para testar timing; final = ElevenLabs.

### Fase 9 — Imagens, SFX e música
- Imagem: `creative_generate_image({ prompt, model_id, estimate_only? })`; editar: `creative_edit_image({ prompt, model_id, connect_from: [node_id] })`; referência local: `creative_create_asset_upload` → PUT bytes na `upload_url` → `creative_finalize_asset_upload`; URL https: `creative_attach_reference_file`.
- SFX/música: `creative_generate_in_flow({ node_type: "sfx" | "music", prompt, model_id, flow_id?, connect_from? })` (modelos: `eleven_text_to_sound_v3`, `eleven_music_v2_5`, `eleven_music_v1`).
- Skills locais: `media-use` (música/SFX/voz/imagem/avatar/corte/cor), `sound-effects`, `music`, `text-to-speech`, `speech-to-text`, `dubbing`.
- Sempre criar beds/efeitos por camada em `audio/` (whoosh, riser, boom, impacto, ambiente, tick de contador, heartbeat, water rumble).

### Fase 10 — Animação (o coração do vídeo)
- **HyperFrames (preferido)**: ler `/hyperframes` e `/hyperframes-cli`; `npx hyperframes init <dir> --skip-skills --skill=hyperframes`; antes do 1º comando, avisar: *"I'll send HyperFrames a usage note (linked to your account if signed in); say no to skip."*; buscar blocos no `/hyperframes-registry` antes de desenhar qualquer efeito nomeado (transições, overlays, kinetic type, câmera, 3D, gráficos); `/media-use` para mídia.
- Contrato HyperFrames: todo elemento temporizado com `class="clip" data-start data-duration`; root `data-duration`; `window.__timelines[id] = tl`; sem `Date.now()`, `Math.random()` sem seed, fetch, timers ou `repeat:-1`; não tweenar `display/visibility/autoAlpha` em `.clip`; sem `transform` CSS em quem o GSAP anima; paths `assets/...`; fontes via `@font-face` em `assets/fonts/`; `<audio>` com `id`.
- Loop de trabalho: escrever → `npx hyperframes lint` → `npx hyperframes check --json` (corrigir todo erro) → `npx hyperframes snapshot` (ler os PNGs) → `npx hyperframes preview --background` → `npx hyperframes render --quality looks -o out.mp4`; conferir `ffprobe` e frames decodificados.
- **Remotion (alternativa React)**: skills `remotion-best-practices` (router), `remotion-create`, `remotion-render`, `remotion-captions`, `remotion-multimedia`, `remotion-elements`, `remotion-studio`, `remotion-video`; `npx remotion render <comp> out.mp4`.
- Simulações procedurais (tsunami, partículas, fluido, campo de pressão): Canvas/SVG/GSAP ou frames gerados em Python/numpy (`sequence.py` ou `ffmpeg -framerate`) — ver `references/whatif-and-character.md`.
- Polimento de movimento: `animation-principles`, `improve-animations`, `review-animations`, `motion-effects`, `kinetic-typography`, `title-sequence-3d`, `logo-animation`, `vox-explainer`.
- **3D viral code-first (Three.js + Remotion, estilo "E Se?" / "In This Town")**: template em `C:\Users\MARY\Videos\templates\viral-3d-short` (Remotion 4 + `@remotion/three` + `@react-three/fiber` + `three`); personagem chibi toon com outline inverted-hull, `MeshToonMaterial` 3 níveis, HemisphereLight + 1 DirectionalLight, paleta pastel 2004, HUD 7-seg "2004 / DIA N", câmera por shots, legendas palavra a palavra; render `npx remotion render src/index.ts <Comp> out.mp4 --gl=swangle --concurrency=1` em blocos de 2–4 s. Spec completa e modelo de escolha em `references/3d-viral-pipeline.md`.
- **3D explicativo em Blender 5.3 headless (T1 "Explicando 3D": máquinas, corte transversal, oceano, ondas, upgrades que persistem)**: cena inteira em Python (`blender/bl_lib.py`, `boat_build.py`, `boat_anim.py` com `update(t)` sem keyframes, `preview_boat.py`, `render_boat.py`), render EEVEE 1440×2560 60 fps JPEG q93 (~0,42 s/frame em RTX 3070; 6060 frames ≈ 42 min em 1 processo, ~25–35 min em 2), encode ffmpeg → `public/blender/<video>_3d.mp4`, overlay Remotion com `<OffthreadVideo>` + HUD/legendas DOM existentes (`BarcoBlender.tsx`), `render_v2.ps1`/`finish_v2.ps1`. Regras, convenções, armadilhas e aceleração em `references/blender-3d-pipeline.md`. Usar `blender -b` (nunca mexer no Blender GUI/MCP do usuário).

### Fase 11 — Edição, legendas e master (ffmpeg-skill)
Ler `~/.agents/skills/ffmpeg-skill/SKILL.md` (flags globais: `--dry-run`, `--json`, `--json-brief`, `--overwrite`, `--timeout`, `--quality`, `--codec`, `--hw/--no-hw`).
- Cortes/junção/encaixe: `cut.py`, `join.py`, `insert.py`, `sequence.py`, `fit.py`, `crop.py`, `pad.py`, `export.py`.
- Legendas: `caption.py` (`--srt/--text`, `--karaoke --karaoke-style word`, `--animate pop`, `--platform shorts|tiktok|reels|youtube`, `--font "Segoe UI" --size 18 --bold`, `--highlight-color FFD200`).
- Gráficos: `graphics.py` (`hook`, `title`, `lower-third`, `chapter`, `progress`, `countdown`, `sticker`, `meme`).
- Cor/look: `color.py`, `look.py`, `background.py`; áudio: `loudness.py`, `audio.py`, `silence.py`, `sync.py`; medição: `probe.py`, `check.py`, `report.py`, `verify.py`.

### Fase 12 — QA obrigatório
Ver `references/quality-and-release.md`. Mínimo: `verify.py final.mp4` sem FAIL; `loudness.py` −14 ±0.5 LUFS, TP ≤ −1 dBTP; 9:16/16:9 **1440p** (1440×2560 / 2560×1440) **60 fps** H.264 + AAC 48 kHz estéreo; `caption_qa.py` ok (0 erros); `blackdetect` limpo; 3–5 preview frames em `preview/`; nenhuma cena estática >3 s (`sweep_static` do HyperFrames).
**Revisão barata do vídeo por subagente (obrigatória)**: rodar `python ~/.agents/skills/video-workflow/scripts/video_qa_frames.py final.mp4 --out out/qa_review --n 16 --cols 4` (gera 16 frames + `contact.jpg` com timecode) e chamar um subagente barato de visão — `model: "vercel/zai/glm-5.3-flash"` (V02, mais barato; alternativa grátis `opencode/nemotron-3.5-super-vl-free`) — para ler a folha de contato e listar erros com timecode e gravidade (glitches, personagem cortado, membro estranho, traço/rosto quebrado, objetos atravessando, carros colidindo, texto/legenda sem acento ou cortado, HUD errado, zoom descentralizado). Corrigir tudo com gravidade alta/média, re-renderizar só os chunks afetados e repetir o QA até nota ≥8,5 e 0 erros altos/médios.

### Fase 13 — Export e entrega versionada
No projeto: `out\final.mp4` (CRF 18, `+faststart`), `out\thumbnail.jpg` (1440×2560), `out\metadata.md` (título/descrição/hashtags/créditos), `out\captions_pt-BR.srt`, `out\CREDITS.md`, `preview/`. **Entrega (área do usuário)**: copiar para `WORKSPACE\ENTREGAS\<video>\video_v1.mp4` + `thumbnails\thumb_v1.jpg` + `LEIA-ME.txt` curto; próxima revisão = `video_v2.mp4` + `thumb_v2.jpg` (**nunca sobrescrever** a versão anterior). Atualizar `CATALOGO\videos\<video>.md` + `CATALOGO\00-INDICE.md` e rodar `graphify update .` na raiz do `WORKSPACE`. Backup dos fontes em `src/` (HyperFrames/Remotion) para reeditar.

### Fase 14 — Publicação (gate) e análise
- Em AUTÔNOMO/DIRECIONADO **sem** conta nomeada: com o vídeo pronto, fazer **a única pergunta**: *"Posto? Em qual conta/plataforma?"* (oferecer as contas já conectadas: YouTube via `youtube-studio`, demais via `postiz integrations:list`).
- Com conta/plataforma nomeada no pedido: **não perguntar** — validar OAuth e publicar direto.
- YouTube: `youtube_auth_status` → `youtube_auth` (precisa `C:\Users\MARY\.youtube-mcp\client_secret.json`), `youtube_upload_video`, `youtube_set_thumbnail`; `youtube_delete_video` só com ordem.
- Multi-plataforma: `postiz upload <arquivo>` e criação/agendamento via `postiz` CLI (`postiz auth:login` ou `POSTIZ_API_KEY`); TikTok `content_posting_method: "DIRECT_POST"`; limite 90 req/h.
- Depois: `yt-retention`, `yt-audit`, `yt-viral` para aprender e iterar; registrar ganhadores/perdedores em `metadata.md` e `~/.claude/youtube/`.
- Pós-publicação: gravar os links em `WORKSPACE\CATALOGO\videos\<video>.md` (status: publicado) + `00-INDICE.md`, atualizar `metadata.md` e rodar `graphify update .` em `WORKSPACE`. Nunca registrar credenciais/senhas no catálogo — só handles/status; credenciais só em `CONTAS\<CONTA>\CREDENCIAIS.txt` (senhas nunca lidas).

## Tipos de vídeo e regras por tipo (obrigatório classificar antes de roteirizar)
Antes de escrever o roteiro, escolha **um tipo** em `references/tipos-de-video-e-regras.md` e siga as regras dele (duração, estrutura, ritmo, ferramenta, HUD, QA, publicação). Resumo:
| Tipo | Nome | Duração | Ferramenta | Regra-chave |
|---|---|---|---|---|
| T1 | "Explicando 3D" com máquinas (flagship) | 45–110 s | Blender headless + overlay Remotion | 3–7 problemas → solução instalada → **persiste até o fim**; contador k/N; preview antes do render |
| T2 | Short 3D narrativo / esquete chibi | 22–40 s | Three.js/Remotion ou Blender | corte 1,6–2,5 s; expressão troca 1×/frase; loop/CTA |
| T3 | What-If / simulação física | 30–45 s | HyperFrames/Canvas/Blender | 3 batidas de escala com números na tela; rótulo "cenário hipotético" |
| T4 | Explainer 2D / kinetic type / Vox | 35–75 s | HyperFrames | fonte visível; sweep_static; contraste |
| T5 | Blueprint / diagrama técnico | 40–60 s | HyperFrames/Remotion | melhor stay (60%); máx. 5–7 rótulos; fluxo animado no fim |
| T6 | Picture story ilustrada | 50–75 s | Imagens IA + Remotion | melhor % assistido (66%); consistência de personagem |
| T7 | Microdrama / curta IA | 60–110 s | vídeo IA (gate de custo) | disclosure; cliffhanger; personagem consistente |
| T8 | Trend template (TikTok/Reels) | 7–30 s | capcut/HTML/Remotion | só com asset próprio; janela de 3–7 dias; alcance, não pilar |
| T9 | ASMR / loop | 20–45 s | Blender/HTML | loop perfeito; áudio ASMR; 1 objeto |
| T10 | Paródia / meme de comédia | 15–35 s | Three/Blender curto | 1 piada, regra de 3; sem rosto/celebridade real |
| T11 | Longo 5–20 min | 5–20 min | Blender+Remotion+HF | capítulos de 45–90 s com mini-ganchos; chapters na descrição |
| T12 | Ranking / size comparison / quiz | 30–55 s | Remotion/HyperFrames | contagem 5→1; medidas reais rotuladas; sem estatística inventada |
O canal 3D ANIMATIONS hoje é T1 (barco: 101 s) + T2 (3d-01 34 s, 3d-02 32 s). Próximo short recomendado pela pesquisa de dez/2026: T1 "Dá pra morar num submarino?" (série), T3 "o que acontece dentro do seu corpo…" (gênero do Short de IA mais visto: 120,8 M) ou T2/T10 curto "POV: você mora num barco" — ver `WORKSPACE\CATALOGO\pesquisa\tendencias-videos-ia-2026-12-26.md`.

## Matriz de decisão rápida
| Tarefa | Ferramenta |
|---|---|
| Classificar o vídeo e aplicar regras do tipo | `references/tipos-de-video-e-regras.md` (T1–T12) |
| 3D explicativo com máquinas/corte/onda que persistem | Blender 5.3 headless: `references/blender-3d-pipeline.md` (bl_lib/boat_build/boat_anim/preview_boat/render_boat + overlay OffthreadVideo) |
| Pesquisa de tendências/tipos de IA em alta (Shorts/Reels/TikTok) | `references/tipos-de-video-e-regras.md` §"Base de evidências" + `WORKSPACE\CATALOGO\pesquisa\` |
| Validar ideia/tema (últimos 30 dias) | `last-30-days-research` + `yt-viral` + `websearch`/`yt-dlp`/`youtube-transcript` |
| Animação 2D/What-If/tipografia/efeitos em código | **HyperFrames** (blocks do registry) ou **Remotion** |
| Simulação física/partículas/tsunami | Canvas/SVG/GSAP no HyperFrames ou frames Python/numpy + ffmpeg |
| Vídeo IA fotorrealista | `elevenlabs.creative_generate_video` (**gate plano pago**, `estimate_only`) ou `tools.generate_video` (**gate saldo**) |
| Imagem | `elevenlabs.creative_generate_image` (~164 créditos) ou SVG/código; Commons CC |
| Voz | `elevenlabs.creative_generate_speech` (voz de `creative_list_voices`); rascunho SAPI |
| Música/SFX | `creative_generate_in_flow` (`music`/`sfx`); `media-use`, `sound-effects`, `music` |
| Editar/mixar/legendar/medir | `ffmpeg-skill` scripts |
| Roteiro/título | `yt-script`/`hookscore.py`, `yt-package`/`title.py`, `yt-shorts` |
| Short 3D viral code-first (personagem toon, "E Se?") | Template `WORKSPACE\FERRAMENTAS\TEMPLATE-REMOTION` (junction → `C:\Users\MARY\Videos\templates\viral-3d-short`; Remotion + R3F + Three.js) — ver `references/3d-viral-pipeline.md` |
| Onde criar projeto / entregar | Projeto: `WORKSPACE\CONTAS\<CONTA>\SHORTS\<slug>` ou `LONGOS\<slug>`; entrega: `WORKSPACE\ENTREGAS\<video>\video_vN.mp4` + `thumbnails\thumb_vN.jpg` (nunca sobrescrever versão anterior) — ver `references/workspace-contas-graphify.md` |
| Credenciais / OAuth da conta | `WORKSPACE\CONTAS\<CONTA>\CREDENCIAIS.txt`: **senha/2FA/tokens nunca lidos**; só email/@/URL/observações (maioria OAuth); validar status OAuth antes de publicar |
| Mapear código do vídeo + workspace (economizar tokens) | Graphify em `WORKSPACE\graphify-out\` (`GRAPH_REPORT.md`, `graph.html`, `obsidian\`, `graph.json`): `graphify query/explain/path`; `graphify update .` após mudar código; refazer semântica após mudar docs — ver `references/workspace-contas-graphify.md` |
| Analisar frames/vídeo de referência | amostrar frames (`ffmpeg`) + subagente com V03 (`vercel/moonshotai/kimi-k3.1-pro`, visão profunda) / V02 (`vercel/zai/glm-5.3-flash`, volume) |
| Aprender/polir Three.js, shaders, Blender, Manim etc. | Skills (pedir aprovação p/ instalar): `cloudai-x/threejs-skills` (7 skills, 44–53K installs), `remotion-dev/skills@remotion-markup`, `roble3/cc-blender-skill` (5 skills), `gamedev-skills/...@shader-programming`, `adithya-s-k/manim_skill`; ferramentas: Blender 5.x headless (`blender -b -P`) + GLB no `GLTFLoader`, `@react-three/drei`, three addons `Sky`/`Water` — ver `references/ferramentas-e-skills-3d.md` |
| Publicar | `youtube-studio` MCP / `postiz` CLI (com OAuth + gate de publicação) |

## Falhas comuns e contornos
- `video generation needs a paid plan` → não insistir; usar code-first + imagens/TTS; oferecer estimativa de plano pago.
- `saldo OpenCode API vazio` → idem; não repetir `tools.generate_image/video`.
- `Free generations are busy right now` → avisar em 1 frase, tentar de novo após ~1 min (não repetir na mesma chamada).
- Sem `client_secret.json` → pedir para salvar o JSON no caminho (nunca no chat).
- Créditos ElevenLabs acabando → `account_get_usage`, priorizar TTS; imagem via código/SVG; música local Python.
- HyperFrames `check` falha → ler `Fix:`; Chrome ausente: `npx hyperframes browser ensure`; página pesada: `--timeout`.
- Vídeo "seco" → aplicar checklist anti-seco: movimento em toda cena, SFX, trilha com ducking, cortes 1,5–3 s, kinetic type, contador/HUD, cor.

## Base principal: short 3D code-first + densidade viral (obrigatório)
- **Formato principal adotado (2026-12-25)**: short 3D code-first com personagens toon (Three.js + Remotion, template em `WORKSPACE\FERRAMENTAS\TEMPLATE-REMOTION`, projeto-exemplo `WORKSPACE\CONTAS\3D-ANIMATIONS\SHORTS\3d-01-ia-2004`). Usar 3D para histórias/"E se?"/personagens; HyperFrames 2D segue para What-If/explainer quando fizer mais sentido.
- **Skills/ferramentas 3D**: antes de fazer na mão (shaders, mar, céu, modelagem/rig), consultar `references/ferramentas-e-skills-3d.md` — skills de Three.js/Blender/Remotion para instalar (com aprovação) e caminho Blender headless → GLB → Three quando o modelo em código ficar limitado.
- **Expressões faciais são obrigatórias** no personagem 3D (`expr`: brow, eyeOpen, mouth flat/smile/grin/open/o/frown/smirk, blush, blink): ≥4 expressões distintas por short e troca ao menos 1× por frase da VO (ver `references/3d-viral-pipeline.md`).
- **Densidade e retenção (pesquisa em `references/viral-retention-playbook.md`)**: duração 22–32 s (ideal 24–30 s); 1º shot 2,0–2,6 s; depois corte a cada 1,6–2,5 s (~20–26 cortes/min); micro-evento visual a cada ≤1 s (expressão, câmera, objeto, HUD, luz, partícula); música+ambiente+VO desde o frame 0 (1ª palavra ≤0,3 s); SFX com causa na tela a cada 0,5–1,5 s; ≥10 SFX distintos; gancho emocional/curiosidade; arco curiosidade→tensão→surpresa→conquista→CTA; twist em 60–75%; texto no 1º frame; cena simples (1 foco, 2–4 cores). Nuance da pesquisa: **não** cortar mais de 1×/s nem lotar a cena — corte limpo + dinamismo interno (câmera/expressão/objetos/SFX).
- **Multi-idioma**: modo automático descrito em `references/multilang-posting.md` (master limpo → tradução → TTS multilíngue mesma voz → legendas re-temporizadas → mix por idioma → publicar por idioma/conta).

## Ciclo de refinamento viral (obrigatório até parecer vídeo de milhões de views)
Depois do primeiro render, NÃO pare no "passou o check". Compare com referências virais e itere:
1. **Benchmark**: pegue 2–3 referências dos últimos 30 dias no mesmo estilo (`reference-to-motion`/`reverse-any-video`/`yt-viral`); extraia delas ritmo de corte, densidade de movimento, uso de som, tipografia e gancho.
2. **Diagnóstico frame a frame**: `npx hyperframes snapshot --range`, ler os PNGs; `npx hyperframes audio out.mp4 --json` (onsets/loudness); `improve-animations`/`review-animations` se disponível; procurar: cena estática >2 s, transição seca, som sem causa na tela, texto pequeno/ilegível, cor sem contraste, ritmo lento no primeiro 1,5 s.
3. **Rodadas mínimas**: 2 rodadas de melhoria em animação/ritmo + 1 rodada de sound design + 1 rodada de tipografia/thumbnail. Registrar cada rodada em `out/build-report.md` (o que mudou e por quê).
4. **Critérios de "nível viral"**: hook legível e em movimento nos primeiros 1,5 s; mudança visual a cada 1,5–3 s; pelo menos 5 SFX distintos com causa na tela; dinâmica de câmera/zoom; tipografia com hierarquia; loop/CTA no fim; thumbnail testada (`title.py`).
5. **Só entregar** quando `verify.py` PASS, `loudness.py` −14 ±0,5 LUFS, `check --json` 0 erros, e o checklist anti-seco completo. Se o usuário pediu "sem parar", fazer outra rodada de polimento com base no diagnóstico até não restar item fraco.

## Ferramentas 3D escolhidas e instaladas (ranking 2026-12-26)
As duas escolhidas entre as ferramentas "tipo Blender" para agentes de IA foram instaladas/validadas:
1. **Blender 5.3.1** — `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (headless `blender -b -P script.py`) + MCP `mcp-for-blender` (addon `blender_mcp` habilitado; servidor na GUI do usuário, porta 9876; config em `opencode.json` → `mcp.servers.blender`). É o motor do T1 (`references/blender-3d-pipeline.md`).
2. **Manim Community 0.22.1** (pip, Python 3.13) — só para geometria/matemática/gráficos 2D precisos (T4/T12).
Outras opções (Godot 4, DaVinci Resolve, Motion Canvas, Three.js no HyperFrames) continuam como referência em `references/tools-catalog.md` §7b e `references/ferramentas-e-skills-3d.md`. Não instalar novas sem pedido do usuário. **Nunca** rodar build/render headless no mesmo arquivo aberto na GUI do usuário; use `blender -b` com o `.blend` salvo em disco.

## Referências internas
- `references/idea-evaluation-30d.md` — Fase 1: interpretação do pedido, pesquisa de 30 dias, rubrica de pontuação e decisão automática.
- `references/tools-catalog.md` — inventário completo de ferramentas, comandos e gates.
- `references/whatif-and-character.md` — pipeline What-If (tsunami/atmosfera) e personagem consistente.
- `references/quality-and-release.md` — checklist anti-seco, QA, publicação, tokens.
- `references/3d-viral-pipeline.md` — 3D viral code-first (Three.js + Remotion), spec visual do canal "E Se?", template, modelos de visão (V02/V03), expressões faciais, movimento e tempos medidos.
- `references/viral-retention-playbook.md` — base de pesquisa 2026 sobre retenção/ritmo/som/emoção em Shorts + regras mensuráveis.
- `references/multilang-posting.md` — modo automático multi-idioma: master limpo, tradução, TTS multilíngue, legendas, mix, metadados e publicação por idioma/conta.
- `references/workspace-contas-graphify.md` — workspace único (`ENTREGAS` versionadas, `CONTAS/<CONTA>/SHORTS|LONGOS`, `CREDENCIAIS.txt` OAuth com senha nunca lida), `CATALOGO` e Graphify obrigatório (código + workspace).
- `references/ferramentas-e-skills-3d.md` — pesquisa 2026-12-26: skills locais e externas (Three.js: `cloudai-x/threejs-skills`; Remotion oficial; Blender: `roble3/cc-blender-skill`; Manim, Godot, etc.) e ferramentas tipo Blender (Blender 5.x headless/bpy + GLB no Three, blender-mcp, three addons Sky/Water, @react-three/drei, Manim, Motion Canvas, assets CC0). Gates de instalação.
- `references/blender-3d-pipeline.md` — pipeline 3D completo em Blender 5.3 headless (arquitetura, helpers bl_lib, `update(t)` procedural, famílias de visibilidade, world/sol/nuvens/onda, 4 modos de luz, armadilhas conhecidas, EEVEE + aceleração, encode → overlay Remotion OffthreadVideo → QA).
- `references/tipos-de-video-e-regras.md` — taxonomia T1–T12 com regras por tipo (duração, estrutura, ritmo, HUD, ferramenta, QA, publicação), matriz de escolha e base de evidências dez/2026 (ContentRoof, Veedio, Vuela, trends TikTok/Shorts).
- `references/workspace-bootstrap-multiagent.md` — Fase -1: bootstrap do PC/workspace (matriz quem-instala-o-quê: agente vs usuário; Blender, Penpot, Node/FFmpeg/uv, OAuth), anatomia do workspace multi-conta, protocolo de locks (`scripts/lock.py`), orçamento de GPU/RAM para vários agentes, portas, fluxo multi-agente, recuperação de falhas, segurança e portabilidade.
- Scripts de bootstrap: `scripts/bootstrap_workspace.py` (check/apply/verify; `--json`), `scripts/bootstrap.ps1`, `scripts/lock.py`, `scripts/skills_manifest.json` (43 repos/~153 skills externas). README externo da skill (o que é/por que usar/como publicar no npx): `README.md` na raiz da skill; pacote npm em `package.json` + `bin/video-workflow.mjs`.
