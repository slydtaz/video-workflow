# video-workflow — skill de produção de vídeo code-first para agentes de IA

> **Transforma um PC comum num estúdio de vídeo para agentes**: bootstrap do workspace e das ferramentas, pipeline completo (ideia → roteiro → áudio → 3D → QA → entrega → publicação) para Shorts/Reels/TikTok/YouTube e vídeos longos, com regras por tipo de vídeo e operação multi-agente / multi-conta.

`video-workflow` é uma *agent skill* (compatível com OpenCode, Claude Code, Codex, Cursor e qualquer agente que leia `SKILL.md` + `references/`). Ela é uma **extensão do workspace**: quando você pede "cria um short", o agente primeiro prepara a máquina e o workspace (instalando o que pode e pedindo ao usuário só o que exige interação humana) e depois produz o vídeo do início ao fim, renderizando no próprio PC com código — sem gerador de vídeo pago.

---

## Por que usar

- **Custo ~zero e determinístico**: animação em código (HTML/CSS/GSAP no HyperFrames, React no Remotion, Python no Blender/Manim) renderizada localmente + ffmpeg. Sem créditos de vídeo IA, sem personagem mudando de cara entre cenas.
- **Pronto para qualquer PC**: ao ser chamada numa máquina nova, a skill diagnóstica (`check`), instala/configura o que o agente pode (`apply`) e entrega um checklist curto do que o usuário precisa instalar/fornecer (Blender, Penpot, Node/FFmpeg/uv, OAuth, chaves) — depois valida (`verify`).
- **Vários vídeos de uma vez**: o workspace é organizado para **vários agentes ao mesmo tempo em várias contas**, com locks de GPU/CPU/conta/plano, orçamento de VRAM/RAM e portas separadas.
- **Qualidade obrigatória**: 1440×2560 (ou 2560×1440) a 60 fps, legendas PT-BR palavra a palavra validadas por script (`caption_qa` 0 erros), loudness −14 LUFS / TP ≤ −1,5, `verify` 0 FAIL, Blackdetect limpo, QA visual por frames + revisão por subagente.
- **Base de decisão atualizada**: tipos de vídeo T1–T12 com regras próprias, pipeline Blender 3D detalhado (usado em "Dá pra morar num barco?" / "num submarino?") e pesquisa de tendências de vídeos de IA (Shorts/Reels/TikTok, dez/2026).

## Para quem é

- Criadores que querem **Shorts/Reels/TikTok/YouTube** em série (canais faceless, 3D toon, explicadores, What-If, motion graphics, histórias, longos).
- Quem roda **múltiplos agentes** no mesmo PC (OpenCode, Claude Code, Codex…) e precisa de um workspace que não brigue por GPU, arquivos ou contas.
- Quem quer publicar um vídeo novo sem começar do zero toda vez: catálogo, planos, template 3D, scripts reutilizáveis e lições aprendidas já vêm junto.

---

## Instalação

### Opção A — via skills CLI (skills.sh, sem registro)
```bash
npx skills add <seu-usuario>/video-workflow          # instala em ~/.agents/skills/video-workflow (global)
# ou, se o repo tiver várias skills em /skills:
npx skills add <seu-usuario>/<repo> --skill video-workflow -g -y
```
Verifique antes de instalar: `npx skills add <seu-usuario>/video-workflow --list`.

### Opção B — via npm (`npx`)
```bash
npx video-workflow-skill                 # copia a skill para ~/.agents/skills/video-workflow e roda o bootstrap (check)
npx video-workflow-skill --apply         # instala e já roda o bootstrap aplicando o que o agente pode
npx video-workflow-skill --verify        # instala e valida (estrito)
```
Flags: `--dir <pasta>`, `--link`, `--workspace <pasta>`, `--no-bootstrap`, `--help`.

### Opção C — manual
Copie esta pasta para `~/.agents/skills/video-workflow` (ou `~/.config/opencode/skills/video-workflow` no OpenCode) e rode o bootstrap:
```powershell
python "$env:USERPROFILE\.agents\skills\video-workflow\scripts\bootstrap_workspace.py" --mode check
python "$env:USERPROFILE\.agents\skills\video-workflow\scripts\bootstrap_workspace.py" --mode apply
python "$env:USERPROFILE\.agents\skills\video-workflow\scripts\bootstrap_workspace.py" --verify
```

