#!/usr/bin/env python3
"""caption_qa.py — valida legendas palavra-a-palavra (estilo video-workflow) e SRT.

Uso:
  python caption_qa.py --lines captions.json --duration 32 --write-srt out.srt
  python caption_qa.py --srt out.srt --duration 32
  python caption_qa.py --words words.json --duration 32

captions.json: {"lines":[{"text":"...","start":0.35,"end":5.55,"accentWords":["2004"]}], "forbid": ["MAE","NAO","VOCE"]}
Saida: JSON {"ok":bool,"errors":[...],"warnings":[...],"cues":N,"srt":"..."} e exit code 1 se houver erro.
"""
import argparse
import json
import re
import sys

MAX_WORD_CHARS = 16  # palavra unica na tela (fonte 78-82px em 1080/1440 com stroke) — acima disso quebra
MIN_CUE = 0.12
MAX_CUE = 2.6
MAX_SRT_LINE = 42
MAX_SRT_LINES = 2


def build_word_cues(lines):
    out = []
    for line in lines:
        raw = [w for w in str(line["text"]).strip().split() if w]
        tokens = []
        i = 0
        while i < len(raw):
            if len(raw[i]) <= 1 and i + 1 < len(raw):
                tokens.append(raw[i] + " " + raw[i + 1])
                i += 2
            else:
                tokens.append(raw[i])
                i += 1
        weights = [len(re.sub(r"[^\w]", "", w, flags=re.UNICODE)) + 1.6 for w in tokens]
        total = sum(weights) or 1.0
        t = float(line["start"])
        span = float(line["end"]) - float(line["start"])
        for tok, w in zip(tokens, weights):
            dur = span * w / total
            out.append({"text": tok.upper(), "start": t, "end": t + dur})
            t += dur
    return out


def norm_words(s):
    # remove pontuacao, mantem letras/numeros e acentos; caixa alta
    s = s.upper().replace("—", " ").replace("–", " ")
    s = re.sub(r"[^\w\sÀ-ÿ]", " ", s, flags=re.UNICODE)
    return [w for w in s.split() if w]


def srt_time(t):
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{c['text']}\n\n")


def check_cues(cues, duration, source_text=None, forbid=None):
    errors, warnings = [], []
    forbid = [w.upper() for w in (forbid or [])]
    prev_end = None
    for i, c in enumerate(cues):
        text = str(c.get("text", "")).strip()
        st, en = float(c.get("start", -1)), float(c.get("end", -1))
        tag = f"cue {i + 1} ({text!r})"
        if not text:
            errors.append(f"{tag}: texto vazio")
            continue
        if st < 0 or en <= st:
            errors.append(f"{tag}: tempo invalido start={st:.2f} end={en:.2f}")
            continue
        if duration is not None and en > duration + 0.05:
            errors.append(f"{tag}: termina depois do fim do video ({en:.2f} > {duration})")
        if prev_end is not None and st < prev_end - 0.02:
            errors.append(f"{tag}: sobrepoe o cue anterior ({st:.2f} < {prev_end:.2f})")
        prev_end = en
        if en - st < MIN_CUE:
            warnings.append(f"{tag}: duracao curta {en - st:.2f}s (< {MIN_CUE}s)")
        if en - st > MAX_CUE:
            warnings.append(f"{tag}: duracao longa {en - st:.2f}s (> {MAX_CUE}s)")
        if len(text) > MAX_WORD_CHARS:
            errors.append(f"{tag}: palavra longa demais ({len(text)} > {MAX_WORD_CHARS}) — risco de corte/quebra")
        if "  " in text or text != text.strip():
            errors.append(f"{tag}: espacos duplicados/nas bordas")
        if re.search(r"[A-Za-zÀ-ÿ]\s*[.!?]{2,}", text):
            warnings.append(f"{tag}: pontuacao repetida")
        for bad in forbid:
            if bad and bad in norm_words(text):
                errors.append(f"{tag}: termo proibido/sem acento {bad!r} presente")
        if i > 0 and cues[i - 1].get("text") == text and i > 1 and cues[i - 2].get("text") == text:
            warnings.append(f"{tag}: mesma palavra 3x seguida")
    if source_text:
        src = norm_words(source_text)
        got = []
        for c in cues:
            got += norm_words(str(c.get("text", "")))
        if src != got:
            # primeiro ponto de divergencia
            n = min(len(src), len(got))
            k = next((j for j in range(n) if src[j] != got[j]), n)
            errors.append(
                f"legenda diverge do roteiro na palavra {k + 1}: roteiro={src[k:k + 4]} legenda={got[k:k + 4]} "
                f"(tamanhos {len(src)} vs {len(got)})"
            )
    return errors, warnings


def check_srt(path, duration):
    errors, warnings, cues = [], [], []
    raw = open(path, encoding="utf-8-sig").read().replace("\r\n", "\n").strip()
    blocks = re.split(r"\n\s*\n", raw) if raw else []
    for b in blocks:
        lines = [l for l in b.split("\n") if l.strip() != ""]
        if len(lines) < 3:
            errors.append(f"bloco SRT incompleto: {b[:40]!r}")
            continue
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", lines[1])
        if not m:
            errors.append(f"timecode invalido no bloco {lines[0]!r}: {lines[1]!r}")
            continue
        g = [int(x) for x in m.groups()]
        st = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000.0
        en = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000.0
        text_lines = lines[2:]
        if len(text_lines) > MAX_SRT_LINES:
            errors.append(f"cue {lines[0]}: {len(text_lines)} linhas (> {MAX_SRT_LINES})")
        for tl in text_lines:
            if len(tl) > MAX_SRT_LINE:
                errors.append(f"cue {lines[0]}: linha longa ({len(tl)} > {MAX_SRT_LINE}): {tl[:50]!r}")
        cues.append({"text": " ".join(text_lines).strip(), "start": st, "end": en})
    e2, w2 = check_cues(cues, duration, None, None)
    return cues, errors + e2, warnings + w2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines")
    ap.add_argument("--words")
    ap.add_argument("--srt")
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--write-srt")
    ap.add_argument("--script-text", default=None)
    ap.add_argument("--forbid", default=None, help="lista separada por virgula (ex.: MAE,NAO,VOCE)")
    args = ap.parse_args()

    if args.srt:
        cues, errors, warnings = check_srt(args.srt, args.duration)
    else:
        if args.lines:
            data = json.load(open(args.lines, encoding="utf-8"))
            lines = data.get("lines", data)
            cues = build_word_cues(lines)
            forbid = data.get("forbid", [])
            if args.forbid:
                forbid += [x.strip() for x in args.forbid.split(",") if x.strip()]
            script_text = args.script_text or " ".join(l["text"] for l in lines)
            errors, warnings = check_cues(cues, args.duration, script_text, forbid)
            if args.write_srt:
                write_srt(cues, args.write_srt)
        elif args.words:
            cues = json.load(open(args.words, encoding="utf-8"))
            forbid = [x.strip() for x in args.forbid.split(",")] if args.forbid else []
            errors, warnings = check_cues(cues, args.duration, args.script_text, forbid)
        else:
            ap.error("informe --lines, --words ou --srt")
            sys.exit(2)

    out = {"ok": len(errors) == 0, "cues": len(cues), "errors": errors, "warnings": warnings}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()
