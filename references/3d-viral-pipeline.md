# Pipeline 3D viral code-first (Three.js + Remotion) — estilo "E Se?" / "In This Town"

Referência estudada: **"E se você tivesse IA em 2004?" — canal E Se?** (445k views, 12 min, 1920×1080 30 fps, 3D). Análise visual via modelos de visão (V02/V03) + página do curso "Estúdio Animado" + artigo dev.to "Claude Code + three.js + Remotion". Conclusão: **personagem 3D feito em código**, renderizado frame-exato no PC, sem Blender obrigatório.

## 1. O que é o estilo (spec visual extraída dos frames)
- **3D toon/cel-shaded com contorno preto** (~2–3 px), formas simples e arredondadas; NÃO é Pixar/realista.
- **Personagem chibi** (~3,3–3,7 cabeças): cabeça esfera achatada (1,5–1,8× largura do torso), torso caixa/cápsula, braços/pernas cilindros 8–12 lados, mãos "luva" (esferas achatadas), olhos pretos ovais com **1 ponto branco de brilho**, boca linha curva, cabelo calota esférica (50–60% da cabeça, inclinada 10–25°).
- **Contorno**: inverted hull por peça (duplicar malha, expandir ~1–2% pelas normais, `MeshBasicMaterial({color:'#10131A', side:THREE.BackSide})`), sem castShadow. Nunca Sobel global.
- **Materiais**: `MeshToonMaterial` com `gradientMap` de **3 níveis** (90/175/255) e `NearestFilter`.
- **Luzes**: `HemisphereLight` forte e difusa + **1 DirectionalLight** (cima/esquerda, shadow map 1024², `PCFSoftShadowMap`, frustum apertado). Sem SSAO/GTAO, sem reflexos, sem DOF, sem bloom. Contato = manchas elípticas (textura radial) sob pés/móveis. Vinheta 10–18% via CSS. `SRGBColorSpace`, `NoToneMapping`.
- **Paleta** (2004 BR nostálgico): pele `#F1E3BE`; contorno `#10131A`; cabelo `#593126`/`#111721`; paredes `#C9CCB6`/`#D4D7D2`; armários `#50AF72`; bancada `#F1EFDA`; piso `#DFDDC5`/rejunte `#AAA995`; madeira `#A35E46`/`#633C31`; calça `#1B2938`; mãos `#3E4856`; roupas `#22B982` (verde), `#DE7E9D` (rosa), `#7544AE` (roxo), `#E78322` (laranja), `#FFCF3A` (amarelo/Protagonista).
- **Props 2004 modelados com primitivas**: PC CRT (caixa traseira + moldura + tela cinza-esverdeada + botão), teclado (base + teclas instanciadas), gabinete, mesa/cadeiras (caixas), caderno (caixa fina + `CanvasTexture` com letra), celular tijolão (caixa + LCD + 3×4 teclas + antena), sofá (base/encosto/braços/almofadas), armários (caixas + puxadores), piso (plano único com grade em `CanvasTexture`).
- **Câmera**: cortes cinematográficos (wide, close de mãos top-down, over-shoulder, medium 3/4). `fov` vertical 16:9: wide interior 42–48°, close top-down 30–36°, medium 34–40°. Em 9:16 reenquadrar: fov 45–55° médios, 60–65° interiores largos, close 30–36°.
- **HUD narrativo**: canto sup. esquerdo, pílula preta `#090D14` 90–95% opaca, ~22% do menor lado de largura, proporção 2,2:1; dígitos 7-segmentos vermelhos `#C72A3C` (apagados `#401A24`), texto "2004 / DIA N" (SVG/DOM sobre o canvas, nunca no Three.js).
- **Legendas**: palavra por palavra, branco bold com contorno preto, na base (safe zone 22%); nunca deixar palavra de 1 letra sozinha (juntar com a próxima).
- **Ritmo**: cortes a cada 1,5–3 s; voz + SFX + trilha; cortes alinhados a grade ~96 BPM; silêncio/impacto no twist.

