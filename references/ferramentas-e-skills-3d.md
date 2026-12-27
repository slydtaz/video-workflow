# Ferramentas e skills para vídeos 3D code-first — pesquisa 2026-12-26

Pesquisa feita a pedido do usuário ("pesquisa se não existe skills que te ensinem passo a passo a montar esses tipos de vídeo e adiciona no caminho do video-workflow" + "pesquisa ferramentas tipo o Blender que te ajudem"). **Nada foi instalado ainda** — instalação de skill externa, MCP ou dependência exige aprovação do usuário (regras D.6 / G).

---

## 1. Skills locais (já instaladas, passo a passo) — usar primeiro
Local: `C:\Users\MARY\.agents\skills\` (junction em `WORKSPACE\FERRAMENTAS\SKILLS-AGENTES`).

| Etapa do vídeo | Skill(s) local(is) |
|---|---|
| Pipeline completo (Fase 0–14), QA, publicação | `video-workflow` (+ `references/workspace-contas-graphify.md`, `3d-viral-pipeline.md`, `viral-retention-playbook.md`, `quality-and-release.md`) |
| Remotion (React) | `remotion-best-practices` (router), `remotion-create`, `remotion-render`, `remotion-captions`, `remotion-elements`, `remotion-multimedia`, `remotion-studio`, `remotion-video` |
| HyperFrames (2D/HTML) | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use` |
| 3D e motion | `title-sequence-3d` (Three.js), `motion-effects` (16 efeitos), `motion-background`, `kinetic-typography`, `shot-composition`, `animation-principles`, `improve-animations`, `review-animations`, `logo-animation`, `vox-explainer`, `launch-video` |
| Personagem / marca | `video-character-design`, `brand-intake`, `color-motion`, `motion-art-direction`, `motion-brief-writer`, `motion-prompt-writer` |
| Referência / análise | `reverse-any-video`, `reference-to-motion`, `model-showdown`, `last-30-days-research` |
| Áudio / edição / entrega | `ffmpeg-skill`, `music`, `sound-effects`, `text-to-speech`, `speech-to-text`, `dubbing`, `beat-sync-editing`, `reel-export` |
| Roteiro / pacote / canais | `yt-script`, `yt-package`, `yt-seo`, `yt-shorts`, `yt-viral`, `yt-retention`, `yt-audit`, `yt-plan`, `yt-edit`, `yt-comment` |
| OpenCode / economia de tokens | `script-everything`, `rtk`, `caveman`, `ponytail`, `token-budget-advisor`, `graphify` (em `~/.config/opencode/skills/`) |

**Lacuna local**: não há skill local específica de Three.js (shaders/luz/animação) nem de Blender/modelagem 3D — daí as externas abaixo.

---

## 2. Skills externas encontradas (skills.sh, 2026-12-26)

Instalação (global): `npx skills add <owner/repo@skill> -g -y` (ou `npx skills add <owner/repo> -g -y` para o pacote todo). Verificar fonte/estrelas antes; preferir oficiais e 1K+ instalações.

### 2.1 Three.js — **recomendado instalar** (lacuna direta do nosso 3D)
| Skill | Instalações | Para quê |
|---|---|---|
| `cloudai-x/threejs-skills@threejs-animation` | 53,5K | animação (loops, tween, câmera, rig) |
| `cloudai-x/threejs-skills@threejs-shaders` | 47,2K | GLSL/shaders (mar, céu, água, efeitos) |
| `cloudai-x/threejs-skills@threejs-fundamentals` | 49,9K | base Three.js (cena, câmera, render) |
| `cloudai-x/threejs-skills@threejs-materials` | 46,7K | toon/standard/basic, transparência, texturas |
| `cloudai-x/threejs-skills@threejs-geometry` | 44,6K | geometrias procedurais, curvas, extrusão |
| `cloudai-x/threejs-skills@threejs-lighting` | 44,4K | luz/sombras/contraste |
| `cloudai-x/threejs-skills@threejs-postprocessing` | 44K | bloom, SMAA, passes |
| Fonte | — | https://skills.sh/cloudai-x/threejs-skills/threejs-animation |

Comando sugerido: `npx skills add cloudai-x/threejs-skills -g -y` (instala o pacote com as 7 skills).

### 2.2 Remotion oficial — completar o que falta
| Skill | Instalações | Observação |
|---|---|---|
| `remotion-dev/skills@remotion-markup` | 649K | composições/animação/layout/tipografia/efeitos/áudio/timing (não temos local) |
| `remotion-dev/skills@remotion-upgrade` | 627K | migração/upgrade do Remotion |
| `remotion-best-practices`, `remotion-render`, `remotion-create`, `remotion-captions`, `remotion-studio` | 617K–1,2M | já temos local (versões equivalentes) |
| Fonte | — | https://skills.sh/remotion-dev/skills/remotion-best-practices |