> A skill também instala as **~43 skills externas** (~153 skills: Remotion oficial, Three.js, Blender, HyperFrames, Manim, motion-design, YouTube/marketing, ElevenLabs, ffmpeg-skill…) listadas em `scripts/skills_manifest.json`, via `npx -y skills add <repo> -g -y --copy`.

## Primeiro uso — o que o bootstrap faz

| O agente instala/configura sozinho (`--mode apply`) | O usuário precisa instalar/fornecer |
|---|---|
| Pastas-base do workspace (`ENTREGAS/`, `CONTAS/`, `CATALOGO/`, `FERRAMENTAS/`, `state/`, `.locks/`) e arquivos-modelo | **Blender 5.3** (blender.org/download) — para vídeos 3D/T1 |
| `pillow`, `numpy` (e `manim` com `--with-manim`) | Node.js 20.19+/22.13+/24+, FFmpeg 6.1+, Git, uv/uvx (winget/brew, se faltarem) |
| ~153 skills externas do manifest | **Penpot** (conta em penpot.app ou self-host) — opcional, design/UI |
| Addon `blender_mcp` (`uvx mcp-for-blender install-addon`) + habilitação headless | `TEMPLATE-REMOTION` (Remotion 4 + R3F + Three.js) — copiar/clonar de outra máquina/repo |
| MCP `blender` no `opencode.json` (merge com backup) | `CONTAS/<CONTA>/CREDENCIAIS.txt` (campos OAuth, **sem senhas**) |
| Relatório com bloqueantes e ações do usuário (`--json` disponível) | OAuth de publicação (YouTube/SocialAPI/Postiz) e chaves de IA (ElevenLabs), se for usar |

O bootstrap **nunca lê senhas/tokens** (só verifica se o arquivo de credenciais existe) e nunca sobrescreve `opencode.json` inteiro (faz backup antes do merge).

## O que a skill cobre

- **Bootstrap / Fase -1**: `scripts/bootstrap_workspace.py` (`check`/`apply`/`verify`), `scripts/bootstrap.ps1`, `scripts/lock.py`, `scripts/skills_manifest.json`.
- **Pipeline padrão (Fases 0–14)**: avaliação da ideia nos últimos 30 dias, roteiro com hooks pontuados, personagem/bíblia visual, storyboard, voz (ElevenLabs), SFX/música, animação (HyperFrames / Remotion / Three.js / **Blender 5.3 headless** / Manim), edição/legendas (ffmpeg-skill), QA obrigatório, entrega versionada (`video_v1.mp4`, `video_v2.mp4`…) e publicação com gate.
- **Tipos de vídeo T1–T12** (`references/tipos-de-video-e-regras.md`): T1 "Explicando 3D" com máquinas (Blender), T2 narrativo chibi, T3 What-If, T4 explainer 2D/Vox, T5 blueprint, T6 picture story, T7 microdrama IA, T8 trend template, T9 ASMR, T10 comédia/meme, T11 longo, T12 ranking/size comparison — cada um com duração, estrutura, ritmo, HUD, ferramenta, QA e regras próprias.
- **Pipeline Blender 3D** (`references/blender-3d-pipeline.md`): cena inteira em Python (`bl_lib`, `*_build.py`, `*_anim.py` procedural `update(t)`, preview, render EEVEE 1440×2560 60 fps, encode, overlay Remotion `OffthreadVideo`), convenções, armadilhas e aceleração.
- **Multi-agentes / multi-contas** (`references/workspace-bootstrap-multiagent.md`): árvore do workspace, 1 agente = 1 projeto, locks (`gpu-1/2`, `cpu-1/2`, `account-<CONTA>-publish`, `graphify`, `bootstrap`, `plan-NN`), orçamento de GPU/RAM, portas, recuperação de falhas.
- **Pesquisa e decisão**: `references/tipos-de-video-e-regras.md` (base de evidências dez/2026: ContentRoof, Veedio, Vuela, trends TikTok/Shorts) + `CATALOGO/pesquisa/` no workspace.
- **Política de segurança**: credenciais nunca lidas além de campos não sensíveis; OAuth pelo usuário; publicação só com ordem explícita; conteúdo científico com fontes (`sources.md`); disclosure de IA.

## Estrutura do pacote

