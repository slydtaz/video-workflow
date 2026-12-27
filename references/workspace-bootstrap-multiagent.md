# Bootstrap do workspace + múltiplos agentes e contas (spec operacional)

Esta é a referência da **Fase -1** da skill: como o agente transforma um PC qualquer (ou o PC do usuário) num workspace de vídeos pronto, e como vários agentes produzem vários vídeos ao mesmo tempo em várias contas sem colidir.

## 1. O que é o bootstrap (e quando rodar)
O bootstrap tem 3 passos idempotentes, executados **antes da Fase 0** quando:
- é a primeira vez da skill na máquina; ou
- o usuário pediu "instala/prepara as ferramentas/ajeita o workspace/cria vídeo" e algum item do check está faltando; ou
- `--verify` falhou.

```powershell
# 1) diagnóstico (não altera nada)
python "$env:USERPROFILE\.agents\skills\video-workflow\scripts\bootstrap_workspace.py" --mode check
# 2) instala/configura o que o agente pode
python "$env:USERPROFILE\.agents\skills\video-workflow\scripts\bootstrap_workspace.py" --mode apply
# 3) confere (estrito; código 2 se faltar item bloqueante)
python "$env:USERPROFILE\.agents\skills\video-workflow\scripts\bootstrap_workspace.py" --verify
```
Wrapper PowerShell equivalente: `scripts\bootstrap.ps1 -Mode check|apply|-Verify|-WithManim|-SkipSkills|-SkipTools|-SkipMcp`.
Flags: `--workspace DIR` (ou env `VIDEO_WORKSPACE`), `--json`, `--skip-skills`, `--skip-tools`, `--skip-mcp`, `--with-manim`.
O script **nunca lê conteúdo de CREDENCIAIS.txt** — só verifica se o arquivo existe.

### 1.1 Matriz de responsabilidade (quem instala o quê)
| Item | Agente instala sozinho? | Como / observação |
|---|---|---|
| Python 3.11+ | Não (usuário instala se faltar) | Agente só checa (`python --version`). |
| pillow, numpy | **Sim** (`--mode apply`) | `python -m pip install pillow numpy`. |
| Manim Community | **Sim, opcional** (`--with-manim`) | `python -m pip install manim`; pesado — só para vídeos de matemática/geometria (T4/T12). |
| Node.js (20.19+/22.13+/24) + npx | Não (usuário) | Bloqueante para Remotion/HyperFrames/skills CLI. |
| FFmpeg/ffprobe 6.1+ | Não (usuário; `winget install Gyan.FFmpeg`) | Bloqueante. |
| Git | Não (usuário) | Necessário para `npx skills add` (GitHub). |
| Skills externas (43 repos, ~153 skills: Remotion oficial, Three.js 18, Blender 30, HyperFrames, Manim, motion-design, yt-*, ElevenLabs, etc.) | **Sim** (`--mode apply`) | `npx -y skills add <owner/repo> -g -y --copy --skill <nomes...>` lendo `scripts/skills_manifest.json`; pula o que já está em `~/.agents/.skill-lock.json`/`~/.agents/skills`. |
| uv/uvx (Astral) | Não (usuário; `winget install astral-sh.uv`) | Necessário para o addon/MCP `mcp-for-blender`. |
| Blender 5.3.x | **Não** — instalador do site (`blender.org/download`) | Depois de instalado, `--apply` detecta, instala o addon e habilita. |
| Addon `blender_mcp` | **Sim** | `uvx mcp-for-blender install-addon` + `blender -b --python-expr "...addon_enable(module='blender_mcp'); save_userpref()"`. |
| MCP `blender` no `opencode.json` | **Sim** | Adiciona `mcp.servers.blender = {"type":"local","command":[<uvx>,"mcp-for-blender"]}` com backup `opencode.json.bak-pre-bootstrap-*`. Nunca sobrescreve o resto. |
| Template Remotion (`FERRAMENTAS/TEMPLATE-REMOTION`) | **Não** (privado/do usuário) | Copiar/clonar de outra máquina ou repo privado; criar junction `node_modules` → template. |
| Penpot (design/UI) | **Não** — conta em penpot.app ou self-host | Opcional: não é necessário para render; útil para mockups/UI antes do 3D; automação via `PENPOT_URL`/`PENPOT_TOKEN` (nunca no chat). |
| Graphify (`graphify update .`) | Opcional (`pip install graphify` se faltar) | Mapa do workspace em `graphify-out/`. |
| Contas/CREDENCIAIS.txt | **Usuário** | `CONTAS/<CONTA>/CREDENCIAIS.txt` (campos OAuth; sem senhas/tokens). Agente só checa presença. |
| OAuth YouTube/SocialAPI/Postiz | **Usuário** (fluxo OAuth) | Agente valida status; nunca pede senha/segredo no chat. |
| ElevenLabs (TTS/SFX/música) | Conector MCP já configurado no OpenCode | Plano free: TTS/SFX/música/imagem; vídeo exige plano pago (gate de custo). |