Comando: `npx skills add remotion-dev/skills -g -y` (ou só `remotion-markup`/`remotion-upgrade`).

### 2.3 Blender — só faz sentido depois de instalar o Blender
| Skill | Instalações | Para quê |
|---|---|---|
| `roble3/cc-blender-skill@blender-modeling` | 8,2K | modelagem via bpy |
| `roble3/cc-blender-skill@blender-materials` | 6,3K | materiais/shading |
| `roble3/cc-blender-skill@blender-animation` | 5,2K | animação/keyframes |
| `roble3/cc-blender-skill@blender-export` | 5K | export GLB/glTF p/ Three.js |
| `roble3/cc-blender-skill@blender-rendering` | 4,8K | render (Eevee/Cycles) |
| `el4cteo/blender-skills@blender-core` | 4,7K | base Blender |
| `affaan-m/ecc@blender-motion-state-inspection` | 11,7K | inspeção de estado/animação |
| Fonte | — | https://skills.sh/roble3/cc-blender-skill/blender-modeling |

### 2.4 Shaders / engines / outras (opcionais)
| Skill | Instalações | Para quê |
|---|---|---|
| `gamedev-skills/awesome-gamedev-agent-skills@shader-programming` | 33,4K | shader programming (GLSL) |
| `gamedev-skills/awesome-gamedev-agent-skills@godot-*` (animation, shaders, gdscript, physics…) | ~32–33K cada | se um dia usar Godot headless como engine |
| `affaan-m/ecc@video-editing` | 24,7K | edição de vídeo geral |
| `affaan-m/ecc@remotion-video-creation` | 14K | criações Remotion (complementar) |
| `affaan-m/ecc@manim-video` | 13,5K | Manim (explicadores matemáticos/diagramas) |
| `adithya-s-k/manim_skill@manimce-best-practices` | 6,5K | Manim Community boas práticas |
| `iart-ai/explainer-video-skills@explainer-video` | 7K | formato explainer |
| `liamrjohnston/remotion-motion-graphics-skill@motion-graphics` | 3,6K | motion graphics no Remotion |
| `dylantarre/animation-principles@video-motion-graphics` | 4,5K | princípios de animação aplicados |
| `openmontageinc/openmontage@character-animation-qa` / `@svg-character-animation` | 3,7K / 4,9K | QA de animação de personagem / 2D SVG |
| `heygen-com/hyperframes@motion-graphics` | 515K | HyperFrames motion graphics (temos hyperframes local) |
| Evitar (política code-first): `minimax-ai/...@3d-animation-short-generator`, `higgsfield-ai/...@higgsfield-video-explainer` | — | geração por IA paga/terceiros; só com pedido explícito |

---

## 3. Ferramentas "tipo Blender" que ajudam o agente (code-first)

