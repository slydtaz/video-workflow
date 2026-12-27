# Tipos de vídeo e regras por tipo (taxonomia obrigatória)

Antes de escrever roteiro, escolha **um** tipo (T1–T12). O tipo define duração, estrutura, ritmo, ferramenta, HUD, QA e onde publicar. Os números de mercado vêm da pesquisa de dez/2026 resumida no fim deste arquivo e detalhada em `WORKSPACE\CATALOGO\pesquisa\tendencias-videos-ia-2026-12-26.md`.

## 0. Regras transversais (valem para todos os tipos)
- **Formato**: 1440×2560 60 fps (9:16) ou 2560×1440 60 fps (16:9), H.264 CRF 18, AAC 48 kHz 192k, −14 LUFS TP ≤ −1,5, marca d'água "3D ANIMATIONS" topo-direita, legendas PT-BR palavra a palavra (`caption_qa` 0 erros), entrega versionada `video_vN.mp4` + `thumb_vN.jpg`.
- **Hook**: o primeiro segundo decide o "stayed to watch". Texto/hook na tela no frame 0–1; 1ª palavra da VO ≤ 0,3–0,5 s; movimento visível no primeiro frame (câmera/objeto/personagem). Em 2026 o Short médio trending tem 45 s (Veedio, dez/2026) e títulos de 72 caracteres em média, 60% com emoji, 84% com hashtag.
- **Dois KPIs separados**: (a) *stayed to watch* (primeiros segundos → depende do hook/thumbnail/frame 0) e (b) *% assistido* (miolo → depende de ritmo, payoffs e payoff final). Um formato pode ganhar em um e perder no outro (ContentRoof, dez/2026: 3D levou 62% das views mas só 41% de stay; picture story 57% stay / 66% assistido).
- **Segundo fato, 1 ideia por cena**; toda afirmação numérica/científica com fonte em `sources.md` (regra 5 do SKILL.md). Simulação = rótulo "cenário hipotético".
- **Cut cadence**: mudança visual (corte de câmera, objeto novo, HUD, expressão) a cada 1,5–2,5 s; nunca > 3 s sem mudança. Corte de câmera puro ≤ 1×/s (não fatiar em ritmo de clipe musical).
- **Expressões faciais**: personagem com ≥ 4 expressões distintas por vídeo e troca ao menos 1× por frase da VO (3d-viral-pipeline).
- **Persistência de estado**: tudo que foi instalado/pintado/resolvido continua na cena até o fim (regra de ouro do "Explicando 3D"). Nada "pisca e some".
- **Transições**: flash curto (≤ 0,14 s) ou corte seco sincronizado com a virada de cena; sem wipe/zoom decorativo sem causa.
- **Áudio**: VO ElevenLabs + música/SFX com causa na tela; SFX distintos ≥ 5 (quanto mais longo o vídeo, mais); mix nunca clipa.
- **AI disclosure**: conteúdo gerado por IA realista leva o selo de conteúdo sintético da plataforma; na descrição, hashtags `#shorts #ai #animation #3danimation` (Veedio 2026: `#shorts` em 70,6% dos títulos trending; `#ai` em 59/170).
- **Título**: ≤ 60 caracteres no desktop, curiosidade/benefício, número quando existir; não repetir a thumbnail; 1 emoji no máximo.
- **Thumbnail**: 3–5 palavras grandes (peso 120–230 px em 1440×2560), rosto/objeto dominante, contraste alto, safe zone (não cortar em 4:5 nem em 1:1).
- **Publicação**: só com ordem explícita; YouTube (youtube-studio MCP), TikTok/Instagram (SocialAPI/Postiz) — check OAuth. Registrar em `CATALOGO\videos\<video>.md`.

---