### 1.2 O que o `--mode apply` faz, em ordem
1. Ferramentas: `tool_info()` (python/node/npm/npx/ffmpeg/ffprobe/git/graphify/uv/uvx/blender/manim) + módulos Python.
2. Pip: `pillow`, `numpy` (e `manim` se `--with-manim`).
3. Workspace: cria `ENTREGAS/`, `CONTAS/`, `FERRAMENTAS/{MARCA,REFERENCIAS,SCRIPTS}`, `CATALOGO/{videos,pesquisa,planos}`, `state/{claims}`, `.locks/`; escreve arquivos-base que faltam (`.locks/README.md`, `state/README.md`, `FERRAMENTAS/LEIA-ME-bootstrap.md`, `CONTAS/_MODELO/...`). Nunca sobrescreve arquivo existente.
4. MCP: injeta `blender` no `opencode.json` se ausente (backup antes).
5. Blender: instala addon (se `uvx` + Blender) e habilita (headless; **nunca** abre a GUI nem toca no Blender aberto do usuário).
6. Skills: lê `scripts/skills_manifest.json` e instala só os repos/skills que faltam.
7. Relatório: `[TOOLS] [WORKSPACE] [MCP] [BLENDER ADDON] [SKILLS] [USER ACTION REQUIRED] [BLOQUEANTES]`.

### 1.3 Regras de conversa com o usuário no bootstrap
- Rode `--mode check` primeiro; mostre um resumo de 5–8 linhas (não o dump inteiro).
- Se houver algo que o agente pode instalar, rode `--mode apply` **sem pedir permissão** (é reversível e local; instalações externas como skills via npx são o comportamento esperado da skill; se o usuário tiver regra contrária, respeite).
- Para itens de **USER ACTION REQUIRED** (Blender, Node, FFmpeg, uv, Penpot, OAuth, chaves): liste em checklist numerado, com link oficial e comando quando houver (`winget install ...`). Nunca peça senha/token no chat; aponte para `CREDENCIAIS.txt`/OAuth.
- Continue a produção mesmo com itens **opcionais** pendentes (Penpot, Manim, ElevenLabs) — só os **bloqueantes** (python/ffmpeg/node/npx/workspace) param a fase que precisa deles.
- Rode `--verify` no fim; se código 2, pare e peça o item bloqueante.

## 2. Anatomia do workspace (multi-conta, multi-vídeo)
```
WORKSPACE/                          # VIDEO_WORKSPACE (padrão ~/Videos/WORKSPACE)
├── LEIA-ME.md                      # mapa raiz
├── ENTREGAS/<video>/               # PARA O USUÁRIO: video_v1.mp4, video_v2.mp4..., thumbnails/thumb_vN.jpg, metadata, LEIA-ME
├── CONTAS/
│   ├── _MODELO/                    # template de conta (LEIA-ME-conta.md, CREDENCIAIS.template.txt)
│   └── <CONTA>/                    # ex.: 3D-ANIMATIONS
│       ├── CREDENCIAIS.txt         # NUNCA lido pelo agente (só existe/não existe); fora do graphify
│       ├── SHORTS/<slug>/          # 1 projeto = 1 vídeo (até 3 min): brief.md, roteiro.md, plano-tecnico.md, src/, blender/, public/, out/, preview/
│       └── LONGOS/<slug>/          # 5–20 min
├── FERRAMENTAS/
│   ├── TEMPLATE-REMOTION/          # template 3D (Remotion 4 + R3F + Three.js); node_modules por junction
│   ├── MARCA/  REFERENCIAS/  SCRIPTS/  LEIA-ME.md  LEIA-ME-bootstrap.md
│   └── (junctions SKILLS-AGENTES → ~/.agents/skills ; SKILLS-OPENCODE → ~/.config/opencode/skills)
├── CATALOGO/
│   ├── 00-INDICE.md                # índice de vídeos + links (planos, pesquisa, contas)
│   ├── conta-<slug>.md             # ficha da conta (redes, status, regras)
│   ├── pipeline-producao.md        # pipeline resumido (Three, Blender, áudio, QA)
│   ├── videos/<video>.md           # ficha de cada vídeo (status, versões, links)
│   ├── planos/                     # fila de produção: 00-INDICE-planos.md + plano-NN-*.md
│   └── pesquisa/                   # pesquisas de tendências datadas
├── state/                          # estado curto compartilhado (claims/, relatórios de bootstrap)
├── .locks/                         # locks de recursos (gpu-1, account-<CONTA>-publish, graphify...)
├── .graphifyignore                 # node_modules, out/, public/media, CREDENCIAIS.txt...
└── graphify-out/                   # mapa (graph.json, graph.html, obsidian/, GRAPH_REPORT.md)
```
Convenções de nome:
- Vídeo/slug: `<prefixo>-<NN>-<tema>` (ex.: `3d-04-submarino`); o `<NN>` é sequencial por conta e nunca é reutilizado.
- Conta: pasta em maiúsculas com hífen (`3D-ANIMATIONS`); handles/URLs ficam em `CATALOGO/conta-*.md` (não em credenciais).
- Versão entregue: `ENTREGAS/<video>/video_vN.mp4` + `thumbnails/thumb_vN.jpg`; **nunca sobrescrever** versão anterior; próxima = N+1.