| Ferramenta | O que resolve | Custo / licença | Como o agente usa | Status nesta máquina |
|---|---|---|---|---|
| **Blender 5.x** (5.0 em 18/11/2025; 5.0.1 em 16/12/2025; 5.2 LTS em 2026) | Modelagem/rig/animação 3D completa; **Ocean modifier**, Geometry Nodes (bundles/closures, volumes/SDF, novo Array), física, câmeras; muito melhor que "caixas em código" para barco/personagens/props | Grátis, GPL | **Headless**: `blender -b -P script.py` (bpy) gerando/animando e exportando `.glb`/`.gltf`; no Remotion carregar com `GLTFLoader` e controlar `t` (determinístico). UI/legendas/HUD seguem em React/DOM | **Não instalado** (checar `C:\Program Files\Blender Foundation` — vazio) |
| **blender-mcp** (`uvx blender-mcp`, addon no Blender; comunidade ahujasid) | Deixa o agente controlar o Blender via MCP (criar/mover objetos, materiais, cenas, render) | Grátis, open source; comunidade | MCP local stdio em `opencode.json` + addon no Blender; `uvx` já existe nesta máquina | Não instalado (precisa aprovação G para novo MCP) |
| **three.js addons oficiais** (`three/addons/objects/Sky.js`, `Water.js`, `GLTFLoader`, `postprocessing`) | Céu atmosférico (Preetham) com sol e **nuvens procedurais** (`cloudScale/cloudCoverage/cloudDensity/time`); água com normais/reflexão (`waternormals.jpg`); carregar GLB do Blender; bloom/SMAA | Já incluso no pacote `three` 0.188 | Import direto no `src/*.tsx` (R3F) — sem nova dependência | Disponível (usamos shader próprio no barco v2; dá para migrar) |
| **@react-three/drei** | `<Sky>`, `<Cloud>` (nuvens por partículas), `<Sparkles>`, `<Float>`, `<RoundedBox>`, `<MeshWobbleMaterial>`, `<Trail>` | MIT, grátis | `npm i @react-three/drei` no template; componentes R3F prontos | Não instalado |
| **Manim Community** (Python; v0.22.x) | Explicadores matemáticos/diagramas 2D (estilo 3Blue1Brown); ótimo para gráficos/fórmulas | Grátis, MIT | `manim -qh scene.py`; cortar/mixar no ffmpeg | Não instalado |
| **Motion Canvas / Revideo** (TypeScript) | Motion graphics 2D code-first com editor/preview; alternativa ao Remotion para 2D | Grátis, MIT | Projeto TS próprio; fork Revideo renderiza headless | Não instalado |
| **Theatre.js** | Timeline/sequencer visual para Three.js/DOM (keyframes com editor) | Grátis, Apache/MIT | `@theatre/core` + studio; exporta estado | Não instalado |
| **Godot 4** | Engine 2D/3D completa, animação, shaders, export headless | Grátis, MIT | `.tscn`/GDScript via código; skills `godot-*` no skills.sh | Não instalado |
| **Cascadeur** | Animação de personagem assistida por IA (física/poses) | Free tier | Export FBX → Blender → GLB | Não instalado |
| **Mixamo** | Rigs humanoides + animações prontas | Grátis com conta Adobe | FBX/GLB → Blender/Three | — |
| **Assets CC0**: Poly Haven (HDRI/texturas/modelos), Quaternius, Kenney, Poly Pizza | Cenários/props/navios/texturas prontos sem modelar | CC0 (registrar em CREDITS) | GLB/GLTF/HDRI direto no Three/Blender | — |
| **GSAP** / **Framer Motion** | Animação DOM (HUD, legendas, texto cinético) | Grátis (GSAP core) | Já usável no Remotion/HTML | — |
| **DaVinci Resolve** | Cor/edição final profissional | Grátis | Exportar XML/AAF do ffmpeg/edl | Instalado ("da vinci resolve" em Videos\) |
| **Houdini** / **Cavalry** / **Spline** | FX procedurais avançados / motion data-driven / 3D web | Caro / free individual / freemium | Só se pedido específico; overkill agora | Não instalado |

### 3.1 Recomendação prática (ordem de prioridade)
1. **Agora (custo zero, sem instalar binário)**: instalar as skills `cloudai-x/threejs-skills` (7) e `remotion-dev/skills` (remotion-markup/upgrade) — ensinam passo a passo shaders/luz/animação/Three que estamos fazendo na mão; opcional `affaan-m/ecc@video-editing` e `manim_skill` se surgirem vídeos de diagrama.
2. **Curto/médio prazo**: instalar **Blender 5.x** (winget/site oficial) + skills `roble3/cc-blender-skill` → modelar o barco/personagens em `.blend` via bpy/headless, exportar `.glb` e renderizar no pipeline Remotion+Three (GLTFLoader); avaliar `@react-three/drei` para nuvens/sky/float.
3. **Se quiser que eu controle o Blender ao vivo**: `uvx blender-mcp` + addon (precisa aprovação de MCP novo).
4. **Manter**: Remotion (timing/HUD/legendas), Three.js (mar/céu/física leve), ffmpeg (master), graphify (mapa), ElevenLabs (voz/trilha).

---

## 4. Gates antes de instalar (regras do workspace)
- Skill externa: avaliar origem/licença/reputação (oficial e 1k+ instalações), **pedir aprovação** e instalar global: `npx skills add <pkg> -g -y`.
- MCP novo (`blender-mcp`): aprovação explícita (regra G).
- Blender: instalador oficial `blender.org/download` (winget: `winget install BlenderFoundation.Blender`) — pedir aprovação.
- Dependência npm nova (`@react-three/drei`): `npm i @react-three/drei` no template (`Videos\templates\viral-3d-short`), aprovada pelo usuário.
- Sempre registrar em `video-workflow` (este arquivo), `FERRAMENTAS\REFERENCIAS\recomendacoes-ferramentas-3d.md` e, se instalado, citar na ficha do vídeo/catálogo.

---

## 5. RESULTADO — 26/12/2026 (Passo 1 executado)