## T1 — "Explicando 3D" / engenharia com máquinas (flagship do canal)
**Exemplos**: 3d-03-barco ("Dá pra morar num barco? … 7 vezes").
**Base 2026-12**: 3D simulations = 62% das views e 10 de 13 Shorts >1.000 views no estudo ContentRoof (107 Shorts, 16/12/2026); nichos faceless "Engineering" (314k views/dia) e "What if" (390k v/d) entre os mais fortes (Veedio, 26/12/2026). Ponto fraco: stay 41% → hook precisa ser mais visual e imediato.
**Duração**: 45–110 s (ideal 60–90 s com 5–7 problemas; nunca > 3 min). Se precisar de mais de 110 s, virar T11 longo.
**Estrutura**: pergunta gancho → N problemas (3–7), cada um: problema (cena + card "PROBLEMA k/N") → máquina/solução instalada (chip "SOLUÇÃO: …") → estado persiste → próxima. Final: apoteose "resolvido" + pergunta + CTA de comentário única (ex.: "Comenta BARCO"). A VO+eixo de 7 problemas pede 90–110 s; para 45–60 s use 3–4 problemas.
**Ritmo**: 1 problema a cada 6–10 s (versão longa) ou 1 a cada 5–7 s (45–60 s). Dentro do problema: 1 plano de problema (2,5–4 s) + 1 plano de solução (3–5 s) + fechamento (2–3 s).
**Visual**: Blender 5.3 headless (`blender-3d-pipeline.md`) OU Three.js/Remotion (template). Personagem chibi presente pelo menos no início/fim; corte transversal quando explicar "por dentro"; upgrade físico visível (tinta cobrindo o casco, zinco como camada, buracos comendo o aço); máquinas nunca desaparecem.
**HUD**: contador k/N + barra de progresso no topo; card do problema; chip da solução; termômetro/medidor quando houver número; uma CTA final. HUD não sobrepõe o rosto.
**Créditos/honestidade**: se citar medição ("70 → 43 °C"), mostrar a fonte ou trocar por afirmação qualitativa.
**Ferramenta**: Blender (preferido para máquinas/corte/onda/5+ cenas) ou Remotion+Three (cenas curtas). Overlay Remotion com HUD/captions.
**QA extra**: persistência entre cenas (capítulo "transições": o que foi instalado continua?), previews 2–3 rodadas antes do render completo, `video_qa_frames` 16–24 frames e leitura V02/V03.
**Thumb/Ficha**: frame hero (C0 ou C8) sem HUD + título 3 linhas "ELE VAI TENTAR TE EXPULSAR 7 VEZES".

## T2 — Short 3D narrativo / esquete com personagem
**Exemplos**: 3d-01-ia-2004, 3d-02-zoo.
**Base 2026-12**: AI animation 13,4k views/h; AI comedy 474k views/dia (Veedio). Short animation memes ficaram 13 dias na lista diária dos EUA em dez/2026 (cutmarketing).
**Duração**: 22–40 s (mín. 18 s, máx. 45 s).
**Estrutura**: situação (0–3 s) → complicação (3–12 s) → virada (12–24 s) → pay-off visual + frase (24–34 s) → loop/CTA (2–4 s).
**Ritmo**: corte a cada 1,6–2,5 s; 10–16 planos; câmera com push-in/parallax; expressão troca a cada fala.
**Visual**: chibi toon, 3–5 cores, 1 foco por cena; 3D Three.js/Remotion ou Blender para um único cenário hero.
**Áudio**: VO + música + 8–12 SFX com causa. Sem narração explicativa densa.
**QA**: rosto/mãos sem clipping, boca/olhos coerentes, HUD de 7-seg estilizado opcional.
**Publicação**: YouTube + Reels + TikTok (o mais "trend-friendly").

## T3 — What-If / simulação física
**Base 2026-12**: nicho "What if" 390k v/dia, "Physics" 401k v/dia, "Science facts" 542k v/dia; o Shorts de IA mais visto da amostra Vuela (dez/2026) foi um explicador de saúde animado ("5 Foods for Your Arteries — Meet the Tiny Cleanup Crew", 120,8 M views) — ou seja, "o que acontece dentro de você" com equipe animada.
**Duração**: 30–45 s (máx. 60 s).
**Estrutura**: pergunta "E se…?" + regra do cenário → 3 batidas de escala (1×, 10×, 100×) com números crescendo → consequência final → conclusão em 1 frase + pergunta.
**Visual**: partículas/massas/fluxos em Canvas/SVG/GSAP no HyperFrames, ou Blender para ocean/impacto; escala sempre rotulada; barra/contador de grandeza na tela.
**Áudio**: VO + riser + boom em cada batida + drone de fundo.
**Regras**: números com fonte; rotular "cenário hipotético"; sem gore/clickbait falso; 1 conceito por vídeo.

## T4 — Explainer 2D / kinetic typography / Vox-style
**Duração**: 35–75 s.
**Estrutura**: pergunta → 3–4 evidências visuais (mapa/gráfico/foto recortada) → síntese → CTA.
**Visual**: HyperFrames (HTML/CSS/GSAP): papel rasgado, halftone, tipo condensado, cortes em "twos"; gráficos animados com dados reais.
**Regras**: fonte de cada dado visível no canto ("Fonte: …"), animar números subindo, safe zone, contraste ≥ 4.5:1 para texto.
**QA**: sweep_static, `caption_qa`, legibilidade em 360p.

## T5 — Blueprint / diagrama técnico
**Base 2026-12**: melhor "stayed to watch" (60%) no estudo ContentRoof, mas % assistido baixo (43%) e mais longos (mediana 60 s) → ótimos para hook, fracos no miolo se não houver narrativa.
**Duração**: 40–60 s.
**Estrutura**: planta com peças surgindo na ordem em que a VO fala; cada peça ganha rótulo; no fim a planta completa "funciona" (um fluxo animado percorre o diagrama).
**Visual**: fundo azul-marinho, linhas creme/brancas, acentos vermelho/amarelo; rótulos no overlay (nunca só no 3D).
**Regras**: máx. 5–7 rótulos simultâneos; tamanho mínimo 28 px em 1080×1920; combine com T1 (blueprint no problema, 3D na solução).