## 3. Múltiplos agentes no mesmo PC (regras de convivência)
### 3.1 Isolamento por projeto (regra de ouro)
- **1 agente = 1 vídeo = 1 pasta de projeto** (`CONTAS/<CONTA>/SHORTS|LONGOS/<slug>/`). Nunca dois agentes no mesmo projeto; nunca escrever em `out/`, `blender/frames/`, `public/`, `src/` de outro projeto.
- Recurso compartilhado (skills, `opencode.json`, `CATALOGO/00-INDICE.md`, `CATALOGO/planos/`) só se edita em janela curta e com lock (`bootstrap`, `catalog`, `plan-<NN>`).
- Um agente que só lê (pesquisa/QA/revisão) não precisa de lock de projeto; QA visual e revisão podem rodar em paralelo (são leves).

### 3.2 Locks de recursos (`scripts/lock.py`)
Arquivo `<WORKSPACE>/.locks/<recurso>.lock` (JSON: owner, project, pid, host, since, heartbeat, expires_at, ttl_min, note), criado atomicamente (`O_CREAT|O_EXCL`). `doctor` remove lock de PID morto (mesmo host) ou expirado.
```powershell
python <skill>/scripts/lock.py acquire gpu-1 --owner agenteA --project 3d-03-barco --ttl 90
python <skill>/scripts/lock.py heartbeat gpu-1 --owner agenteA      # renders longos: renovar a cada ~30 min
python <skill>/scripts/lock.py release gpu-1 --owner agenteA
python <skill>/scripts/lock.py status
python <skill>/scripts/lock.py doctor
```
Recursos padronizados e quando usar:
| Recurso | Quem pega | Quando | Observação |
|---|---|---|---|
| `gpu-1`, `gpu-2` | render Blender (`render_boat.py`) | durante cada processo de render | 1 lock por processo; 2 é o teto padrão numa GPU 8 GB; `--ttl 120` + heartbeat |
| `cpu-1`, `cpu-2` | chunks Remotion/HyperFrames | durante render de chunk | 2 processos por vez em 16 threads; `--ttl 90` + heartbeat |
| `account-<CONTA>-publish` | publicação | do login OAuth até concluir | impede 2 agentes publicarem na mesma conta; `--ttl 30` |
| `graphify` | `graphify update .` | durante a atualização | evita grafo corrompido |
| `bootstrap` | `bootstrap_workspace.py --mode apply` / editar `opencode.json` | durante a execução | raro |
| `npm` | `npm install`/`npx skills add` | durante instalação | evita locks do npm |
| `plan-<NN>` | agente que assume um plano | da promoção do plano até a entrega | claim em `state/claims/` |
| `mcp-blender-gui` | quem usar o MCP no Blender GUI do usuário | só quando o usuário pedir inspeção da cena viva | headless (`blender -b`) NÃO usa esse lock |

### 3.3 Orçamento de recursos (regra prática)
| Recurso | Limite seguro (ex.: 16 threads / 16 GB RAM / RTX 3070 8 GB) |
|---|---|
| Processos Blender EEVEE full-res | 2 simultâneos (~1,5–2 GB VRAM e ~1–2 GB RAM cada) — 3–4 só se o usuário pedir/acelerar |
| Chunks Remotion (`--gl=swangle`) | 2 simultâneos (~1–2 GB RAM cada) |
| Soma de renders simultâneos | 2 Blender + 1 Remotion, ou 1 Blender + 2 Remotion (não estourar VRAM/RAM) |
| Render + encode ffmpeg + QA | ok juntos (encode é CPU leve; ffmpeg usa threads) |
Antes de iniciar render, cheque `lock.py status` e `Get-CimInstance Win32_Process -Filter "Name='blender.exe'"` (ou `ps`/`tasklist`); se não houver slot livre, aguarde ou escolha outra tarefa (áudio, roteiro, QA, previews em 30–40% que são baratos).
**Nunca** matar processo de outro agente. Se um lock estiver órfão, `lock.py doctor`.

