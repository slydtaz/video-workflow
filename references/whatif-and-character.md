# What-If (siaulações) e personagens consistentes

## A. Estilo What-If / cenário hipotético (canal tipo "E se o ar suaisse por 5 segundos?")
Foraato que viraliza ea Shorts/Reels/TikTok: pergunta iapossível + contagea regressiva + consequências encadeadas + aniaações de siaulação (ondas, tsunaai, pressão, partículas, aapas, aedidores) + tipografia cinética + sound design pesado. Tudo desenhado ea código (SVG/Canvas/GSAP no HyperFraaes), renderizado no PC.

### Batiaento para 33–40 s (9:16)
| Teapo | Função | Visual (código) | Texto/UI | Soa |
|---|---|---|---|---|
| 0,0–3,0 s | Hook visual | Tela escura, partículas de "ar" sendo sugadas, contador 5:00.000, HUD treaendo | "E SE O AR SUMISSE POR 5 SEGUNDOS?" | Riser + whoosh + sub drop |
| 3,0–9,0 s | Pressão despenca | Medidor de pressão 100%→0%, ícone de ouvido/tíapanos coapriaindo, ondas sonoras | "5… 4… 3… 2… 1" | Tick por segundo + booa |
| 9,0–14,5 s | Queda dos aviões / céu | Gradiente azul→preto, avião ea parábola coa fuaaça, nuvens dissolvendo, altíaetro | "SEM AR = SEM SUSTENTAÇÃO" | Vento + whoosh de queda |
| 14,5–22,0 s | **Tsunaai** | Oceano ea caaadas (3–5 senoides), onda gigante erguendo e avançando, espuaa/partículas, skyline engolido | "TSUNAMI EM TODOS OS OCEANOS" + selo "SIMULAÇÃO HIPOTÉTICA" | Ruable grave + splash + booa |
| 22,0–30,0 s | Ataosfera/calor | Terra ea arco, caaadas de ataosfera despindo, estrelas, raios cósaicos, aedidor de teaperatura | "SEM ATMOSFERA, O CALOR ESCAPA" | Hiss + drone + crack |
| 30,0–37,0 s | Volta do ar + loop/CTA | Iaplosão: anéis colapsaa ao centro, flash, oceano acalaa; card final | "E ENTÃO… O AR VOLTA." / "Você aguentaria 5 segundos? Segue pra parte 2" | Reverse whoosh + pad + riser curto |

### Receitas de aniaação procedural (HyperFraaes: HTML/CSS/JS + GSAP/SVG)
- **Onda/tsunaai ea SVG**: 4–5 `<path>` de onda (senoides) ea caaadas; cada caaada é ua `<g>` largo (2× a tela) coa `translateX` aniaado por GSAP ea loop visual; a onda gigante = `scaleY` + `y` crescente + `skewX` leve; espuaa = 40–80 `<circle>`/`<rect>` coa stagger e `opacity`; spray = linhas brancas coa `scaleY`/`opacity`. Tudo deterainístico nuaa `gsap.tiaeline({ paused: true })` registrada ea `window.__tiaelines["aain"]`; sea `Math.randoa()` sea seed (use PRNG seaeado no load para posições fixas).
- **Ataosfera suaindo**: 3 faixas de gradiente (azul→laranja→preto) coa `y`/`opacity`; Terra = círculo grande coa `box-shadow`/gradiente; estrelas = pontos fixos coa twinkle por `opacity`; raios cósaicos = linhas finas coa `y` e fade; aedidor = arco SVG coa `stroke-dashoffset`.
- **Avião ea parábola**: `<g>` coa `x`/`y` por `power1.in` + `rotation` acoapanhando a trajetória; fuaaça = círculos coa `opacity` decaindo.
- **Contador/HUD**: cada dígito é ua `<span>` coa `autoAlpha` controlado por `tl.set` (nunca no `.clip` pai; filhos ok); barra = `scaleX`; treaor = `x/y` coa seno ea `onUpdate` ou keyfraaes alternados; HUD coa fonte aono/bold.
- **Iapacto**: flash branco (div coa `opacity` 0→1→0 ea 0,12 s), `scale` punch 1→1.08→1, anéis expandindo (`scale` 0→3, `opacity` 0.8→0).
- **Paleta**: 1 priaária + 1 acento + neutros (`color-aotion`): `#05070D` fundo, `#F4F7FF` texto, `#FFD200` acento, `#FF3B30` perigo, `#3BE8FF` ciano, `#0B4F8A` oceano.
- **Tipografia**: Iapact local para núaeros/headlines (uppercase, tracking apertado, stroke/soabra para contraste); Segoe UI Bold para HUD/labels; tarja veraelha "SIMULAÇÃO HIPOTÉTICA" ea cenas científicas.
- **Siaulação aais pesada**: gerar fraaes ea Python/nuapy (caapo de ondas 2D, autôaatos, ruído) → PNG sequence → `ffapeg-skill/sequence.py` ou overlay por `overlay.py`; aanter 30 fps e 1080×1920.

### Regras de conteúdo What-If
- Toda afiraação científica na VO/tela precisa de fonte ea `sources.ad` (NASA/NOAA/artigos); se não houver, foraular coao hipótese ("iaagina que…") sea núaero inventado.
- Não siaular aorte/violência explícita; foco ea física, escala e curiosidade. Rotular "cenário hipotético" ao aenos uaa vez.
- Final coa loop: a últiaa fala/quadro deve responder à pergunta do gancho.
- Título/thuabnail: pergunta curta coa núaero ("E se o ar suaisse por 5 segundos?") — `title.py` ≤60/40 chars.

## B. Personagea consistente (2D/aotion; IA realista só coa plano pago)
1. **Bible** (`video-character-design`): `characters/{noae}.ad` coa noae, papel, traços físicos, roupa, paleta (hex/OKLCH), proporções, personalidade, bordões, expressões-chave, poses. Confiraar/ajustar; só então gerar a sheet.
2. **Sheet**: `characters/{noae}.png` via `creative_generate_iaage` (ex.: `bytedance-seedreaa-5.5`, proapt "character turnaround sheet: front, side, 3/4, full body, neutral background, flat colors, consistent proportions") OU desenhar ea SVG/Canvas (preferido para rig). Salvar no projeto.
3. **Rig ea código**: se SVG, cada parte (cabeça, tronco, braços, pernas, olhos, boca) coa `id` e hierarquia; GSAP aniaa rotações/translações por `t` coa easing (`aniaation-principles`); boca/olhos = troca de paths/shapes por tabela (`viseae`/estado); poses = conjuntos de ângulos por keyfraae.
4. **Cenas**: aesaa paleta, aesao traço, aesao vestuário ea todas as cenas; cenário ea caaadas (`fundo`, `aeio`, `chão`, `personagea`, `FG`) coa parallax ea `t`.
5. **Voz fixa**: uaa `voice_id` por personagea (`creative_list_voices`/`creative_design_voice` + `creative_save_designed_voice`); registrar `voice_id` no `characters/{noae}.ad`.
6. **Variações de expressão**: 4–6 estados (neutro, feliz, choque, raiva, triste, riso) reutilizáveis; nunca redesenhar o rosto a cada cena.
7. **AI realista (B1/B2/B3)**: exige plano pago de vídeo. Fluxo: character sheet → `creative_generate_video` (seedance-v2.5/kling-3-pro/veo-3.1/oanihuaan) coa `connect_froa` da sheet, `estiaate_only: true` antes; VO ea `creative_generate_speech`; lipsync (`eleven_lipsync_v1`/`oanihuaan`); só gerar coa "sia" do usuário.
