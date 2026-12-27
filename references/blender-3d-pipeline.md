# Pipeline 3D em Blender 5.3 (headless bpy → Remotion overlay)

Primeiro usado em `3d-03-barco` v2 (2026-12-26). É o caminho quando o Three.js/Remotion fica curto em geometria, corte transversal, oceano, ondas, máquinas persistentes e animação quadro a quadro com física simples: **a cena 3D inteira nasce em Python (`bpy`), o render é EEVEE headless (ffmpeg → MP4) e o overlay (HUD, cards, legendas, marca d'água, CTA) continua em Remotion com `<OffthreadVideo>`**. O áudio não muda (mix.wav continua sendo muxado no fim).

Regra 0: **nunca** perturbar o Blender GUI do usuário (porta MCP 9876). Todo build/render roda em `blender -b` (headless). O MCP `blender` (`mcp-for-blender`, ver `ferramentas-e-skills-3d.md`) serve para inspecionar a cena viva do usuário quando ele pedir.

## 1. Quando usar Blender em vez do Three.js em código
- Vários objetos/máquinas que precisam **persistir** e se acumular cena após cena (tinta, zinco, painéis, baterias, dessalinizador).
- **Corte transversal** (cabin/porão visível, casco aberto), água/nível d'água, ondas, hélice, prop, mar com Ocean modifier, céu em gradiente.
- Estilo toon com **outline de verdade** (Solidify invertido) e centenas de peças — em Three.js tudo isso vira milhares de linhas de JSX.
- Cenas de engenharia/"Explicando 3D" com 60–110 s e dezenas de máquinas.
- Quando o usuário pedir explicitamente "no Blender".
- Casos curtos (25–40 s) com pouca geometria continuam mais rápidos em Three.js direto no Remotion (template `TEMPLATE-REMOTION`).

## 2. Arquitetura de arquivos (pasta `blender/` no projeto)
```
blender/
  bl_lib.py        helpers: materiais, primitivas com outline, place(), s2l()
  boat_build.py    monta a cena inteira (objetos, materiais, mundo, luzes, câmera) e salva boat.blend + registry.json
  boat_anim.py     update(t): posiciona/escala/esconde/recolore TUDO (sem keyframes, sem frame handlers)
  preview_boat.py  blender -b boat.blend -P preview_boat.py -- 170,948 [scale%]  → out/preview_v2/f####.jpg
  render_boat.py   blender -b boat.blend -P render_boat.py -- START END [STEP]  → frames/f_####.jpg (pula existentes >15 KB)
  encode_boat.ps1  frames → out/boat_3d.mp4 (1440×2560, 60 fps, CRF 18, yuv420p) → copia p/ public/blender/
```
Remotion: `src/BarcoBlender.tsx` = cópia do `Barco.tsx` trocando `<ThreeCanvas>…</ThreeCanvas>` por
`<OffthreadVideo src={staticFile("blender/boat_3d.mp4")} muted style={{position:"absolute",left:0,top:0,width:1440,height:2560}} />`; registrar `<Composition id="BarcoBlender" …>` no `Root.tsx`; `render_v2.ps1` (chunks em `out/chunks_v2/`) e `finish_v2.ps1` (concat + mux mix.wav + loudnorm → `out/final_v2.mp4`).
O código Three antigo pode permanecer no arquivo (tsc reclama de unused, o bundler do Remotion ignora).

## 3. Convenções que evitaram retrabalho
- **Unidades**: `WATER = 1.0`, `DECK = 1.42` (barco). Eixo X = comprimento (proa −X, popa +X), Y = profundidade (estibordo/frente +Y), Z = cima.
- **Hierarquia**: empty `boat` em `(0,0,WATER)`; tudo que é do barco usa `parent=BOAT` e os helpers já subtraem `WATER` do Z (`place()`). Âncora de animação (`pot_root`, `gyro_root`, `desal_root`, `tank_root`, `ret_root`, `dock_root`, `panel_root_i`, `char`) é um empty; filhos são reparentados preservando `matrix_world` (helper `reparent_names` com `bpy.context.view_layer.update()` antes).
- **Registro**: `boat_build.py` salva `registry.json` (listas: `x_objs` = exterior, `c_objs` = corte/porão, `keep_c3`, `holes`, `anodes_side/always`, `barnacles`, `algae`, `brine`, `fresh`, `junk`, `flow`, `pipes`, `bat_bars`, `foam`, `gulls`). `boat_anim.py` lê o registry — nunca hardcode listas de nomes nos dois lados.
- **Famílias de visibilidade**: prefixo `X_` = peça externa (só em cenas externas); prefixo `C_` = peça de corte/porão (só em cenas de corte). Em cenas de corte da cabine (C3) use um conjunto `keep_c3` (casco submerso + faixa navy/bot + trim) para não "inundar" o porão.
- **Coordenadas Three → Blender**: `mk()` em `boat_anim.py` converte poses de câmera do estilo Three `[x, y_cima, z_frente]` para Blender `(x, z, y)`. **Atenção**: esse swap de 2 eixos espelha a imagem na horizontal (o que era direita vira esquerda). Sempre valide enquadramento com previews; não confie em cálculo mental.
- **Câmera**: `sensor_fit='VERTICAL'`, `lens_unit='FOV'`, `angle=radians(fov_vertical)` (mesmo FOV vertical do Three). Shots em lista `(t0, t1, from, to, look_from, look_to, fov0, fov1)` com easing `smoothstep`; `to_track_quat('-Z','Y')`.

## 4. `bl_lib.py` (helpers essenciais)
- `s2l(c)` / `hex2lin(h)` / `s2l_col(h)`: sRGB → linear (Principled espera linear).
- `mat(name, color, rough, metallic, emis, emis_strength, alpha, blended)`: cria material com nós limpos (`nt.nodes.clear()`), `ShaderNodeOutputMaterial` + `ShaderNodeBsdfPrincipled` linkados; se `alpha<1` ou `blended`, `surface_render_method='BLENDED'`. **No 5.3 o factory default pode não ter nó "Principled BSDF" com esse nome — busque por `n.type == 'BSDF_PRINCIPLED'` ou crie o nó.**
- `set_color(name, hex)`, `set_emission(name, hex, strength)`, `set_alpha(name, a)`: alteram `default_value` direto (funcionam por frame, sem recompilar shader).
- Primitivas: `box(name, material, center, size, bevel, outline, parent, rot)`, `cyl(..., radius, depth, axis, verts, radius2, bevel, outline)`, `sphere(..., radius, scale, segs, rings, outline, hemi)`, `torus(..., major, minor)`, `mesh_obj(name, material, verts, faces, outline, smooth)`, `curve_tube(...)`, `empty(...)`.
- **Outline toon**: material `OUTLINE` (#10131A, `use_backface_culling=True`) + Solidify `thickness=outline, offset=1.0, use_flip_normals=True, use_rim=False, material_offset=1`. O objeto recebe `[material, OUTLINE]`; o Solidify desenha a casca invertida só no verso. **`outline=0` = sem contorno.**
- **Bevel**: modifier `BEVEL` (width, segments=2, limit_method='ANGLE', angle_limit=40°) antes do Solidify.
- **Escala**: `sphere(..., scale=)` e `box(size=)` **assam** a escala no mesh (object.scale fica 1). Ver §7.

## 5. Animação procedural: `update(t)` (modelo do 3d-03-barco)
- `t` em segundos; frame `f = round(t*60) + 1` (`render_boat.py` faz `sc.frame_set(f); A.update((f-1)/60)`). Sem keyframes, sem `frame_change_post` (mais robusto e depurável).
- **Timeline**: `src/timings.json` (janelas de cena `SC[i].start`, `voStart`, `voEnd`) + lista `TEXT` (frases da VO). `cue(i, frase)` = `voStart + (pos/len)*(voEnd-voStart)` — a mesma fórmula dos overlays garante HUD/legenda/3D sincronizados.
- **Estado por frame** (idempotente): `update(t)` recalcula tudo do zero a partir de `t` — nunca acumula deltas.
- **Visibilidade**: `set_hide(name, bool)` e `set_hide_tree(name, bool)` (**empty não esconde filhos: sempre use `set_hide_tree` para roots com filhos** — brush, roller, sun, clouds, gulls, dock, wave, char, tank, giro, desal, bateria, retenção, painéis).
- **Escala relativa**: `obj.scale = (k,k,k)` multiplica o mesh já assado. Se precisar animar uma peça que nasceu com `scale=` (mold, holes, algae), o scale animado é **relativo** (ex.: `(rustK, 1, rustK)`), nunca `base*rustK`.
- **Materiais vivos**: `L.set_color("m_sea", hex)`, `L.set_alpha("m_vapor_i", a)`, `L.set_emission("m_sun", hex, 3.4)` por frame. Para transparência animada, crie um material por partícula (`m_vapor_0..7`).
- **Modificadores animados**: Build modifier (wipe de tinta): setar `md.frame_start`/`frame_duration` em frames absolutos a partir de `t`; o objeto precisa estar visível e o frame da cena = frame correspondente.
- **Rotação de filhos reparentados**: gire o empty (`pot_root.rotation_euler=(roll,0,0)` cancela o roll do barco; `gyro_rotor.rotation_euler=(0,t*16,0)` gira o rotor).
- **Balanço do barco**: `boat.rotation_euler=(roll,0,0)` + `boat.location.z = WATER + bob`.
- **Céu/mundo**: world nodes `TexCoord.Generated → SeparateXYZ.Z → ColorRamp → Background.Color`. **A saída Z do mundo é direcional em [-1, 1]**, não 0..1: horizonte = 0. Use 4 paradas: `0.00` fundo/ haze (cor do mar profundo em cena subaquática, "haze" claro no dia/pôr do sol), `0.035` cor do horizonte, `0.13` meio, `0.42` topo. Posições erradas (ex.: 0.49) deixam o céu inteiro chapado ou criam faixa escura no horizonte.
- **Sol visual**: 4 discos (halo3 5.4 alpha .06, halo2 4.2 alpha .11, halo1 2.75 alpha .20, núcleo 1.2 emissive 3.4) + material BLENDED; posicionados em coordenadas de câmera (`cp + cright*ox + cup*oy + cfwd*dist`) e rotacionados com a câmera; esconder em cenas subaquáticas (via `set_hide_tree("sun_grp")`).
- **Nuvens**: empties `cloud_i` com 7 esferas; `x0`, `speed` em custom props; wrap `((x0 + t*spd + 70) % 90) - 70` (mundo: X negativo = atrás do barco nas câmeras externas; X positivo = lado esquerdo da tela junto ao sol). Não deixe a faixa de wrap atravessar a posição do sol.
- **Ondas (C2)**: prisma vertical (`prism(name, profile, half_w, mat, outline)`) com perfil côncavo + faixa de espuma ("foam cap") como segundo prisma + 6 gotas pequenas. Nada de pilhas de esferas na crista. Rotacionar o root 90° em Z para a face curl olhar para a câmera; viajar ao longo de Y na proa, escala ~0.8.
- **Vapor**: N puffs pequenos (8) em 2 colunas (panela + caneca), alpha ~0.4-0.55, escala 1→2.9, rise ~1 m, material por puff.
- **Mofo**: blobs achatados (scale assada) com escala relativa `(sk, 1.0, sk)`; alpha do material via `set_alpha`; ficam à frente do vidro (`y=-0.69`) para cobrir parede+janela.
- **Corrosão**: halos `rust` + pits `pit` (esferas achatadas rotacionadas para a face do casco, `rot≈(-2.11,0,0)` no costado) e escala relativa `(rustK, 1, rustK)`; NUNCA bolhas.

## 6. Iluminação e "modos de luz" (o que funciona no EEVEE)
`Standard` view transform + `look='None'`. Duas SUN lamps: `SunLamp` (key, sombra) e `FillLamp` (`use_shadow=False`, preenche sombras). 4 modos no `update(t)`:
- **dia**: key vindo da frente-esquerda da câmera (ray_dir ≈ `(+0.42,-0.50,-0.76)`), energy 2.9, cor (1.0,0.96,0.88); fill 0.45 azulada; world strength 0.62.
- **pôr do sol** (C8): key mais baixa e laranja (cor (1.0,0.72,0.5)), ray_dir `(+0.42,-0.66,-0.62)`, energy 2.4; paleta do céu quente (topo #5A4A9C, meio #E9846E, horizonte #FFC97A, haze #E8A56E); mar #2A4C86.
- **subaquático / corte** (C2 porão, C4, C5): key azulada de cima-frente, energy 2.9, world strength 0.95, paleta azul (deep #0D3F6B, hor #3A97C7, mid #58AAD2, top #2A7FAD). **Esconder o mar (`sea.hide_render=True`) e as espumas** para renders limpos (fundo azul profundo), em vez de mar translúcido (que embaça e lava as cores). Em cenas de porão (câmera dentro/abaixo do casco) o mar também some.
- **interior** (cabine C2/cardã, C3): o bege da parede fica cinza sob a sombra do beiral do teto. Sol **rasante pela frente** (`ray_dir=(-0.10,-0.985,-0.14)`, energy 1.9, cor quente (1.0,0.92,0.80)) atravessa a abertura da cabine e ilumina a parede de fundo abaixo da viga; `FillLamp` **sem sombra** com energy 1.05 de cima para preencher teto/piso. (Sol íngreme é bloqueado pelo teto; sol muito baixo alonga a sombra do beiral.)
- Regra geral: **sol visual (discos) e luz key devem contar a mesma história** (sol à esquerda da tela → key vem da esquerda).

## 7. Armadilhas conhecidas (custaram rodadas de preview)
1. **Escala dupla**: primitivas com `scale=`/`size` já assam o tamanho; animar com `base*k` encolhe para quase nada (mofo e buracos sumiam). Use scale relativo.
2. **`hide_render` em empty não esconde filhos** (brush, roller, sol, nuvens, gaivotas apareciam em cenas erradas). `set_hide_tree`.
3. **Z-fight do outline** com peça colada no topo (roof × roof_top): o Solidify expande a casca; deixe 1–2 cm de folga.
4. **World ColorRamp**: Z é direcional [-1,1] (§5). Rampa errada = céu chapado ou faixa escura no horizonte.
5. **Corte da cabine C3**: se esconder todo o `X_`, o mar aparece por baixo do deck e o porão (giroscópio) fica "inundado". Mantenha casco submerso + faixa navy (`keep_c3`) e um `C_hold_trim` fechando a borda do corte.
6. **Cena subaquática com mar translúcido** = tudo azul e ilegível. Esconda o mar.
7. **Câmera espelhada** (swap Y/Z do `mk()`): proa/popa trocam de lado na tela; valide sempre.
8. **Legenda/overlay não existe no Blender**: a safe zone do 9:16 (topo para HUD, base para legendas) precisa ser respeitada pelas câmeras (assunto no terço médio; 20% de topo e base "livres" para HUD/legendas).
9. **Transparência EEVEE**: material com `alpha` exige `surface_render_method='BLENDED'`; para animar alpha por objeto, material por objeto.
10. **Textos de janela**: NÃO espere "renderizar letras" no Blender — todo texto/HUD/legenda fica no overlay Remotion.
11. **Nomes de objetos únicos**: `bpy.data.objects[name]` falha silenciosamente em `OB.get()`; use prefixos consistentes (X_, C_, e filhos do root).

## 8. Render EEVEE e desempenho
Setup (`boat_build.py`):
```python
sc.render.engine = 'BLENDER_EEVEE'         # 5.3 ainda usa BLENDER_EEVEE (não _NEXT)
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = 6060
sc.render.resolution_x = 1440; sc.render.resolution_y = 2560; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
sc.eevee.taa_render_samples = 6; sc.eevee.use_raytracing = False; sc.eevee.use_fast_gi = False; sc.eevee.use_shadows = True
sc.render.use_persistent_data = True       # em render_boat.py
```
- **Bench real (RTX 3070 Laptop 8 GB, ~430 objetos, 24 res ocean, TAA 6)**: `render_boat.py` ≈ **0,42 s/frame** em 1440×2560 JPEG q93; ~240 KB/frame; 6060 frames ≈ 42 min em 1 processo. 2 processos em paralelo: ~25–35 min.
- **Resume**: `render_boat.py` pula `f_####.jpg` existente > 15 KB; log a cada 20 frames em `render_START_END.log`.
- **Previews**: `preview_boat.py -- frame1,frame2 40` (40% de escala ≈ 576×1024, TAA 4, ~0,3–0,8 s/frame). Rodadas de 2–4 previews por iteração; conferir: enquadramento, corte, céu, mar, luz, persistência entre cenas.
- **Aceleração (por ordem de custo-benefício)**:
  1) mais processos em paralelo (3–4 faixas; GPU satura antes de 4, parte do tempo é CPU/depsgraph);
  2) `taa_render_samples` 6→4 (~1,5×; mais ruído em sombra suave);
  3) **aplicar/juntar** bevels, solidifies e estáticos de mesmo material (menos modificadores por frame) — mantendo por objeto só o que precisa animar/esconder;
  4) desligar/ocultar modificadores caros quando não visíveis (Ocean nas cenas sem mar);
  5) sombras: `sun.angle` menor; `use_shadow=False` em fills.
  - EEVEE é GPU raster (OptiX/CUDA não ajuda; Cycles é bem mais lento). `-t` não acelera EEVEE. Não reduzir resolução (política 1440p60).

