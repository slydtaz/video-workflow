#!/usr/bin/env python3
"""lock.py - lock de recursos do workspace para vários agentes/vídeos simultâneos.

Recursos sugeridos: gpu-1, gpu-2 (renders Blender), cpu-1, cpu-2 (Remotion/HyperFrames),
account-<CONTA>-publish (publicação), graphify, bootstrap, npm, mcp-blender-gui, plan-<NN>.

Uso:
  python lock.py acquire <recurso> --owner <agente> --project <slug> [--ttl 120] [--wait 0] [--workspace DIR]
  python lock.py release <recurso> --owner <agente> [--force] [--workspace DIR]
  python lock.py heartbeat <recurso> --owner <agente> [--workspace DIR]
  python lock.py status [--json] [--workspace DIR]
  python lock.py doctor [--workspace DIR]     # remove locks órfãos/expirados

Saída: código 0 = ok/adquirido; 1 = ocupado (busy); 2 = erro.
O lock é um arquivo JSON em <WORKSPACE>/.locks/<recurso>.lock criado atomicamente (O_EXCL).
"""
import argparse, json, os, socket, sys, time

def default_workspace():
    return os.environ.get("VIDEO_WORKSPACE") or os.path.join(os.path.expanduser("~"), "Videos", "WORKSPACE")

def locks_dir(ws):
    d = os.path.join(ws, ".locks")
    os.makedirs(d, exist_ok=True)
    return d

def lock_path(ws, res):
    safe = "".join(c for c in res if c.isalnum() or c in "-_.")
    if not safe:
        raise SystemExit("recurso invalido")
    return os.path.join(locks_dir(ws), safe + ".lock")

def pid_alive(pid):
    try:
        if os.name == "nt":
            import ctypes
            h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
            if not h:
                return False
            ctypes.windll.kernel32.CloseHandle(h)
            return True
        os.kill(int(pid), 0)
        return True
    except Exception:
        return False

def read_lock(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def is_stale(info, now=None):
    now = now or time.time()
    if not info:
        return True
    try:
        if info.get("host") == socket.gethostname() and info.get("pid") and not pid_alive(info["pid"]):
            return True
        if float(info.get("expires_at", 0)) < now:
            return True
    except Exception:
        return True
    return False

def try_acquire(ws, res, owner, project, ttl, note=""):
    p = lock_path(ws, res)
    now = time.time()
    for attempt in (0, 1):
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            info = {"resource": res, "owner": owner, "project": project, "pid": os.getpid(),
                    "host": socket.gethostname(), "since": now, "heartbeat": now,
                    "expires_at": now + ttl * 60, "ttl_min": ttl, "note": note}
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(info, f, ensure_ascii=False, indent=1)
            return True, info
        except FileExistsError:
            cur = read_lock(p)
            if attempt == 0 and is_stale(cur, now):
                try:
                    os.remove(p)
                except OSError:
                    pass
                continue
            return False, cur
    return False, read_lock(p)

def main():
    ap = argparse.ArgumentParser(description="Locks de recursos do workspace de vídeos")
    ap.add_argument("cmd", choices=["acquire", "release", "heartbeat", "status", "doctor"])
    ap.add_argument("resource", nargs="?")
    ap.add_argument("--owner", default=os.environ.get("OPENCODE_SESSION_ID") or os.environ.get("USERNAME") or "agent")
    ap.add_argument("--project", default="")
    ap.add_argument("--ttl", type=float, default=120.0, help="minutos até expirar (heartbeat renova)")
    ap.add_argument("--wait", type=float, default=0.0, help="segundos aguardando o lock liberar")
    ap.add_argument("--note", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--workspace", default=default_workspace())
    a = ap.parse_args()
    ws = a.workspace
    if a.cmd == "status":
        out = []
        for fn in sorted(os.listdir(locks_dir(ws))):
            if fn.endswith(".lock"):
                info = read_lock(os.path.join(locks_dir(ws), fn))
                out.append({"file": fn, "stale": is_stale(info), "info": info})
        if a.json:
            print(json.dumps(out, ensure_ascii=False, indent=1))
        else:
            if not out:
                print("(sem locks ativos)")
            for o in out:
                i = o["info"] or {}
                print(f"{o['file']:<32} {'STALE' if o['stale'] else 'held '} owner={i.get('owner')} project={i.get('project')} pid={i.get('pid')} host={i.get('host')}")
        return 0
    if a.cmd == "doctor":
        removed = []
        for fn in sorted(os.listdir(locks_dir(ws))):
            if fn.endswith(".lock"):
                p = os.path.join(locks_dir(ws), fn)
                info = read_lock(p)
                if is_stale(info):
                    try:
                        os.remove(p); removed.append(fn)
                    except OSError:
                        pass
        print("removidos:", removed if removed else "(nenhum)")
        return 0
    if not a.resource:
        print("informe o recurso", file=sys.stderr); return 2
    p = lock_path(ws, a.resource)
    if a.cmd == "acquire":
        deadline = time.time() + max(0.0, a.wait)
        while True:
            ok, info = try_acquire(ws, a.resource, a.owner, a.project, a.ttl, a.note)
            if ok:
                print(json.dumps({"acquired": True, "resource": a.resource, "lock": info}, ensure_ascii=False) if a.json else f"ACQUIRED {a.resource} ({a.owner})")
                return 0
            if time.time() >= deadline:
                print(json.dumps({"acquired": False, "resource": a.resource, "holder": info}, ensure_ascii=False) if a.json else f"BUSY {a.resource} held by {info}", file=sys.stderr)
                return 1
            time.sleep(1.0)
    if a.cmd == "heartbeat":
        info = read_lock(p)
        if not info:
            print("lock inexistente", file=sys.stderr); return 2
        if info.get("owner") != a.owner and not a.force:
            print(f"lock pertence a {info.get('owner')}", file=sys.stderr); return 1
        now = time.time(); info["heartbeat"] = now; info["expires_at"] = now + a.ttl * 60; info["ttl_min"] = a.ttl
        with open(p, "w", encoding="utf-8") as f: json.dump(info, f, ensure_ascii=False, indent=1)
        print("HEARTBEAT ok"); return 0
    if a.cmd == "release":
        info = read_lock(p)
        if not info:
            print("lock inexistente (nada a liberar)")
            return 0
        if info.get("owner") != a.owner and not a.force:
            print(f"lock pertence a {info.get('owner')} (use --force se for órfão)", file=sys.stderr); return 1
        try:
            os.remove(p)
        except OSError as e:
            print("erro ao remover:", e, file=sys.stderr); return 2
        print(f"RELEASED {a.resource}"); return 0
    return 2

if __name__ == "__main__":
    sys.exit(main())
