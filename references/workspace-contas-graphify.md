# Workspace único, contas, credenciais e Graphify (política permanente — 2026-12-25)

Vale para **todo** vídeo (short ou longo), de qualquer modo de acionamento. Substitui os caminhos antigos (`Videos\shorts\...`, `Videos\ENTREGA-...`).

## 1. Raiz única
```
C:\Users\MARY\Videos\WORKSPACE\
```
(atalho: `Videos\WORKSPACE`)

```
WORKSPACE\
├── ENTREGAS\                 ← área do usuário: SÓ vídeo pronto + thumbnail
│   └── <video>\
│       ├── video_v1.mp4      ← 1ª entrega
│       ├── video_v2.mp4      ← próxima revisão (nunca sobrescrever a anterior)
│       ├── LEIA-ME.txt       (status curto, opcional)
│       └── thumbnails\
│           ├── thumb_v1.jpg  (1440×2560)
│           └── thumb_v2.jpg
├── CONTAS\
│   └── <CONTA>\              ex.: 3D-ANIMATIONS
│       ├── CREDENCIAIS.txt   (template/credenciais — ver §3)
│       ├── SHORTS\           projetos de short (até ~3 min)
│       │   └── <slug>\
│       └── LONGOS\           projetos de vídeo longo (5–20 min)
│           └── <slug>\
├── FERRAMENTAS\
│   ├── TEMPLATE-REMOTION\    (template 3D; junction p/ Videos\templates\viral-3d-short)
│   ├── SCRIPTS\              (scripts reutilizáveis)
│   ├── MARCA\                (avatar, banners, watermark)
│   ├── REFERENCIAS\          (pesquisas)
│   ├── SKILLS-AGENTES\       (junction p/ ~/.agents/skills)
│   └── SKILLS-OPENCODE\      (junction p/ ~/.config/opencode/skills)
├── CATALOGO\
│   ├── 00-INDICE.md          (mapa em texto: vídeos, status, links)
│   ├── conta-<CONTA>.md      (redes/handles/status — SEM senhas)
│   ├── pipeline-producao.md
│   └── videos\<video>.md     (ficha: tipo, duração, status, paths, links, fatos)
├── graphify-out\             (grafo: GRAPH_REPORT.md, graph.html, obsidian\, graph.json)
├── .graphifyignore
└── LEIA-ME.md
```