## T6 — Picture story / narrativa ilustrada
**Base 2026-12**: melhor % assistido (66%) e tempo médio assistido (43 s) no ContentRoof; views medianos baixos na amostra (43) → serve para retenção, não para alcance.
**Duração**: 50–75 s.
**Estrutura**: 6–10 imagens com câmera se movendo (Ken Burns/parallax) + narração em 1ª pessoa + twist final.
**Visual**: imagens IA consistentes (character sheet!), corte por movimento de câmera + SFX de transição; legendas palavra a palavra.
**Regras**: consistência de personagem obrigatória; conteúdo IA realista → disclosure; sem imagens de pessoas reais sem consentimento.

## T7 — Microdrama / filme curto com clipes IA
**Base 2026-12**: AI short films (breakoutlens): 1–2 min com 1–7 M views; AI stories 10,3k views/h; mas exige cenas geradas (custo/plano).
**Duração**: 60–110 s por episódio (10–14 falas de ~8 s).
**Estrutura**: gancho de conflito em 3 s → escalada → cliffhanger → próximo episódio.
**Ferramenta**: vídeo IA generativo (ElevenLabs/pago) com gate de custo `estimate_only` + aprovação; ou 3D/Remotion se o usuário não aprovar custo.
**Regras**: personagem consistente (character sheet), dialogo atuado, disclosure de IA, sem celebridades reais/rostos de terceiros.

## T8 — Trend template (dança/foto) TikTok/Reels
**Base 2026-12**: maioria dos trends semanais (FavsLab, videosi, remakethetrend): danças com 1–3 fotos, "Goodbye 2026 / Step Into 2027", "Fashion Show Front Row", pets dançando etc. — 7–30 s, formato "use seu modelo/foto".
**Quando usar**: só se for para surfar trend com o mascote/personagem do canal (ex.: chibi do barco dançando), com foto/asset próprio; nunca com rosto de terceiros.
**Regras**: duração = a do áudio original (≤ 15 s em geral); 1 asset; música trending; publicação rápida (janela de 3–7 dias); não é o pilar do canal (alcance, não autoridade).

## T9 — ASMR / loop satisfatório
**Base 2026-12**: AI ASMR 1,27k views/h (Veedio); nicho de volume médio. Combinar com o tema do canal (ex.: "corte transversal de máquina trabalhando em loop").
**Duração**: 20–45 s em loop perfeito.
**Regras**: loop sem corte visível; áudio ASMR (SFX sem música), 1 objeto central; sem VO ou VO sussurrada; bom para Reels/TikTok.

## T10 — Paródia / meme de comédia IA (spin-off)
**Base 2026-12**: no top 10 de Shorts de IA mais vistos (Vuela, dez/2026) dominam comédia/ads de IA (92M, 34M, 18M), pets (43M, 38M), celebridades esportivas (93M), "bebês" (38M, 34M). AI comedy = 474k v/dia nos nichos faceless.
**Duração**: 15–35 s.
**Estrutura**: setup em 1 frase → repetição com escalada (regra de 3) → punchline visual + texto na tela.
**Visual**: personagem chibi / cena 3D simples; exagero facial; zoom snap.
**Regras**: não usar rosto/celebridade real sem direito; 1 piada só; legenda sempre; é o formato mais "trendável" do canal para TikTok/Reels.

## T11 — Longo 5–20 min (documentário explicativo 3D)
**Duração**: 5–20 min.
**Estrutura**: capítulos de 45–90 s, cada um equivale a um T1/T3; mapa de capítulos na descrição; retenção por mini-ganchos a cada capítulo; recap final.
**Ferramenta**: Blender (cenas) + Remotion (overlay) + HyperFrames (tipografia/gráficos); VO longa por cenas.
**Reaproveitamento**: compilar Shorts já publicados (T1/T3) em longos com narração de ponte; nunca só concatenar sem transição nova.
**Regras**: thumbnail/banner próprios; chapters no YouTube; descrição com fontes.

## T12 — Size comparison / ranking / quiz
**Base 2026-12**: size comparison 103k v/dia, quiz 186k v/dia, "ranking the best/funniest" ficou 13 dias na lista de tendências dos EUA (cutmarketing). Títulos com número: 5.002 views/h vs 2.959 sem número (Veedio, correlacional).
**Duração**: 30–55 s.
**Estrutura**: contagem regressiva ou lista com número grande no topo ("5 → 1"); cada item 3–5 s com fato surpreendente + barra de escala; revelação no #1.
**Visual**: hyperframes/Remotion 2D com cortes de 3D; escala visual real em log se necessário (rotulada).
**Regras**: nunca inventar medidas/estatísticas; mostrar unidade; áudio com ticks e destaques.

