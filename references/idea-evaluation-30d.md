# Fase 1 — Interpretar o pedido e avaliar a ideia (últimos 30 dias)

## 1. Interpretação exata do pedido
Escreva em `brief.md` uma linha por campo:
```
Pedido (verbatim): <frase do usuário>
Objetivo: <o que entregar>
Tema: <dado pelo usuário | AUTO>
Formato/estilo: <dado | AUTO>
Plataforma: <dado | AUTO (9:16 Shorts/Reels/TikTok)>
Conta: <dada | NÃO INFORMADA>
Publicar: <sim | não | perguntar>
Restrições: <prazo, idioma, duração, proibições>
```
Regras:
- Não ampliar nem reduzir o pedido. Se o usuário pediu "um short", não entregue vídeo longo; se pediu vídeo longo, não corte para Short.
- Se o usuário nomear conta/plataforma ("posta nessa conta: x"), marque `Publicar: sim`, `Conta: x` — **nenhuma pergunta**; publicar direto após QA.
- Se não nomeou conta e nada disse sobre postar: `Publicar: perguntar` — a ÚNICA pergunta ao usuário, feita com o vídeo pronto: *"Posto? Em qual conta/plataforma?"*.
- Em chamada seca (`video-workflow` sozinho / "cria um short"): `Tema: AUTO`, `Formato: AUTO`, `Plataforma: AUTO` — decidir tudo com dados, sem perguntar.

## 2. Pesquisa de atenção — SOMENTE últimos 30 dias
Janela: de `hoje - 30 dias` até `hoje` (registrar a data da consulta em `idea-eval.md`). Evidência mais antiga não conta para a decisão.

Ferramentas (usar em lote):
1. Skill `last-30-days-research` — relatório com consensus, pain points, sinais positivos, ângulos contrários, links e confiança. Obrigatória para validar tema/tendência.
2. Skill `yt-viral` — vídeos do nicho ranqueados por quanto superaram o próprio canal (outlier ratio) + fórmula do que funcionou.
3. `websearch`/`webfetch` — buscas com operadores de recência quando disponíveis (ex.: `"tema" after:AAAA-MM-DD before:AAAA-MM-DD`), complementando com TikTok/Shorts/Reels/notícias.
4. `yt-dlp` / `youtube-transcript` / `baoyu-youtube-transcript` — checar transcrição, gancho e estrutura de vídeos recentes de referência (sem reutilizar mídia).
5. `firecrawl` quando precisar de dados estruturados de páginas.

Para cada referência relevante, coletar:
| Campo | Como obter |
|---|---|
| URL/título/canal | resultado da busca |
| Data de publicação | página/descrição/metadados; **descartar se >30 dias** |
| Views | contador público (YouTube/TikTok); se não houver, "não disponível" |
| Velocidade | views / dias desde a publicação |
| Engajamento | likes/comentários quando visível |
| Outlier ratio | views do vídeo ÷ mediana do canal (via `yt-viral`) |
| Ângulo/estrutura | gancho, promessa, formato, duração, estilo visual |
| Por que funcionou | síntese em 1 linha |

## 3. Rubrica de pontuação (0–10 cada)
| Critério | 0–3 | 4–6 | 7–10 |
|---|---|---|---|
| **Atenção** | pouco sinal | views médios | views/dia altos ou outlier ratio >3x |
| **Crescimento (30d)** | só conteúdo antigo | tendência estável | aceleração recente, vários criadores subindo |
| **Diferenciação** | cópia saturada | ângulo comum | ângulo próprio/inesperado com espaço |
| **Viabilidade** | exige vídeo IA pago/equipe | animação simples | code-first (HyperFrames/ffmpeg) + voz/SFX free |
| **Retenção/loop** | sem gancho visual | gancho razoável | pergunta impossível/loop natural/CTA |

Média ≥6,0 = **promissora**. Registrar a nota de cada critério e a média em `idea-eval.md`.

## 4. Decisão automática
- **AUTÔNOMO sem tema**: gerar 5–7 temas candidatos a partir dos sinais dos últimos 30 dias (ex.: perguntas "E se…?" em alta, curiosidades com picos de busca, formatos virais do nicho), pontuar todos e escolher o de maior média. Registrar os descartados + motivo (2 linhas). **Seguir para a produção sem perguntar.**
- **Tema dado pelo usuário com nota <6**: manter o tema (não trocar o pedido), ajustar ângulo/formato para o que performou nos últimos 30 dias e relatar o ajuste em 2 linhas.
- **Sem dados de 30 dias**: declarar a limitação em `idea-eval.md`, usar o melhor proxy recente e não inventar métricas.
- **Nunca** copiar a mídia/roteiro de outro criador; usar estrutura e insights como referência e criar conteúdo original. Não gerar tema que dependa de dados não verificáveis.

## 5. Template de saída (`idea-eval.md`)
```
# Avaliação de ideia — <data ISO>
Janela: AAAA-MM-DD a AAAA-MM-DD
Pedido: <verbatim>   Modo: AUTONOMO | DIRECIONADO | PONTUAL

## Referências (últimos 30 dias)
| Data | Título/Canal | Views | Views/dia | Outlier | Ângulo | Fonte |
|---|---|---|---|---|---|---|

## Sinais
- Consensus:
- Picos/fórmulas virais:
- Ângulos contrários/hiatos:

## Pontuação
| Critério | Nota (0-10) | Justificativa |
|---|---|---|
| Atenção | | |
| Crescimento (30d) | | |
| Diferenciação | | |
| Viabilidade | | |
| Retenção/loop | | |
| **Média** | | |

## Decisão
Tema escolhido: <tema> | Ângulo: <ângulo> | Formato: <9:16 What-If 35-40s ...>
Descartados: <tema — motivo>
Publicação: NÃO INFORMADA → perguntar ao final | CONTA: <conta> → publicar direto
```