## 2. Onde criar projeto e onde entregar
- **Projeto novo**: `WORKSPACE\CONTAS\<CONTA>\SHORTS\<slug>` (short) ou `WORKSPACE\CONTAS\<CONTA>\LONGOS\<slug>` (longo 5–20 min).
  - Copiar do template `WORKSPACE\FERRAMENTAS\TEMPLATE-REMOTION` (sem `out\`); `node_modules` por junction para o template (economiza espaço; sobrevive a mover o projeto na mesma unidade).
  - Nomes de vídeo: `3d-NN-<slug>` para shorts (ex.: `3d-03-barco`), `<slug>` para longos.
- **Entrega (área do usuário)**: `WORKSPACE\ENTREGAS\<video>\video_v1.mp4` + `thumbnails\thumb_v1.jpg`.
  - Revisão nova = `video_v2.mp4` + `thumb_v2.jpg`; **nunca sobrescrever versão anterior**; não apagar/alterar entrega existente sem ordem.
  - A pasta `ENTREGAS\` contém SÓ entregas (vídeo, thumbnail, LEIA-ME). Código, `out/`, áudio e stills ficam no projeto.
- **Mover/renomear diretório de projeto**: obrigatório rotacionar chats do OpenCode (regra global O) — `opencode-chat-rotate plan/apply/verify` + atualizar caminhos fixos em scripts/ps1/py e docs; testar um script (ex.: `prep_audio.py`) após mover.
- Caminhos antigos `Videos\ENTREGA-2026-12-25` / `Videos\shorts` são legado (mantidos como backup); não usar para novos projetos/entregas.

## 3. Credenciais (`CONTAS\<CONTA>\CREDENCIAIS.txt`)
- Um `.txt` simples por conta, com campos: e-mail principal, YouTube, Instagram, TikTok, Facebook, X, serviços (ElevenLabs, SocialAPI, Vercel, Google Cloud/YouTube API, OpenCode, VPS) e `observacoes`.
- **Senha/2FA/tokens NUNCA são lidos pelo agente.** Ler o arquivo somente por um parser que **descarta linhas de chave sensível** (`senha`, `password`, `2fa`, `backup`, `codes`, `token`, `secret`, `api key`, `client secret`, `refresh token`) antes de qualquer saída; nunca imprimir o arquivo bruto, nunca colar em chat/log/grafo/catálogo.
  - Exemplo de leitura segura (PowerShell/Python): iterar linhas; se `chave.strip().lower()` contiver termo sensível → ignorar (nem mostrar o valor); mostrar só chaves não sensíveis (email, @, url, `observacoes`).
- **A maioria das contas é OAuth (sem senha).** O método de login fica em `observacoes` (ex.: "conta Oauth sem senha", `youtube-studio` MCP, `client_secret.json` em `C:\Users\MARY\.youtube-mcp\`, SocialAPI, Postiz). Antes de publicar, validar o OAuth/status; nunca pedir senha no chat.
- O `CREDENCIAIS.txt` fica no `.graphifyignore` (fora do grafo e de qualquer extração semântica). Catálogo registra só redes/handles/status públicos — nunca credenciais.
- Ao criar conta nova: criar a pasta `CONTAS\<NOVA-CONTA>\{SHORTS,LONGOS}` + `CREDENCIAIS.txt` (modelo em branco) + `CATALOGO\conta-<nova-conta>.md`.

## 4. Catálogo em texto + Graphify (obrigatório)
Objetivo: mapear o código do vídeo e o workspace para o agente consultar barato (menos tokens) e não se perder.

### 4.1 Catálogo
- `CATALOGO\00-INDICE.md`: tabela de todos os vídeos (tipo, duração, status, caminho da entrega, caminho do projeto).
- `CATALOGO\videos\<video>.md`: ficha do vídeo — ficha técnica (resolução, fps, duração, LUFS), status (publicado / em produção / aguardando revisão), paths de projeto/entrega, roteiro resumido, ferramentas/fatos, links publicados.
- Atualizar a ficha SEMPRE que: o status mudar (ex.: aprovado → render → entregue → publicado), uma nova versão for entregue (`video_v2`), ou links de publicação forem gerados. Registrar os links em `CATALOGO\videos\<video>.md`.

### 4.2 Graphify
- Corpus: `WORKSPACE` (docs + `CATALOGO` + código-fonte dos projetos + scripts + LEIA-MEs). `.graphifyignore` exclui `**/node_modules/`, `**/out/`, `**/public/`, mídias (`*.mp4, *.jpg, *.png`), `CREDENCIAIS.txt`, junctions de template/skills e `graphify-out/`.
- Quando rodar:
  - **Sempre que criar um vídeo/projeto novo** ou terminar a produção (código + docs + entrega): rodar o pipeline (AST + semântica + export) ou, no mínimo, `graphify update .` para código e atualizar a ficha do catálogo + `graphify update .`.
  - Depois de mudar docs/catálogo: refazer a extração semântica (2 chunks de docs via subagentes quando ≤ ~25 docs; mais chunks se crescer) e `cluster/build/export`.
  - Depois de mudar código: `cd WORKSPACE && graphify update .` (AST local, sem LLM; `--force` se refatorou removendo símbolos).
- Saídas em `WORKSPACE\graphify-out\`: `GRAPH_REPORT.md`, `graph.html`, `obsidian\` (vault + canvas), `graph.json`, `manifest.json`; benchmark `graphify benchmark graphify-out/graph.json`.
- Consultar antes de varrer arquivos: `graphify query "<pergunta>" --budget 400`, `graphify explain "<arquivo/símbolo>"`, `graphify path "A" "B"`, `graphify god-nodes`.
- Passos detalhados do pipeline (detect → AST → 2 chunks semânticos em subagentes → merge → cluster/analyze/report → labels → obsidian/html → benchmark → cleanup) estão no histórico da sessão e no skill `graphify`; scripts auxiliares em `WORKSPACE\FERRAMENTAS\SCRIPTS` (`make_contact.py` etc.). Nunca incluir credenciais no corpus.

## 5. Checklist de entrega (novo padrão)
1. Projeto em `CONTAS\<CONTA>\SHORTS\<slug>` ou `LONGOS\<slug>`; caminhos dos scripts apontando para o novo local.
2. QA técnico: `ffprobe` 1440×2560 60 fps, `verify.py` 0 FAIL, `loudness.py` −14 ±0,5 LUFS / TP ≤ −1,5, `caption_qa.py` 0 erros, `blackdetect` 0, `video_qa_frames.py` + QA visual (V02/V03) ≥ 8,5 e 0 erros altos/médios.
3. Copiar para `ENTREGAS\<video>\video_v1.mp4` (ou próxima versão `video_vN.mp4`), thumbnail `thumbnails\thumb_vN.jpg`, atualizar `ENTREGAS\<video>\LEIA-ME.txt`.
4. Atualizar `CATALOGO\videos\<video>.md` + `CATALOGO\00-INDICE.md`; rodar `graphify update .`.
5. Publicar SÓ com ordem explícita (ou conta nomeada no pedido); depois gravar links no catálogo; **senhas nunca são lidas** — usar OAuth/status.