## 9. Pós-Blender: overlay Remotion e finalização
1. `blender\encode_boat.ps1`: `ffmpeg -framerate 60 -start_number 1 -i frames/f_%04d.jpg -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 60 -movflags +faststart out\boat_3d.mp4` → copia p/ `public\blender\boat_3d.mp4`.
2. `render_v2.ps1` (Remotion `BarcoBlender`, chunks de 758 frames em `out/chunks_v2/`, `--gl=swangle --concurrency=1 --muted --codec=h264 --crf=18`). HUD DOM existente (`Barco.tsx`) é reaproveitado inteiro (Watermark, barra de progresso, cards de problema, chip de solução, termômetro, pills, CTA, `WordCaptions`), mais o `flash` branco de 0,14 s nos cortes de cena (mascara o corte do render 3D).
3. `finish_v2.ps1`: valida chunks (`ffmpeg -f null -`), concat `-c copy`, mux `public/audio/mix.wav` (AAC 192k 48k), `loudness.py -I -14 --tp -1.5 -o final_master_v2.mp4`, copia p/ `out/final_v2.mp4`, `ffprobe`.
4. QA: `verify.py`, `loudness.py`, `blackdetect`, `caption_qa.py` (o SRT/captions não mudam se a timeline não mudou), `video_qa_frames.py --n 16` + revisão V02/V03, checagem de `ffprobe` (6060 frames, 101,0 s).
5. Entrega: `ENTREGAS\<video>\video_v2.mp4` + `thumbnails\thumb_v2.jpg` (hero frame do Blender + `make_thumb_barco.py` estilo `sunset` ou `c0`; nunca sobrescrever v1).