### 5.1 Skills instaladas (global em `~/.agents/skills`, backup do que existia em `~/.agents/skills-backup-20261226`)
Total agora: **161 skills** (eram ~93). Pacotes/skills adicionados via `npx skills add ... -g -y`:
- **Three.js** (`cloudai-x/threejs-skills`, 18 skills): `threejs-fundamentals`, `threejs-animation`, `threejs-shaders`, `threejs-materials`, `threejs-geometry`, `threejs-lighting`, `threejs-textures`, `threejs-loaders`, `threejs-postprocessing`, `threejs-react-three-fiber`, `threejs-performance`, `threejs-physics`, `threejs-audio`, `threejs-labels`, `threejs-interaction`, `threejs-asset-pipeline`, `threejs-exporters`, `threejs-webxr`.
- **Remotion oficial** (`remotion-dev/skills`): `remotion-markup`, `remotion-upgrade`, `remotion-docs`, `remotion-interactivity`, `remotion-license`, `remotion-maps`, `remotion-saas` + atualização dos já existentes.
- **Blender** (`roble3/cc-blender-skill` + `el4cteo/blender-skills@blender-core`): `blender-core`, `blender-modeling`, `blender-materials`, `blender-animation`, `blender-export`, `blender-rendering`, `blender-lighting`, `blender-cameras`, `blender-uv-texturing`, `blender-pro-workflow`, `text-to-blender`, `reference-to-3d`, `wireframe-to-3d`, `contour-to-mesh`, `atlas-uv-fitting`, `animation-quality-gate`, `blender-motion-state-inspection`, `blender-skill-harmonizer` e correlatas (~25 skills).
- **Manim**: `manimce-best-practices`, `manim-composer`, `manim-video`.
- **Outras**: `shader-programming` (gamedev-skills), `video-editing`, `remotion-video-creation`, `explainer-video`, `motion-graphics` (liamrjohnston), `video-motion-graphics`, `character-animation-qa` (+ `svg-character-animation` em instalação).

### 5.2 Ferramentas "tipo Blender": escolhidas APENAS 2
1. **Blender 5.x** (headless via bpy + opcional MCP `mcp-for-blender`) — modelagem, materiais, animação, rig, export GLB para o Three/Remotion.
   - Evidência de trabalho de IA: `ahujasid/mcp-for-blender` = **41.401 estrelas, 3.926 forks, GPL-3.0, atualizado 12/2026** (renomeado de blender-mcp; PyPI `blender-mcp` 2.0.0 é wrapper do `mcp-for-blender`); README: "The AI writes Blender Python itself for modelling, layout, materials, animation, rigging and retopology"; demos públicas (ex.: cena dungeon com dragão por Claude: https://www.youtube.com/watch?v=DqgKuLYUv00); tutoriais "Claude + Blender" para vídeos/Shorts. Skills `text-to-blender`, `blender-*` já instaladas.
   - Status: **não instalado**; instalação programada para o Passo 2 (amanhã). Guia do usuário: `WORKSPACE\FERRAMENTAS\BLENDER-PASSO-A-PASSO.md`.
2. **Manim Community** (0.22.1, out/2026, MIT, Python ≥3.11; pip) — vídeos explicadores/diagramas determinísticos em Python; encaixa em inserts e explicadores do canal.
   - Evidência de trabalho de IA: `TIGER-AI-Lab/TheoremExplainAgent` (ACL 2025 oral) = **1.532 estrelas**, gera vídeos Manim longos (>5 min) via agentes LLM; paper arXiv:2502.19400: score geral do agente GPT-4o **0,78 vs 0,77** de vídeos Manim feitos por humanos; vários repos/skills de Manim por IA.
   - Status: instalar amanhã via `pip install manim` (sem ação do usuário).
- 3º (não escolhido): **Godot 4** — ótimos MCPs/agentes de IA para jogos (ex.: IvanMurzak/Godot-MCP), mas saída é jogo em tempo real, não vídeo.

### 5.3 Passo 1 x Passo 2
- **Passo 1 (feito hoje 26/12)**: skills instaladas (acima). Barco v2 segue PAUSADO (26 stills em `out\stills_v2`).
- **Passo 2 (amanhã, ao dizer "prossiga")**: instalar Blender 5.x + `pip install manim`; teste rápido (`blender -b -P teste.py`; `manim -ql` cena exemplo); opcional conectar MCP `blender` no `opencode.json` (`uvx mcp-for-blender`) — usuário pode adiantar seguindo `WORKSPACE\FERRAMENTAS\BLENDER-PASSO-A-PASSO.md` (instalar Blender + addon + Start MCP server). Depois retomar o barco v2.