## 2. Estrutura de história (short 25–35 s)
1. **Hook (0–2 s)**: pergunta impossível + imagem 3D estranha + HUD "2004 / DIA 1".
2. **Problema (2–8 s)**: mostra o mundo (internet discada, PC lento, programar leva meses).
3. **Personagem (8–18 s)**: o protagonista usa a IA e resolve algo (loja da mãe, tarefa, cidade).
4. **Escalada (18–26 s)**: consequência cresce (plataforma da cidade, todo mundo usa).
5. **Twist/callback (26–31 s)**: retoma a frase do hook com virada ("...exceto ele" / "o futuro espera alguém começar").
6. **Loop/CTA (31–35 s)**: pergunta + "Segue pra parte 2" + HUD volta ao início.

## 3. Pipeline de produção
1. **Roteiro**: 6–8 frases (pt-BR), VO ~28–33 s; `hookscore.py` no hook.
2. **Voz**: ElevenLabs `creative_generate_speech` (voz pt-BR Pedro `nttpiX4gdPfWKzBEKOzX` ou similar; `eleven_multilingual_v2`); baixar cada cue. Rascunho: SAPI.
3. **Timing**: definir `data-start` de cada cue/shot; cortes em cima da fala; SFX nos verbos/objetos ("pop" no objeto que aparece, whoosh no corte, chime no boot da IA).
4. **Código 3D (Remotion + R3F + Three.js)**:
   - Template: `C:\Users\MARY\Videos\WORKSPACE\FERRAMENTAS\TEMPLATE-REMOTION` (junction → `Videos\templates\viral-3d-short`; Remotion 4 + `@remotion/three` + `@react-three/fiber` + `three 0.188`).
   - Composição 1440×2560, **60 fps**, `useCurrentFrame()` → TODO o estado (câmera, poses, grow(), cores) é função do frame; sem `Date.now()`/`Math.random()` (PRNG semeado).
   - `ThreeCanvas width={1080} height={1920} dpr={0.5}` (render interno 540×960; HUD/legendas em DOM nativo 1080×1920).
   - Canvas: `gl={{antialias:false, alpha:false, stencil:false}}`; orçamento <100 draw calls, 20–30k tris; geometrias/materiais/texturas reutilizados fora do frame.
   - Cena: `Scene.tsx` com room/props + `ToonCharacter` (rig por grupos: corpo, braço esq/dir com pivô no ombro, perna, cabeça; poses por rotação em `useCurrentFrame`).
   - Câmera: `CameraRig` com lista de shots `{start,end,pos,target,fov}` e interpolação suave (`easeInOut`) — cortes secos entre shots.
   - Texto na tela legível: DOM overlay (HUD 7-seg, títulos, legendas) por cima do canvas.
5. **Render Remotion** (local, sem nuvem):
   - Teste: `npx remotion still src/index.ts <Comp> out/test.png --frame=10 --gl=swangle` (~30–40 s com startup).
   - Render: `npx remotion render src/index.ts <Comp> out/short.mp4 --gl=swangle --concurrency=1 --codec=h264 --crf=20 --gl=swangle` (usar `--frames=A-B` para renderizar em blocos de 2–4 s e juntar com `ffmpeg-skill/join.py` se o contexto WebGL cair).
   - Em máquina sem GPU: começar em 540×960 (dpr 0.5); se lento, reduzir para 360×640 / sombras 512² / trocar sombras por manchas de contato.
   - Scan de integridade: procurar frames pretos E flicker de 1 frame (diferença entre frames consecutivos) — o contexto WebGL pode morrer após ~20 min; re-renderizar só o trecho quebrado.
6. **Pós/entrega**: `ffmpeg-skill verify.py`, `loudness.py` (−14 LUFS), legendas queimadas via DOM (ou `caption.py`), thumbnail (frame do hook), `metadata.md`, `CREDITS.md`.

