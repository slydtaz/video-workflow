#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bootstrap_workspace.py - prepara PC + WORKSPACE para o video-workflow.

Modos:
  --mode check   (padrao) so diagnostica: ferramentas, skills, MCP, template, workspace. Nao altera nada.
  --mode apply   instala o que o agente pode instalar (pip pillow/numpy, uvx mcp-for-blender + addon,
                 MCP blender no opencode.json, skills externas via `npx skills add`, pastas/arquivos-base do workspace).
  --verify       igual ao check mas retorna codigo 2 se faltar item bloqueante (python/ffmpeg/node/workspace).

O que o agente NAO instala sozinho: Blender (instalador do site), Penpot (conta/desktop), OAuth/contas,
chaves de API (ElevenLabs/SocialAPI etc.). Esses itens saem em USER ACTION REQUIRED com o link.

Uso:
  python bootstrap_workspace.py --mode check [--workspace DIR] [--json]
  python bootstrap_workspace.py --mode apply [--workspace DIR] [--skip-skills] [--skip-tools] [--skip-mcp] [--with-manim]
Nunca le conteudo de CREDENCIAIS.txt (apenas verifica se o arquivo existe).
"""
import argparse, importlib.util, json, os, platform, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
MANIFEST = os.path.join(HERE, "skills_manifest.json")

def default_ws():
    return os.environ.get("VIDEO_WORKSPACE") or os.path.join(os.path.expanduser("~"), "Videos", "WORKSPACE")

def run(cmd, timeout=600, cwd=None):
    try:
        p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        out = p.stdout.decode("utf-8", errors="replace").strip()
        return p.returncode, out
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except FileNotFoundError:
        return 127, "not found"
    except Exception as e:
        return 1, str(e)

def first_line(s, n=140):
    s = (s or "").strip().splitlines()
    return (s[0][:n] if s else "")

def find_blender():
    cands = []
    env = os.environ.get("BLENDER_EXE")
    if env and os.path.isfile(env):
        cands.append(env)
    if os.name == "nt":
        for base in (r"C:\Program Files\Blender Foundation", os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Blender Foundation")):
            if os.path.isdir(base):
                for d in sorted(os.listdir(base), reverse=True):
                    exe = os.path.join(base, d, "blender.exe")
                    if os.path.isfile(exe):
                        cands.append(exe)
        w = shutil.which("blender")
        if w:
            cands.append(w)
    else:
        for name in ("blender",):
            w = shutil.which(name)
            if w:
                cands.append(w)
    return cands[0] if cands else None

def find_uvx():
    w = shutil.which("uvx")
    if w:
        return w
    if os.name == "nt":
        for base in (os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages"),):
            if os.path.isdir(base):
                for root, dirs, files in os.walk(base):
                    if "uvx.exe" in files and root.lower().count("astral-sh") >= 0 and "uvx.exe" not in root:
                        pass
                # fast targeted search
                for d in os.listdir(base):
                    if "astral" in d.lower() or "uv" in d.lower():
                        for root, dirs, files in os.walk(os.path.join(base, d)):
                            if "uvx.exe" in files:
                                return os.path.join(root, "uvx.exe")
    return None

def tool_info():
    t = {}
    for name in ("python", "node", "npm", "npx", "ffmpeg", "ffprobe", "git", "graphify", "uv", "uvx", "blender", "manim"):
        p = shutil.which(name)
        t[name] = {"found": bool(p), "path": p}
    b = find_blender()
    t["blender"]["found"] = bool(b) or t["blender"]["found"]
    t["blender"]["path"] = b or t["blender"]["path"]
    ux = find_uvx()
    t["uvx"]["found"] = bool(ux) or t["uvx"]["found"]
    t["uvx"]["path"] = ux or t["uvx"]["path"]
    # versions (best effort)
    vers = {
        "python": [sys.executable, "--version"],
        "node": [t["node"]["path"], "--version"] if t["node"]["found"] else None,
        "ffmpeg": [t["ffmpeg"]["path"], "-version"] if t["ffmpeg"]["found"] else None,
        "blender": [t["blender"]["path"], "--version"] if t["blender"]["found"] else None,
        "git": [t["git"]["path"], "--version"] if t["git"]["found"] else None,
        "graphify": [t["graphify"]["path"], "--version"] if t["graphify"]["found"] else None,
    }
    for k, cmd in vers.items():
        if not cmd:
            continue
        rc, out = run(cmd, timeout=60)
        t[k]["version"] = first_line(out, 60) if rc == 0 else ""
    return t

def module_ok(name):
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False

def ensure_dir(p, apply, created):
    if os.path.isdir(p):
        return
    if apply:
        os.makedirs(p, exist_ok=True)
        created.append(p)

def write_if_missing(p, content, apply, created):
    if os.path.isfile(p):
        return
    if apply:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        created.append(p)

WS_TEMPLATES = {
    ".locks/README.md": "# .locks - travas de recursos para varios agentes\n\nCada recurso tem um arquivo `<recurso>.lock` (JSON) criado atomicamente.\nUse `python <skill>/scripts/lock.py acquire|release|status|doctor --workspace <WORKSPACE>`.\nRecursos: `gpu-1`, `gpu-2` (renders Blender), `cpu-1`, `cpu-2` (Remotion/HyperFrames), `account-<CONTA>-publish`, `graphify`, `bootstrap`, `npm`, `plan-<NN>`.\nNunca apague um lock de outro agente vivo; use `lock.py doctor` para limpar orfaos/expirados.\n",
    "state/README.md": "# state - estado operacional do workspace\n\nArquivos pequenos e compartilhados: fila/claims (`state/claims/`), relatorios de bootstrap, status de render.\nRegra: 1 agente = 1 projeto = 1 pasta em `CONTAS/<CONTA>/SHORTS|LONGOS/<slug>`; nunca edite `out/` ou `frames/` de outro projeto.\n",
    "FERRAMENTAS/LEIA-ME-bootstrap.md": "# Bootstrap do workspace (skill video-workflow)\n\nRode na raiz do workspace ou de qualquer pasta:\n\n```powershell\npython $env:USERPROFILE\\.agents\\skills\\video-workflow\\scripts\\bootstrap_workspace.py --mode check\npython $env:USERPROFILE\\.agents\\skills\\video-workflow\\scripts\\bootstrap_workspace.py --mode apply\npython $env:USERPROFILE\\.agents\\skills\\video-workflow\\scripts\\bootstrap_workspace.py --verify\n```\n\nO modo `apply` instala o que o agente pode (skills externas, pillow/numpy, addon do Blender, MCP no opencode.json, pastas-base) e lista o que o usuario precisa fazer (Blender, Penpot, OAuth, chaves).\nDetalhes: `~/.agents/skills/video-workflow/references/workspace-bootstrap-multiagent.md`.\n",
    "CONTAS/_MODELO/LEIA-ME-conta.md": "# Modelo de conta\n\nCopie esta pasta para `CONTAS/<NOME-DA-CONTA>/` e crie:\n- `CREDENCIAIS.txt` (campos: email, @, URL, observacoes/OAuth; senhas/tokens nunca sao lidos pelo agente)\n- `SHORTS/` (videos ate 3 min) e `LONGOS/` (5-20 min)\n- `CATALOGO` da conta: `CATALOGO/conta-<slug>.md`\n",
    "CONTAS/_MODELO/CREDENCIAIS.template.txt": "# Copie como CREDENCIAIS.txt e preencha SEM senhas (contas OAuth):\nemail: \nyoutube: \ninstagram: \ntiktok: \nobservacoes: conta OAuth sem senha\n",
}

def ensure_workspace(ws, apply):
    created = []
    dirs = ["ENTREGAS", "CONTAS", "FERRAMENTAS", "FERRAMENTAS/MARCA", "FERRAMENTAS/REFERENCIAS", "FERRAMENTAS/SCRIPTS",
            "CATALOGO", "CATALOGO/videos", "CATALOGO/pesquisa", "CATALOGO/planos", "state", "state/claims", ".locks"]
    for d in dirs:
        ensure_dir(os.path.join(ws, d), apply, created)
    for rel, content in WS_TEMPLATES.items():
        write_if_missing(os.path.join(ws, rel), content, apply, created)
    # accounts found (presence only; never read credentials contents)
    accounts = []
    cdir = os.path.join(ws, "CONTAS")
    if os.path.isdir(cdir):
        for d in sorted(os.listdir(cdir)):
            p = os.path.join(cdir, d)
            if os.path.isdir(p) and not d.startswith("_"):
                accounts.append({"name": d, "credentials_file": os.path.isfile(os.path.join(p, "CREDENCIAIS.txt")),
                                 "shorts": os.path.isdir(os.path.join(p, "SHORTS")), "longos": os.path.isdir(os.path.join(p, "LONGOS"))})
    template_ok = os.path.isfile(os.path.join(ws, "FERRAMENTAS", "TEMPLATE-REMOTION", "package.json"))
    graphify_ok = os.path.isdir(os.path.join(ws, "graphify-out"))
    return {"created": created, "accounts": accounts, "template_remotion": template_ok, "graphify_out": graphify_ok}

def opencode_config_path():
    return os.environ.get("OPENCODE_CONFIG") or os.path.join(os.path.expanduser("~"), ".config", "opencode", "opencode.json")

def check_mcp(apply, uvx_path):
    p = opencode_config_path()
    info = {"path": p, "exists": os.path.isfile(p), "blender_configured": False, "changed": False, "warning": None}
    if not info["exists"]:
        info["warning"] = "opencode.json nao encontrado (defina OPENCODE_CONFIG ou rode dentro do OpenCode)"
        return info
    try:
        with open(p, encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception as e:
        info["warning"] = f"nao consegui ler opencode.json: {e}"
        return info
    servers = (((cfg.get("mcp") or {}).get("servers")) or {})
    if "blender" in servers:
        info["blender_configured"] = True
        return info
    if apply and uvx_path:
        ts = time.strftime("%Y%m%d-%H%M%S")
        shutil.copy2(p, p + f".bak-pre-bootstrap-{ts}")
        cfg.setdefault("mcp", {}).setdefault("servers", {})["blender"] = {"type": "local", "command": [uvx_path, "mcp-for-blender"]}
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        info["blender_configured"] = True
        info["changed"] = True
    return info

def blender_addon_status(blender_exe):
    st = {"blender": blender_exe, "addon_file": False, "addon_path": None}
    if not blender_exe:
        return st
    rc, out = run([blender_exe, "-b", "--python-expr", "import bpy; print('BLVER', bpy.app.version_string)"], timeout=120)
    m = re.search(r"BLVER\s+(\d+)\.(\d+)", out or "")
    ver = (m.group(1) + "." + m.group(2)) if m else None
    if ver:
        appdata = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
        sub = "Blender Foundation" if os.name == "nt" else "blender"
        base = os.path.join(appdata, sub, "Blender") if os.name == "nt" else os.path.join(os.path.expanduser("~"), ".config", "blender")
        cand = os.path.join(base, ver, "scripts", "addons", "blender_mcp.py")
        st["addon_path"] = cand
        st["addon_file"] = os.path.isfile(cand)
        st["version"] = ver
    return st

def setup_blender_addon(apply, blender_exe, uvx_path, skip_tools):
    st = blender_addon_status(blender_exe)
    st["installed_now"] = False
    if skip_tools or not blender_exe:
        return st
    if apply and not st["addon_file"] and uvx_path:
        rc, out = run([uvx_path, "mcp-for-blender", "install-addon"], timeout=300)
        st["install_rc"] = rc
        st["addon_file"] = os.path.isfile(st.get("addon_path") or "")
        st["installed_now"] = st["addon_file"]
    if apply and st["addon_file"]:
        rc, out = run([blender_exe, "-b", "--python-expr",
                       "import bpy; bpy.ops.preferences.addon_enable(module='blender_mcp'); bpy.ops.wm.save_userpref(); print('ADDON_OK')"], timeout=180)
        st["enabled_rc"] = rc
    return st

def pip_install(pkgs, apply):
    res = {"installed": [], "failed": []}
    if not apply:
        return res
    rc, out = run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "-q"] + pkgs, timeout=900)
    if rc == 0:
        res["installed"] = pkgs
    else:
        res["failed"] = [{"pkgs": pkgs, "out": out[-400:]}]
    return res

def check_skills(apply, skip_skills, ws):
    man = {"repos": {}}
    if os.path.isfile(MANIFEST):
        try:
            man = json.load(open(MANIFEST, encoding="utf-8"))
        except Exception as e:
            return {"error": f"manifest invalido: {e}"}
    installed = set()
    lockp = os.path.join(os.path.expanduser("~"), ".agents", ".skill-lock.json")
    if os.path.isfile(lockp):
        try:
            installed = set(json.load(open(lockp, encoding="utf-8")).get("skills", {}).keys())
        except Exception:
            pass
    sdir = os.path.join(os.path.expanduser("~"), ".agents", "skills")
    on_disk = set(os.listdir(sdir)) if os.path.isdir(sdir) else set()
    missing_repos = {}
    for repo, names in (man.get("repos") or {}).items():
        miss = [n for n in names if n not in installed and n not in on_disk]
        if miss:
            missing_repos[repo] = miss
    res = {"installed_count": len(on_disk), "manifest_repos": len(man.get("repos") or {}),
           "missing_repos": len(missing_repos), "installed_now": [], "failed": [], "self_skill": os.path.isfile(os.path.join(sdir, "video-workflow", "SKILL.md"))}
    if apply and not skip_skills:
        npx = shutil.which("npx")
        for repo, miss in list(missing_repos.items()):
            cmd = [npx, "-y", "skills", "add", repo, "-g", "-y", "--copy"]
            # install every skill of the repo that is missing (space separated list after --skill)
            cmd += ["--skill"] + miss
            rc, out = run(cmd, timeout=900)
            if rc == 0:
                res["installed_now"].append({"repo": repo, "skills": miss})
            else:
                res["failed"].append({"repo": repo, "skills": miss, "rc": rc, "out": out[-300:]})
        try:
            res["installed_count"] = len(os.listdir(sdir))
        except Exception:
            pass
    return res

def build_user_actions(tools, mods, sk, ws_info, mcp, addon, args):
    acts = []
    if not tools["blender"]["found"]:
        acts.append("INSTALAR Blender 5.3 (necessario para videos 3D/T1): https://www.blender.org/download/ -> depois rode o bootstrap --mode apply de novo (addon + MCP).")
    if not (tools["node"]["found"] and tools["npx"]["found"]):
        acts.append("INSTALAR Node.js 20.19+/22.13+ (Remotion/HyperFrames/skills CLI): https://nodejs.org/")
    if not (tools["ffmpeg"]["found"] and tools["ffprobe"]["found"]):
        acts.append("INSTALAR FFmpeg 6.1+ (decode/encode/QA): https://ffmpeg.org/download.html ou 'winget install Gyan.FFmpeg'.")
    if not (tools["uvx"]["found"] or tools["uv"]["found"]):
        acts.append("INSTALAR uv/uvx (para o MCP do Blender): 'winget install astral-sh.uv' ou https://docs.astral.sh/uv/")
    if os.name == "nt" and not tools["git"]["found"]:
        acts.append("INSTALAR Git (skills via GitHub): https://git-scm.com/download/win")
    if not mods.get("PIL") or not mods.get("numpy"):
        acts.append("Python: instalar pillow e numpy (o --mode apply faz via pip).")
    if not mods.get("manim"):
        acts.append("OPCIONAL (Manim p/ videos de matematica/geometria): 'python -m pip install manim' ou re-rode com --with-manim.")
    if not addon.get("addon_file") and tools["blender"]["found"]:
        acts.append("Blender: habilite o addon blender_mcp (rode --mode apply com uvx instalado ou instale o addon via 'uvx mcp-for-blender install-addon').")
    if not ws_info.get("template_remotion"):
        acts.append("Copie/clone o TEMPLATE-REMOTION para WORKSPACE/FERRAMENTAS/TEMPLATE-REMOTION (Remotion 4 + R3F + Three.js). Publique-o como repo privado ou copie de outra maquina.")
    if not ws_info.get("accounts"):
        acts.append("Crie a primeira conta em WORKSPACE/CONTAS/<CONTA>/ (veja CONTAS/_MODELO) com CREDENCIAIS.txt (sem senhas; OAuth/Observacoes) e as pastas SHORTS/ LONGOS/.")
    else:
        for a in ws_info["accounts"]:
            if not a.get("credentials_file"):
                acts.append(f"Conta {a['name']}: crie CREDENCIAIS.txt (campos OAuth, sem senhas) em CONTAS/{a['name']}/.")
    acts.append("OPCIONAL Penpot (design/UI/mockups antes do 3D; nao e necessario para render): crie conta em https://penpot.app ou rode self-host; configure PENPOT_URL/PENPOT_TOKEN no ambiente se for usar automacao.")
    acts.append("OAuth/contas de publicacao: YouTube (youtube-studio MCP), SocialAPI/Postiz (TikTok/Instagram). OAuth e conectado pelo usuario; nunca cole segredos no chat.")
    acts.append("Chaves de IA: ElevenLabs (TTS/SFX/musica) via conector/MCP; opcional. Custo zero por padrao: HyperFrames/Remotion/Blender/ffmpeg rodam locais.")
    return acts

def main():
    ap = argparse.ArgumentParser(description="Bootstrap do workspace de videos (skill video-workflow)")
    ap.add_argument("--mode", choices=["check", "apply"], default="check")
    ap.add_argument("--workspace", default=default_ws())
    ap.add_argument("--verify", action="store_true", help="modo estrito: codigo 2 se faltar item bloqueante")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--skip-skills", action="store_true")
    ap.add_argument("--skip-tools", action="store_true")
    ap.add_argument("--skip-mcp", action="store_true")
    ap.add_argument("--with-manim", action="store_true")
    a = ap.parse_args()
    apply = a.mode == "apply"
    ws = os.path.abspath(a.workspace)
    rep = {"when": time.strftime("%Y-%m-%d %H:%M:%S"), "mode": a.mode, "workspace": ws, "platform": platform.platform()}
    tools = tool_info()
    rep["tools"] = {k: {"found": v["found"], "path": v.get("path"), "version": v.get("version", "")} for k, v in tools.items()}
    mods_before = {"PIL": module_ok("PIL"), "numpy": module_ok("numpy"), "manim": module_ok("manim")}
    pip_res = {"installed": [], "failed": []}
    if apply and not a.skip_tools:
        need = [p for p, m in (("pillow", mods_before["PIL"]), ("numpy", mods_before["numpy"])) if not m]
        if a.with_manim and not mods_before["manim"]:
            need.append("manim")
        if need:
            pip_res = pip_install(need, apply=True)
    mods_after = {"PIL": module_ok("PIL"), "numpy": module_ok("numpy"), "manim": module_ok("manim")}
    rep["python_modules"] = mods_after
    rep["pip"] = pip_res
    rep["workspace_info"] = ensure_workspace(ws, apply)
    rep["template_remotion"] = rep["workspace_info"]["template_remotion"]
    mcp = {"skipped": True}
    if not a.skip_mcp:
        mcp = check_mcp(apply, tools["uvx"].get("path"))
    rep["mcp"] = mcp
    addon = setup_blender_addon(apply, tools["blender"].get("path"), tools["uvx"].get("path"), a.skip_tools)
    rep["blender_addon"] = addon
    sk = check_skills(apply, a.skip_skills, ws)
    rep["skills"] = sk
    blocking = []
    for k in ("ffmpeg", "ffprobe", "node", "npx"):
        if not tools[k]["found"]:
            blocking.append(f"tool:{k}")
    if tools["python"]["found"] is False:
        blocking.append("tool:python")
    rep["blocking"] = blocking
    rep["user_actions"] = build_user_actions(tools, mods_after, sk, rep["workspace_info"], mcp, addon, a)
    # output
    if a.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1))
    else:
        print(f"== video-workflow bootstrap [{a.mode}] {rep['when']} ==")
        print(f"workspace: {ws}")
        print("\n[TOOLS]")
        for k, v in rep["tools"].items():
            print(f"  {'OK ' if v['found'] else '-- '} {k:<9} {v.get('version','') or ''} {v.get('path') or ''}"[:150])
        print(f"  python modules: " + ", ".join(f"{k}={'OK' if v else '--'}" for k, v in mods_after.items()))
        if pip_res.get("installed") or pip_res.get("failed"):
            print("  pip:", pip_res.get("installed"), "FALHAS:", len(pip_res.get("failed", [])))
        print("\n[WORKSPACE]")
        wi = rep["workspace_info"]
        print(f"  template-remotion: {'OK' if wi['template_remotion'] else '--'} | graphify-out: {'OK' if wi['graphify_out'] else '--'} | contas: {[x['name'] for x in wi['accounts']] or '--'}")
        if wi["created"]:
            print(f"  criados agora: {len(wi['created'])} pastas/arquivos")
        print("\n[MCP]")
        print("  " + ("skipped" if mcp.get("skipped") else f"opencode.json={mcp.get('path')} blender={'OK' if mcp.get('blender_configured') else '--'}" + (" (alterado agora)" if mcp.get("changed") else "") + (f" WARN:{mcp.get('warning')}" if mcp.get("warning") else "")))
        print("\n[BLENDER ADDON]")
        if tools["blender"]["found"]:
            print(f"  blender {addon.get('version','?')} addon_file={'OK' if addon.get('addon_file') else '--'}" + (" instalado agora" if addon.get("installed_now") else "") + (f" enabled_rc={addon.get('enabled_rc')}" if "enabled_rc" in addon else ""))
        else:
            print("  blender nao encontrado")
        print("\n[SKILLS]")
        if sk.get("error"):
            print("  ERRO:", sk["error"])
        else:
            print(f"  instaladas: {sk.get('installed_count')} | manifest: {sk.get('manifest_repos')} repos | faltando: {sk.get('missing_repos')} repos | video-workflow: {'OK' if sk.get('self_skill') else '--'}")
            if sk.get("installed_now"):
                print(f"  instaladas agora: {[(x['repo'], len(x['skills'])) for x in sk['installed_now']]}")
            if sk.get("failed"):
                print(f"  FALHAS: {[(x['repo'], x.get('rc')) for x in sk['failed']]}")
        print("\n[USER ACTION REQUIRED]")
        for i, act in enumerate(rep["user_actions"], 1):
            print(f"  {i}. {act}")
        if blocking:
            print("\n[BLOQUEANTES] " + ", ".join(blocking))
        print("\nResumo: " + ("PRONTO (com avisos do usuario)" if not blocking else "FALTAM ITENS BLOQUEANTES: " + ", ".join(blocking)))
        if not apply:
            print("Nada foi alterado (modo check). Para instalar/configurar o que o agente pode: --mode apply")
    if a.verify and (blocking or not rep["workspace_info"]["template_remotion"] or not sk.get("self_skill")):
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