### 3.4 Portas e processos compartilhados
- Blender GUI do usuário + addon MCP: porta **9876** (única, do usuário). Builds/renders headless **nunca** abrem essa porta (`blender -b`). Não feche/reinicie o Blender do usuário.
- Remotion Studio/Remotion render: portas efêmeras; HyperFrames preview: efêmera. Não fixe portas.
- `opencode.json` e `~/.agents/skills`: só o `bootstrap` altera (lock `bootstrap`).
- `graphify-out/`: `graphify update .` com lock `graphify`; leitura livre.

### 3.5 Fluxo multi-agente (do plano à entrega)
1. **Planejador** mantém `CATALOGO/planos/00-INDICE-planos.md` (status: ideia → base → roteiro → produção → QA → entregue → publicado).
2. Um agente **assume** um plano: `lock.py acquire plan-<NN> --owner <agente>`; cria o projeto copiando `TEMPLATE-REMOTION` (sem `out/`) e registra no `CATALOGO/00-INDICE.md` + `videos/<slug>.md` (edição curta; lock `catalog` se for editar o índice).
3. Fases 0–13 da skill dentro do projeto (nada fora do projeto, exceto locks/estado).
4. Render: adquire `gpu-N`/`cpu-N`, registra PID/faixa em `state/` se quiser (opcional), solta no fim. Chunks/frames são por projeto — não há colisão.
5. QA: `verify.py`, `loudness.py`, `blackdetect`, `caption_qa.py`, `video_qa_frames.py`, revisão por subagente V02/V03 (leve, paralelizável).
6. Entrega em `ENTREGAS/<video>/video_vN.mp4` (+ thumb), atualiza `CATALOGO/videos/<slug>.md` e `00-INDICE.md`, solta `plan-<NN>`.
7. Publicação: **somente com ordem explícita**; adquire `account-<CONTA>-publish`, valida OAuth, publica, grava links no catálogo, solta o lock.

### 3.6 Recuperação de falhas
- Lock preso com PID morto: `lock.py doctor` (remove). Lock de outro host: só com `--force` após confirmar que o agente morreu.
- Render interrompido: `render_boat.py`/`render_sub.py` pulam frames existentes >15 KB → basta rodar de novo a mesma faixa com o lock. Chunks Remotion: `render_*.ps1` pulam chunk existente >10 KB.
- `opencode.json` corrompido: restaurar do backup `opencode.json.bak-pre-*`.
- Dois agentes editaram o mesmo catálogo: conferir `graphify-out`/`git` (se houver) e reescrever a entrada a partir dos fatos (status/links), nunca duplicar.

## 4. Segurança e privacidade no bootstrap
- `CREDENCIAIS.txt`: o bootstrap só testa `os.path.isfile`; qualquer script de leitura deve usar parser que descarta chaves sensíveis (senha/2FA/token). O arquivo fica no `.graphifyignore`.
- Nenhum segredo em chat, print, catálogo, commit ou grafo. OAuth é conectado pelo usuário; o agente só valida status.
- `opencode.json` nunca é sobrescrito inteiro — só merge de chaves com backup.
- Skills externas: instalar só do manifest aprovado (43 repos conhecidos). Qualquer repo novo exige aprovação do usuário.
- Rede: `npx skills add`, `uvx mcp-for-blender` e `pip install` são as únicas chamadas externas do bootstrap.

## 5. Portabilidade
- Windows (principal): `%USERPROFILE%\Videos\WORKSPACE`, `%APPDATA%\Blender Foundation\Blender\<ver>\scripts\addons`, `winget` para uv/ffmpeg.
- macOS/Linux: `~/Videos/WORKSPACE`, `~/.config/blender/<ver>/scripts/addons`, `brew install ffmpeg`/`uv`; `lock.py` usa `os.kill(pid,0)`; caminhos do Blender descobertos via `which blender`/`BLENDER_EXE`.
- Variáveis úteis: `VIDEO_WORKSPACE`, `OPENCODE_CONFIG`, `BLENDER_EXE`, `PENPOT_URL`, `PENPOT_TOKEN`.
- Publicação da própria skill: `references/../README.md` §Publicar no npx (skills.sh + npm).