## 4. Modelos (política: grátis OpenCode + Vercel Token Pass open-weight do plano US$ 5; nunca Pro/pago)
| Função | Melhor escolha | Por quê |
|---|---|---|
| **Análise de imagens/frames (profunda)** | `vercel/moonshotai/kimi-k3.1-pro` (V03) | Vision + tools + raciocínio forte; melhor para extrair spec técnica de frames (testado, excelente) |
| **Análise de imagens em volume (muitos frames)** | `vercel/zai/glm-5.3-flash` (V02) | Multimodal rápido/barato; ótimo para descrever estilo/paleta (testado) |
| **Análise/roteiro/código geral** | `vercel/deepseek/deepseek-v4.1-flash-1214` (V01) / `-fast` (V05) | Multimodal, tool calling paralelo, 1M ctx |
| **Alternativa grátis visão** | `opencode/nemotron-3.5-super-vl-free` (O03) | Vision + raciocínio grátis (se cota disponível) |
| **Vídeo (frames + áudio)** | amostrar frames com `ffmpeg` + V03 (deep) / V02 (volume) + `creative_transcribe_audio`/whisper | Não há modelo de vídeo nativo grátis; visão sobre frames + transcrição |
| **Geração de vídeo IA** | `elevenlabs.creative_generate_video` (pago; blocked no free) | Só com aprovação de custo |
| **Geração de imagem** | `gemini-nano-banana-3` / `gemini-nano-banana-2.1` (consistência de personagem/edição), `bytedance-seedream-5.5` (still cinematográfico), `gpt-image-2.6-sunburst` (aderência a prompt/texto), `flux-3-image` | Escolher por tarefa; estimar créditos antes (`estimate_only: true`) |
| **Vetor/ícone** | `recraft-v4.1-pro-vector` | SVG limpo |
| **Voz** | `eleven_multilingual_v2` (pt-BR estável), `eleven_v3` (mais expressivo) | testar voz Pedro (pt-BR) |
| **Música/SFX** | `eleven_music_v2_5`, `eleven_text_to_sound_v3` | free por créditos; fallback Python local |

## 5. Template pronto e resultados medidos (2026-12-24)
- **Template**: `C:\Users\MARY\Videos\WORKSPACE\FERRAMENTAS\TEMPLATE-REMOTION` (junction → `Videos\templates\viral-3d-short`; Remotion 4.0.551 + `@remotion/three` + `@react-three/fiber 9` + `three 0.188`) com componentes reutilizáveis:
  - `src/components/Toon.tsx` (TBox/TSphere/TCyl/TCapsule/TPlane com outline inverted-hull),
  - `ToonCharacter.tsx` (chibi: tronco caixa, braços com pivô, mãos, cabeça com cabelo calota, olhos com brilho, boca; pose por props),
  - `Props.tsx` (`Room2004` com cama, estante+livros, janela, pôster, mesa + CRT com telas `ia|loja|vanderley|cidade`, teclado, cadeira, rodapé, piso xadrez),
  - `City.tsx` (`CityDiorama`: ruas, casas com telhado, árvores, carros em movimento, letreiros, crescimento `easeOutBack` por tipo, céu/sol/nuvens),
  - `CameraRig.tsx` (shots com from/to/look/fov interpolados), `Hud.tsx` (7-seg "2004 / DIA 1" com segmentos apagados escuros e acesos `#FF3B4E`), `Captions.tsx` (palavra a palavra, junta palavras de 1 letra, destaque amarelo).
- **Projeto-exemplo completo**: `C:\Users\MARY\Videos\WORKSPACE\CONTAS\3D-ANIMATIONS\SHORTS\3d-01-ia-2004` — short 9:16 34,0 s 30 fps "E se você acordasse em 2004 com uma IA no PC?" com 8 shots, VO ElevenLabs (Pedro, 6 cues), trilha ElevenLabs 34 s, 8 SFX procedurais (`make_sfx_3d.py`), mix `build_mix.py` (40 inputs → −14,5 LUFS), render em 8 chunks de 128 frames + concat + mux (`render_all.ps1`).
- **Tempos medidos nesta máquina** (Ryzen 7 2700, 16 GB, sem GPU dedicada):
  - `npx remotion still src/index.ts IA2004 out/x.png --frame=75 --gl=swangle` ≈ 17–35 s (inclui startup/bundle).
  - `npx remotion render ... --frames=300-314 --gl=swangle --concurrency=2 --muted --codec=h264 --crf=20` ≈ 0,45 s/frame depois de ~14 s de startup (concurrency=1 ≈ 1,1 s/frame).
  - 1.020 frames em 8 chunks ≈ ~10 min no total; sempre `--muted` nos chunks e muxar o áudio masterizado no fim (`ffmpeg -c:v copy -c:a aac`).
