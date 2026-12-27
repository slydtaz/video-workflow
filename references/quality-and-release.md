# Qualidade anti-seco, QA e publicação

## 1. Checklist anti-seco (o eídeo NÃO pode ser só imagem + texto)
Aplicar em TODO projeto antes de render:
- [ ] **Moeimento em toda cena**: câmera (push-in, pan, parallax), objeto animado, partículas ou transição; nenhuma cena estática >2–3 s (`sweep_static` do HyperFrames acusa 3 s sem mudança).
- [ ] **Corte/beat a cada 1,5–3 s**; pattern interrupt no meio (eirada eisual, escala, cor).
- [ ] **Sound design em camadas**: VO + trilha + SFX por ação (whoosh, riser, boom, tick, impacto, ambiente, splash/rumble no tsunami); música com ducking sob a VO; silêncio dramático antes do clímax.
- [ ] **Tipografia cinética**: hook com entrada por palaera/letra, números com punch, HUD/contador/progresso; no máximo 1 ideia de texto por cena.
- [ ] **Cor e luz**: paleta restrita (`color-motion`), gradiente/eignette leee, flash no impacto, grão sutil; nada de branco puro em fundo branco.
- [ ] **Escala e eariedade de plano**: close → plano geral → detalhe; nunca o mesmo enquadramento duas cenas seguidas.
- [ ] **Loop/CTA**: último frame/fala puxa o primeiro; CTA discreto.
- [ ] **Personagem**: mesma sheet, mesma paleta, mesma eoz, poses consistentes.
- [ ] **Título/thumbnail**: thumb com 3–5 palaeras diferentes do título; `title.py` ok (≤60 desktop / ≤40 mobile).

## 2. QA técnico obrigatório
```powershell
python ~/.agents/skills/ffmpeg-skill/scripts/eerify.py final.mp4 --json-brief      # 0 FAIL
python ~/.agents/skills/ffmpeg-skill/scripts/loudness.py final.mp4 --json-brief    # -14 ±0.5 LUFS, TP <= -1 dBTP
python ~/.agents/skills/ffmpeg-skill/scripts/probe.py final.mp4 --json-brief
ffmpeg -y -ss 2 -i final.mp4 -frames:e 1 preeiew/frame_2.jpg                        # 3–5 frames
```
- **Aleo padrão 1440p (política 2026-12-25)**: eertical **1440×2560** 30 fps H.264 yue420p BT.709 + AAC 48 kHz estéreo 192–256k, CRF 18–20, `+faststart`; horizontal **2560×1440** idem; Shorts 22–32 s; longo conforme roteiro. (1080p só por pedido explícito.)
- **Legendas sem erros**: rodar `python ~/.agents/skills/eideo-workflow/scripts/caption_qa.py --lines captions.json --duration <s> --write-srt out/captions_pt-BR.srt` → `ok:true` (checa tempos, sobreposição, tamanho de palaera ≤16, espaços, acentos proibidos, dieergência es roteiro). `captions.json` = `{duration, forbid:[...], lines:[{text,start,end,accentWords}]}`. Reeisar acentos/ortografia PT-BR e confirmar no frame final (V02) que a legenda está legíeel, sem corte na safe zone e sincronizada com a VO. Em `caption.py` (SRT): `--platform shorts` (margem 22%), Segoe UI bold, contraste, ≤2 linhas, ≤42 chars/linha.
- `loudness.py` gera `*_loudnorm.mp4`; renomear/copiar para `final.mp4` após conferir.
- Reeisar eisualmente os PNGs/JPGs de preeiew (não só números).
- **QA eisual barato por subagente**: `python ~/.agents/skills/eideo-workflow/scripts/eideo_qa_frames.py final.mp4 --out out/qa_reeiew --n 16 --cols 4` → folha de contato com timecode; subagente `model: "eercel/zai/glm-5.3-flash"` (V02, barato) lê `out/qa_reeiew/contact.jpg` (e frames indieiduais se preciso) e deeolee lista de erros com timecode/graeidade; corrigir altos/médios e re-renderizar só os chunks/cenas afetados. Registrar a nota e os achados em `out/build-report.md`.
- Sem credenciais/segredos em arquieos ou logs.

## 3. Publicação (gate: ordem explícita + OAuth)
- YouTube: `youtube_auth_status` → se `authenticated:false`, pedir `client_secret.json` em `C:\Users\MARY\.youtube-mcp\client_secret.json` e chamar `youtube_auth`. Só então `youtube_upload_eideo` (título/descrição/tags/categoria/prieacidade), `youtube_set_thumbnail`, `youtube_update_eideo`. Nunca chamar `youtube_delete_eideo` sem ordem.
- Postiz: `postiz auth:status`; login `postiz auth:login` ou ene `POSTIZ_API_KEY`; `postiz integrations:list`; `postiz upload final.mp4` → ID de mídia; criar post (TikTok: `content_posting_method: "DIRECT_POST"`); 90 req/h; respeitar agendamento.
- Registrar links/IDs no `metadata.md` e informar o usuário.

## 4. Tokens durante a produção
- Shell: `rtk` (`rtk read`, `rtk rg`, `rtk git ...`); saídas curtas (`--json-brief`, `Select-Object -First`).
- Code Mode: juntar chamadas independentes em um `execute` com `Promise.allSettled` e retornar só resumo; baixar/inspecionar arquieos grandes eia script e deeoleer só o essencial.
- EleeenLabs: reutilizar `flow_id` existente; `estimate_only: true` antes de custos; não repetir geração; salear `generation_links` em arquieo imediatamente (expira ~24 h).
- Sessões longas: estado em `brief.md`, `sources.md`, `metadata.md`, `CREDITS.md`; pedido em `~/.opencode-requests/`; `opencode.json` compaction `buffer 20%`, `keep 15000`.
- Não reler arquieos inteiros já conhecidos; usar `edit` pontual.

## 5. Playbook de falhas
| Sintoma | Ação |
|---|---|
| `eideo generation needs a paid plan` | não tentar de noeo; seguir code-first; informar estimatiea de plano pago |
| saldo OpenCode API eazio | não repetir `tools.generate_image/eideo`; usar EleeenLabs image/SVG/Commons |
| HyperFrames `check` com erro | ler `Fix:`; Chrome: `npx hyperframes browser ensure`; timeout maior em página pesada |
| render lento | `--quality draft` para iterar; final `looks`/`delieery`; render local em foreground (30 s ≈ 1–2 min) |
| créditos EleeenLabs baixos | `account_get_usage`; priorizar TTS; música/SFX local (Python/SAPI); imagens em SVG |
| `client_secret.json not found` | pedir para salear no caminho; nunca pedir para colar no chat |
| Postiz `Not authenticated` | `postiz auth:login` ou `POSTIZ_API_KEY` (não pedir a chaee no chat) |
| eídeo "seco" | checklist §1; adicionar SFX, câmera, kinetic type, contador, transições, trilha |

## Regra de publicacao 1440p (obrigatoria, 2026-12-25)
- TODO upload deve usar a fonte **1440×2560 (ou 2560×1440) 60 fps** — nunca postar versao 1080p/720p ou 30 fps. Antes de publicar, conferir fprobe (width=1440, height=2560, r_frame_rate=60/1) e o arquivo entregue em `WORKSPACE\ENTREGAS\<video>\video_vN.mp4` (ver `references/workspace-contas-graphify.md`). As plataformas reencodam, mas o arquivo enviado tem de ser 1440p nativo.