## 10. Checklist de preview (antes do render completo)
- [ ] C0: barco inteiro no quadro, personagem legível, nuvens/sol sem sobreposição estranha, horizonte sem faixa escura.
- [ ] C1: personagem iluminado de frente, sem objetos atravessando.
- [ ] C2: onda visível e dentro do quadro, sem pilha de bolas, sem atravessar a cabine; porão sem "mar" por cima.
- [ ] C3: parede em bege quente (não cinza), corte sem inundar o porão, vapor em colunas finas, mofo verde legível, painéis amarelos vivos + setas.
- [ ] C4: cracas/algas nítidas sobre casco escuro, escova removendo tudo até o fim, rolo + tinta azul cobrindo o casco; brush/roller NUNCA sobrando depois da cena.
- [ ] C5: buracos como alaranjado+preto (não bolhas), colar de zinco + ânodos + quilha claros, desgaste do zinco no fim.
- [ ] C6: torneira conectada fisicamente à membrana, copo enchendo; painéis solares no teto; bateria visível.
- [ ] C7: tubo de descarga + gotas; tanque de retenção; doca/estação de bombeamento inteira na cena com mangueira ligada.
- [ ] C8: pôr do sol quente, nuvens/gulls/char coerentes; HUD/CTA no overlay.

## 11. Manim (segundo lugar do ranking de ferramentas 3D)
Manim Community 0.22.1 (pip; Python 3.13) é para **geometria/matemática/gráficos animados** (2D preciso, LaTeX). Não é para cenas com personagem/máquinas 3D. Use quando o vídeo for "prova visual" de um conceito matemático/físico; render `manim -qh` 1080p e componha no overlay/template como clipe.