---

## Como escolher o tipo (ranking de decisão)
1. **Tema tem máquina/engenharia/casa/veículo com 3–7 problemas e soluções físicas?** → T1 (Blender). Carro-chefe do canal, o que mais gerou views no estudo de 3D e o que o público do canal já conhece.
2. **Tema é "o que acontece dentro de você/num extremo?"** → T3/T1 híbrido (equipe animada / corte transversal) — o formato do Short de 120,8 M views.
3. **Personagem/tema leve para tendência ou paródia?** → T2/T10 (curto, 15–35 s, Reels/TikTok).
4. **Só matemática/geometria?** → Manim (T4/T12).
5. **Recorte de algo já publicado?** → T11 longo ou T12 ranking.

## Base de evidências (dez/2026, olhar crítico)
- **ContentRoof (16/12/2026)** — 107 Shorts de IA no canal Atoms and Galaxies (537 subs), 29/10–15/12/2026, dados do YouTube Studio: mediana 52% assistido, 46% stayed; 3D simulation = 41 Shorts, 62% das views, 10/13 Shorts acima de 1.000 views, stayed 41%, assistido 55%; picture story stayed 57%, assistido 66%; blueprint stayed 60%, assistido 43%; 40–59 s melhor mistura; mesma fórmula oscilou 640 → 55 views em 1 semana (não julgar formato por 1 semana). Canal pequeno, nicho ciência EN — direcional.
- **Veedio (dados 24–26/12/2026)** — 170 Shorts de IA trending: mediana 1,71 M views, 3.178 views/h, 45 s, título 72 chars, 60% emoji, 84% hashtag; views/h por nicho: AI shorts 21k, AI animation 13,4k, AI stories 10,3k, AI-generated 9,4k, AI cartoon 5,9k, AI anime 5,5k, AI animal 2,5k, AI ASMR 1,3k, AI brainrot 41, AI fruit drama 23. 2.874 Shorts faceless (160 nichos): mediana 36,9k views/dia, 40 s; por formato: Animated/kids 185,8k v/d, Quizzes 103,2k, Motivation 88,1k, Facts/explainers 71,5k, History 27,5k, Stories 26,6k, AI-made 12,2k.
- **Vuela (semana 21/12/2026)** — top Shorts de IA por views (últimos 90 dias): explicador de saúde animado 120,8 M; comédia/celebridade 93 M; ads de comédia IA 92 M; pets 43 M e 38 M; "bebê/puppy" 38 M; comédia 34 M. Breakouts: 6 Shorts acima de 200k views de canais <30k subs.
- **Trends TikTok/Reels (FavsLab 23/12, videosi 26/12, TrendRundown 22–26/12/2026)**: tendências são majoritariamente templates de foto/dança (Aini dan Dimas, Soba Que Soba, Jingle Bells Singing Cat, Goodbye 2026/Step Into 2027, Fashion Show Front Row, Kangaroo Pouch) — 7–30 s, som trending. Não é o lane do canal; usar só como T8 pontual.
- **YouTube Shorts trends (ShortsDNA 15/12/2026; cutmarketing 26/12/2026)**: formatos em alta: "ranking the best/funniest" (13 dias), short animation memes (13 dias), couple comedy/bloopers, animal stories, crafts, food; 6–25 s.
- **Limites**: Veedio/Vuela/ContentRoof são blogs de ferramentas (interesse comercial); números são amostras pequenas, EN/EUA, e "views" de Shorts incluem replays. Tratar como direção, validar no próprio canal com `yt-audit`/`yt-viral` após 5–10 publicações.

## Recomendação para o próximo short (base acima)
1. **T1 "Dá pra morar num submarino?"** (série "Dá pra morar em…?" — mesma marca do barco: 6 problemas: pressão, oxigênio/CO₂, água doce, comida, energia, esgoto; reaproveita 70% das máquinas/lições do barco; nicho Engineering/What-if 300–400k v/dia; alvo 70–90 s ou 50–60 s com 4 problemas).
2. **T3 "O que acontece dentro do seu corpo quando…"** (equipe animada/corte transversal; o topo absoluto de views de IA de dez/2026 foi desse gênero; limite: exige fonte científica sólida e mais pesquisa).
3. **T10/T2 spin-off curto "POV: você mora num barco"** (24–30 s, Reels/TikTok, humor com o chibi do barco; aproveita o cenário Blender já pronto e o "AI comedy" 474k v/dia).
Evitar agora: T7 microdrama (custo/plano) e T8 trend de dança (fora da marca).