```
video-workflow/
├── SKILL.md                         # instruções para o agente (frontmatter name+description)
├── README.md                        # este documento (externo)
├── LICENSE                          # MIT
├── package.json                     # pacote npm `video-workflow-skill` (bin)
├── bin/video-workflow.mjs           # entrypoint npx (instala a skill + bootstrap)
├── references/
│   ├── workspace-bootstrap-multiagent.md   # Fase -1 + multi-agente/multi-contas (locks, orçamento)
│   ├── tipos-de-video-e-regras.md          # T1–T12 + evidências dez/2026
│   ├── blender-3d-pipeline.md              # pipeline Blender 5.3 headless
│   ├── 3d-viral-pipeline.md                # Three.js + Remotion (template 3D viral)
│   ├── ferramentas-e-skills-3d.md          # skills/ferramentas 3D e gates
│   ├── viral-retention-playbook.md         # retenção/ritmo/som (pesquisa)
│   ├── whatif-and-character.md             # What-If e personagem
│   ├── idea-evaluation-30d.md              # avaliação de ideia em 30 dias
│   ├── multilang-posting.md                # multi-idioma
│   ├── quality-and-release.md              # QA e publicação
│   ├── tools-catalog.md                    # inventário de ferramentas
│   └── workspace-contas-graphify.md        # workspace, contas, graphify
└── scripts/
    ├── bootstrap_workspace.py        # check | apply | verify (--json)
    ├── bootstrap.ps1                 # wrapper PowerShell
    ├── lock.py                       # locks de recursos (acquire/heartbeat/release/status/doctor)
    ├── skills_manifest.json          # 43 repos / ~153 skills externas
    ├── caption_qa.py                 # valida legendas palavra a palavra + SRT
    └── video_qa_frames.py            # frames + contact sheet para QA visual
```

## Publicar no npx

Há **dois canais independentes** (não é upload, é repositório público + npm):

### 1) skills.sh (`npx skills add`) — sem passo de publicação
1. Crie um repositório **público** no GitHub com `SKILL.md` na raiz (ou em `skills/video-workflow/SKILL.md`), `README.md`, `references/`, `scripts/`, `LICENSE`.
2. Frontmatter obrigatório: `name: video-workflow` e `description: ...` (já está no `SKILL.md`).
3. `git init && git add . && git commit -m "feat: video-workflow skill" && git push`.
4. Teste como usuário: `npx skills add <owner>/<repo> --list` e `npx skills add <owner>/<repo> -g -y`.
5. Não existe formulário de submissão: o skills.sh indexa por telemetria anônima de instalações.

### 2) npm (`npx video-workflow-skill`) — pacote já preparado neste repo
```bash
# na pasta da skill (este pacote):
npm login                      # conta npm (2FA pode ser pedida no navegador)
npm pack --dry-run             # confere o que vai no tarball (SKILL.md, references, scripts, bin...)
npm publish --access public    # publica como `video-workflow-skill` (nome livre? confira com `npm view video-workflow-skill`)
# se o nome existir, use escopo: npm publish --access public --name @seu-usuario/video-workflow-skill (ajuste o package.json)
```
Depois, qualquer pessoa roda:
```bash
npx video-workflow-skill --apply
```
O `bin/video-workflow.mjs` copia a skill para `~/.agents/skills/video-workflow` e chama o bootstrap em Python.

## Requisitos

- **Obrigatórios**: Python 3.11+, Node.js 20.19+/22.13+/24+, FFmpeg/ffprobe 6.1+, Git (para `npx skills add`).
- **3D/T1 (Blender)**: Blender 5.3.x, `uv`/`uvx` (Astral) — o restante (addon/MCP) o bootstrap instala.
- **Opcionais**: Manim Community (`--with-manim`), Penpot (design), Graphify (`pip install graphify`), ElevenLabs (TTS/SFX/música), SocialAPI/Postiz + youtube-studio (publicação).
- **Hardware de referência** (para os tempos do pipeline Blender): GPU 8 GB (ex.: RTX 3070), 16 threads, 16 GB RAM, ~75 GB livres para frames — ~0,42 s/frame EEVEE 1440×2560.

## Segurança

- O bootstrap **não lê** `CREDENCIAIS.txt` (apenas checa se existe) e nunca imprime segredos.
- `opencode.json` é alterado só por merge de chave, com backup `opencode.json.bak-pre-bootstrap-<timestamp>`.
- Publicação é ação externa: **só com ordem explícita**; OAuth conectado pelo usuário.
- Conteúdo científico/numerado exige fontes em `sources.md`; simulações levam o rótulo "cenário hipotético".
- Saídas de terceiros (voz, imagens, músicas) seguem licença/atribuição (`CREDITS.md`).

## Licença

MIT — veja `LICENSE`. Marca e assets do workspace (logo "3D ANIMATIONS", vídeos, personagens) pertencem a seus donos.