- **QA com visão**: renderizar stills em pontos-chave (`out/stills`), pedir crítica a um subagente com `model: "vercel/zai/glm-5.3-flash"` (V02) comparando com frames de referência; corrigir e repetir até notas ≥8/10. Testado: V02 acertou problemas de HUD (dígitos 7-seg), enquadramento (close cortando boca, mão cortada), cena vazia (cidade), e confirmou HUD "2004 / DIA 1" após correção. V03 (`kimi-k3.1-pro`) gerou a spec técnica detalhada (materiais, luz, câmera, triângulos). Use V02 para volume e V03 para análise profunda; V01 para código/roteiro.
- **Aprendizado HUD 7-seg**: segmentos apagados precisam ser bem escuros (`#241017`) e finos, com gaps, senão modelos de visão (e humanos) leem "8" no lugar de "0/4"; dígitos acesos `#FF3B4E`; o dígito do "DIA" em amarelo `#FFD200` com drop-shadow dá contraste (vermelho fino sobre preto some no mobile).
- **QA final do piloto 3D** (`shorts/3d-01-ia-2004/out/final_v1.mp4`): 34,0 s 1080×1920 30 fps H.264+AAC; `ffmpeg-skill verify.py` 11/11 PASS; `loudness.py` −14,2 LUFS / TP −1,0 dBTP; `blackdetect` sem frames pretos; crítica visual V02 nos frames do MP4: 8,5/10, sem defeitos graves (HUD "2004 / DIA 1" correto). Render completo: 8 chunks × ~35 s = **4,5 min**; `final_v1.mp4` ≈ 11 MB.
- **Fluxo de áudio do piloto**: `build_mix.py` (40 inputs: música 0.17 + VOs loudnorm −16 + SFX por evento → loudnorm −14,5) gera `public/audio/mix.wav`; Remotion recebe `<Audio src={staticFile("audio/mix.wav")} />`; nos chunks usar `--muted` e muxar o mix no fim (evita dessincronia de áudio por chunk).
- **Concat no Windows**: `Set-Content -Encoding UTF8` (PowerShell 5.1) grava BOM e o ffmpeg falha em `file '...'` — usar `[IO.File]::WriteAllText(..., UTF8Encoding($false))`.
- **1440p (política 2026-12-25)**: `<Composition width={1440} height={2560}>` (9:16 1440p). ThreeCanvas usa `width/height` do vídeo e `dpr={0.5}` (interno 720×1280 → projetor upscale); overlays DOM (HUD, legendas, títulos, cards, viewfinder) ficam dentro de wrapper `position:absolute; width:1080; height:1920; transform:scale(1.3333333); transformOrigin:'top left'` — o layout 1080×1920 é preservado e renderiza nítido em 1440×2560. Stills 1440p ~7–10 s (bundle em cache); render 960 frames em 8 chunks ≈ 8–12 min. `crf=19`, `--concurrency=2 --muted --gl=swangle`.
- **Legendas sem erros**: `captions.json` + `caption_qa.py` (em `~/.agents/skills/video-workflow/scripts/`) valida tempos/tamanho/acentos/roteiro e gera SRT. Palavras ≤16 caracteres na tela; acentos obrigatórios (MÃE, NÃO, VOCÊ, VÍDEO, EDIÇÃO, HISTÓRIA, ZOOLÓGICO, INTELIGÊNCIA); textos de tela também revisados (ex.: "LOJA DA MÃE", não "MAE").
- **Expressões faciais (ToonCharacter `expr`)**: `{eyeOpen (0.1 piscando..1.3 surpreso), browY (-0.05..0.07), browTilt (+bravo/-triste), mouth (flat|smile|grin|open|o|frown|smirk), mouthScale, blush, lookX, lookY}` + helper `blinkAt(t)`. Em plano over-the-shoulder (personagem de costas), girar a cabeça (head rotation Y ~2.1–2.35 rad) nas falas-chave para mostrar a expressão; ou incluir um close frontal. Mínimo 4 expressões distintas por short.
- **Exemplos 3D** (em `WORKSPACE\CONTAS\3D-ANIMATIONS\SHORTS\`): `3d-01-ia-2004` (quarto 2004 + IA, 34 s, 1440p/60 fps), `3d-02-me-at-the-zoo` (primeiro vídeo do YouTube, 32 s, 1440p/60 fps, reusa template + `Zoo.tsx`) e `3d-03-barco` (Explicando 3D, 7 problemas, 101 s, 6060 frames, ainda mais regras em `licoes-aprendidas.md`). Entrega versionada em `WORKSPACE\ENTREGAS\<video>\video_vN.mp4` + `thumbnails\thumb_vN.jpg`.

## 6. Lições de direção/animais (aprendidas com QA barato V02 nos shorts 3d-01/3d-02)
- **Pares de câmera para cenas de PC/tela**: nunca usar over-the-shoulder de costas quando precisa mostrar expressão OU tela — o corpo tapa o monitor e o rosto some. Alternar: `screenCam` (na frente do CRT, lado direito, olhando a tela; **não renderizar o personagem** nesse shot para não tapar) → `faceCam` (do lado do CRT olhando o rosto do garoto, ex.: pos [3.25,3.15,-3.25]→[2.85,2.96,-2.62], look [0.12,2.52,-0.45], fov 44→40) → `screenCam` de novo. Falas longas: tela → rosto → tela.
- **Cabeça no PC**: balanço suave senoidal (amplitude ~0.2 rad, 1.5 rad/s) — NUNCA giro de 180°/2 rad ("girar a cabeça com tudo"); transições só por smoothstep ≥0.35 s.
- **Boca/expressões**: `grin` = só arco toroidal (sem bloco branco de dentes — vira "traço branco" acima da boca); variar expressões por beat (estresse/raiva com browTilt +0.4 e frown; surpresa "open"; foco "flat"; confiança "smirk"; euforia "grin"+blush) e nunca loop de `sin(t)` abrindo/sorrindo o tempo todo; olhos fechados no blink não podem coincidir com o pico da comemoração.
- **Teclado/CRT**: CRT recuado (z=-0.34) para o teclado (≥36 teclas 4×9 + barra de espaço, z≈0.46) ficar na frente sem atravessar; mãos/braços abaixam levemente (~-1.3 rad ±0.07–0.11 no eixo X) simulando teclas, com `sfx_click` baixinho nos frames de digitação.
- **Carros**: simular tráfego determinístico com **semáforo** (verde 4,6 s / ciclo 8 s): carro da frente limita a velocidade (gap mínimo), para antes da faixa de retenção no vermelho, acelera no verde; todos os carros se movem (nunca um parado "morto"); nunca posições fixas que se cruzam. Postes com luminária e semáforo visível; árvores fora da pista; casas em grade sem sobreposição; carros são os últimos a aparecer.
- **Fluxo de revisão antes do render**: gerar stills de CADA beat (tela, rosto, cidade, dinheiro, end card) e mandar ao revisor barato V02 ANTES do render completo; simular mentalmente pelo código onde cada câmera enquadra (direção câmera→alvo vs posição do personagem) — só renderizar quando o V02 aprovar os stills (evita 8 min de render desperdiçado).
- **Cena de dinheiro/aceno**: plano médio mais aberto (distância ~4,6, fov ~48–50) para a mão do aceno caber inteira no quadro 9:16; notas verdes presas na mão esquerda (`holdingMoney` no ToonCharacter).
- **Mostrar uso do teclado (sem tapar a tela)**: não colocar braços na frente do monitor. Usar inserts: (a) `screenCam` limpa, sem personagem; (b) **insert top-down** do teclado com `armsOnly` (câmera acima: pos ~[1.58,3.8,-1.85]→[1.58,3.6,-1.95], look [1.58,1.35,-2.28], fov ~50→47), braços com `rx≈-0.98` (mãos pousam nas teclas, y≈1.48), `rz` ±0.16 (mãos dentro do teclado: charPos x≈1.58 = centro do teclado); mãos cor de pele `#E3BE93`, raio 0.17 + **3 dedos** (boxes 0.055×0.16×0.08) para leitura clara de "digitando"; (c) `faceCam` para a expressão. Alternar tela → mãos → rosto.
- **Convenção de sinal dos braços**: no ToonCharacter, braço esquerdo (x=-0.52): Z **negativo** = para fora; braço direito (x=+0.52): Z **positivo** = para fora. Rotacionar Z "para dentro" com o braço pendurado (rx≈0) faz o braço atravessar o tronco — só usar Z para dentro quando o braço já está estendido para frente (rx ≤ -0.8), e mesmo assim com moderação.
- **Tamanho consistente das expressões**: olhos variam no máximo 0.82–1.12 (blink vira linha 0.14); padronizar largura das bocas (smile r≈0.105, grin r≈0.122, frown r≈0.10, smirk r≈0.10, open oval ≈0.20 de largura, o r≈0.068) — evita "pular" de tamanho entre expressões. `grin` sem bloco branco (traço branco sobre a boca).
- **Screen textures legíveis**: código com linhas curtas (≤20 chars) e fonte ~25px em canvas 512×384, sem barra de progresso sobre o texto; textos grandes ("NO AR!", "VENDIDO!", "+ R$ 500,00") em 60–96px; sempre validar still com o revisor barato.

## 6. Erros conhecidos e contornos
- **GPU context morre** (fundo preto, céu piscando): renderizar em blocos de 2–4 s; checar flicker; evitar pós-processamento pesado; dpr 0.5; desligar sombras se preciso.
- **1 fps** com pós-processamento: remover EffectComposer/bloom/AO; usar CSS para vinheta; contornar com primitivas leves.
- **Whisper erra palavras inventadas**: usar transcrição só para timing; legenda final = texto do roteiro; juntar palavras de 1 letra.
- **Remotion lento no primeiro frame**: startup ~20–30 s (bundle+Chrome); medir por frames reais (`--frames=0-9`).
- **Blender**: só se precisar de 3D "de verdade" (fluidos, glass, exports para Unreal/Unity/Roblox); o estilo de referência é reproduzível em Three.js. Instalar apenas com pedido e após esgotar Three.js.

## 7. Lições do zoo v2 (60 fps, 25/12/2026)
- **Contorno (outline) inflado em peças com scale**: em Toon.tsx o grupo já aplica scale=s; o mesh de contorno dentro dele deve usar scale = 1 + outline (uniforme), NÃO s*(1+outline) (isso vira s², gerando contorno gigante em esferas/cilindros com escala como o corpo do elefante). Bug corrigido em zoo/Toon.tsx e no template; aplicar também no 3d-01/Toon.tsx antes do render 60 fps.
- **Tromba/estruturas curvas**: nunca empilhar cilindros rotacionados soltos (desconectam/“quebram”). Fazer cadeia de 20-24 esferas sobrepostas ao longo de uma curva paramétrica (ex.: x = 1.8 + 0.1 s + 0.56 s^2.3 + sway*0.34 s^2, y = 2.0 - 1.42 s, 
 = 0.23 - 0.12 s) com outline ~0.055 — lê como tromba contínua e articulada.
- **Câmera na mão (camcorder)**: modelar a lente no **+X local** (rotY=0 aponta para a direita da tela). Nunca posicionar a camcorder “no ar” com posição fixa: resolver as rotações dos braços por cinemática inversa simples (rmTo(ombro, alvoLocal) → 
z=asin(ux), 
x=atan2(-uz,-uy), mão = ombro + 0.75·u), colocar a camcorder no ponto médio das mãos (+0.1 em y) e calcular yaw = atan2(-(alvoZ-camZ), alvoX-camX) / pitch = atan2(dy, dist) para a lente mirar o alvo (rosto do elefante). Em cenas de POV, esconder personagem+camcorder e usar handheld (tremor senoidal pequeno no CameraRig).
- **Câmera de close em personagem/animal**: conferir se há obstáculo (árvore, signo, 2º animal) no segmento câmera→alvo; reposicionar a câmera de frente para o rosto (ex.: elefante lePos [1.35,0,-1.15], 
otY -1.45 → rosto em [1.37,2.0,-0.03], câmera [2.3,3.05,5.35]→[1.98,2.88,4.65], look [1.37,1.9,-0.05], fov 46→43). Em 9:16, para caber cabeça+orelhas (~2,1 m) use distância ≥ 4,5 m ou fov ≥ 43.
- **POV/narração coerente**: se o roteiro diz “dois elefantes”, colocar um 2º elefante no diorama (ex.: [-0.9,0,-2.45], scale 0.85, rotY -1.05) — no POV com câmera [0.55,2.62,8.9]→[0.75,2.48,7.7], look [1.0,1.85,-1.1], fov 52→48 os dois rostos aparecem lado a lado.
- **Comemoração com braços pra cima**: usar rotação em Z (esquerdo 
z≈-2.35, direito 
z≈+2.35, 
x≈+0.22) — 
x positivo grande leva o braço pra trás da cabeça (invisível). Sem camcorder nessa cena.
- **Texto vs rosto**: em cenas com overlay grande (cena “HOJE”, end card), colocar o texto no terço superior/inferior e mirar a câmera para o rosto ficar na metade livre (end card: rosto ~30-40% do topo, texto a partir de ~53%).
- **60 fps**: ps={60} e durationInFrames={segundos*60} no <Composition>; todo o estado já é função de 	=frame/fps (não muda timing); render em 8 chunks de 240 frames (--frames=a-b --gl=swangle --concurrency=1 --muted --codec=h264 --crf=19), ~2x o tempo do render 30 fps.

## 8. Anti-aliasing, mãos e marca (25/12/2026)
- **Serrilhado**: NUNCA usar dpr={0.5} + ntialias:false no ThreeCanvas. Padrão de qualidade: dpr={1} (canvas nativo 1440×2560) e gl={{ antialias: true, alpha: false, stencil: false }} (MSAA), --codec=h264 --crf=18. Custo: ~1.5–2.5x o tempo de render (ainda ~20 min para 8 chunks de 240–255 frames em 1440p60). Overlays DOM continuam em 1080×1920 com scale(1.3333333).
- **Mãos**: mãos em bolinha (esfera ~0.175, cor #E3BE93, outline 0.07) — SEM dedos (caixas de dedo ficam com aspecto de recorte e são difíceis de animar). Vale para segurar camcorder, dinheiro, acenar e para a cena top-down de teclado (bolinha pousa nas teclas).
- **Baixo contraste braço×tronco**: quando o braço (mesma cor da camisa) fica na frente do tronco, some. Para "segurar dinheiro/objeto", jogar o braço para o LADO de fora do tronco (ex.: no 3d-01, lArm=[-0.9,0,-0.5] → mão em x≈-1.0, fora do tronco, contra o cenário do quarto) — contraste imediato.
- **Camcorder presa ao personagem**: posição = charPos + rotYv(camLocal, charRot + bodyTwist) com y += bodyBob + idleBob; rotação Y = charRot + bodyTwist + (yawLocal para o alvo) e pitch = ângulo até o alvo. Assim ela acompanha pulo/balanço/giro do tronco/orientação, sem "flutuar".
- **2º animal x placa/cerca**: manter distância em Z (ex.: elefante 2 em z=-3.2, placa em z=-1.55, cerca em z=-5.2; corpo do elefante tem ~1.1 m de raio — precisa de folga > 1.2 m entre planos). Também garantir que cerca fique atrás do animal (z menor que z_animal - raio).
- **Marca d'água**: componente DOM BrandMark (cubo SVG amarelo + "3D ANIMATIONS" branco com stroke navy, 24px, opacity 0.86, top 52, right 44) dentro do wrapper 1080×1920, zIndex 40; não conflita com HUD (top-left) nem com o timer do POV (top 240).
- **Kit de marca**: Videos\tools\make_brand_assets.py gera avatar 1024/800/512, banner YouTube 2560×1440 (área segura 1546×423), banner 1500×500, watermark 760/300/150×150 e preview; ENTREGA-2026-12-25\_build\make_thumbs.py gera thumbnails 1440×2560 (scrim + título com stroke + pill). Entrega organizada em `WORKSPACE\ENTREGAS\<video>\` (video_vN + thumbnails) e catálogo/grafo em `WORKSPACE\CATALOGO` + `graphify-out` (ver `references/workspace-contas-graphify.md`).

## 9. Regras obrigatórias (lições dos shorts 3d-01 IA 2004 e 3d-02 Zoo) — ler antes de criar
Arquivo completo por projeto: short/3d-XX/licoes-aprendidas.md. Resumo:
- **Contorno**: em Toon.tsx, contorno com scale = 1+outline (grupo já aplica s); nunca s*(1+outline).
- **Mãos em bolinha** (sem dedos). Braço que segura objeto vai para o LADO do tronco (contraste), nunca na frente da mesma cor.
- **Expressões**: olhos 0.82–1.12 (blink 0.14), sem loop sin, larguras de boca padronizadas, grin sem dentes brancos.
- **Curvas** (tromba/cabo): cadeia de esferas sobrepostas em curva paramétrica; nunca cilindros rotacionados soltos.
- **Interseções**: folga real entre objetos (2º elefante × placa × cerca; carros em faixas z separadas 0.16/0.68). Peças atrás não podem subir acima da silhueta da frente.
- **Objetos presos a personagem**: IK simples (armTo) + parentear em charPos/charRot/bodyTwist/bodyBob; nunca flutuando nem virado ao contrário.
- **Câmera**: pares tela (sem personagem) → mãos → rosto; rosto/cabeça inteiros; overlays nunca sobre o rosto; still mental antes de renderizar.
- **Qualidade**: SEMPRE 1440×2560 60 fps; dpr={1} + ntialias:true no ThreeCanvas; CRF 18–19. Nunca dpr 0.5 sem AA.
- **Render**: chunks disjuntos (8), nunca dois processos no mesmo chunk; não editar src durante render; conferir decode; concat com lista UTF-8 sem BOM; loudness −14/TP −1.5; verify 0 FAIL; caption_qa 0 erros; blackdetect 0; ffprobe 1440×2560 60/1.
- **PT-BR**: acentos corretos (ÂNODOS, GIROSCÓPIO, SUPERFÍCIE, HÉLICE, AÇO, PAINÉIS, RETENÇÃO, BOMBEAMENTO, DESISTIR), legenda palavra a palavra com palavra-chave amarela.
- **Processo**: roteiro + plano técnico primeiro → revisão V03 (kimi-k3.1-pro) → stills de TODAS as cenas (problema+resolvido) revisados por visão antes do render → render → QA final V03 → entrega organizada. Publicar só com ordem explícita, sempre 1440p.
- **Subagentes**: V03 vercel/moonshotai/kimi-k3.1-pro (revisão/visão forte), V02 vercel/zai/glm-5.3-flash (QA barato). Nunca Go/Pro/pago.
- **Formato Explicando 3D (2026-12)**: título-pergunta com promessa contada ("Dá pra X? Dá. Mas ele vai tentar te expulsar SETE vezes."), 5–8 problemas com nome engraçado → "Então você…" → nome técnico real, twist no meio, números verificados, comment bait de 1 palavra ("Comente BARCO"), CTA Parte 2, 1m30–1m45, 2ª pessoa. Exemplos: WORKSPACE/CONTAS/3D-ANIMATIONS/SHORTS/3d-03-barco (roteiro.md, plano-tecnico.md).
