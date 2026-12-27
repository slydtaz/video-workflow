#!/usr/bin/env node
/**
 * video-workflow-skill installer (npx entrypoint)
 *
 * Copia a skill (SKILL.md + references + scripts) para ~/.agents/skills/video-workflow
 * e opcionalmente roda o bootstrap do workspace.
 *
 * Uso:
 *   npx video-workflow-skill                 # instala a skill e roda o bootstrap em modo check
 *   npx video-workflow-skill --apply         # instala a skill e roda o bootstrap em modo apply (instala o que o agente pode)
 *   npx video-workflow-skill --verify        # instala e roda o bootstrap --verify
 *   npx video-workflow-skill --no-bootstrap  # só instala os arquivos da skill
 *   npx video-workflow-skill --dir <pasta>   # instala em <pasta>/video-workflow (padrão: ~/.agents/skills)
 *   npx video-workflow-skill --link          # cria symlink em vez de copiar (útil em desenvolvimento)
 *   npx video-workflow-skill --workspace <pasta>  # repassa --workspace para o bootstrap
 */
import { cpSync, existsSync, lstatSync, mkdirSync, rmSync, symlinkSync, realpathSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const pkgRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const has = (n) => args.includes(n);
const opt = (n, d) => { const i = args.indexOf(n); return i >= 0 && args[i + 1] ? args[i + 1] : d; };

const items = ["SKILL.md", "README.md", "LICENSE", "references", "scripts"];
const agentsDir = resolve(opt("--dir", join(homedir(), ".agents", "skills")));
const dest = join(agentsDir, "video-workflow");

function log(msg) { console.log(`[video-workflow] ${msg}`); }

if (has("--help") || has("-h")) {
  console.log(`video-workflow-skill — instala a skill video-workflow e prepara o workspace.

Opções:
  --dir <pasta>        pasta de skills do agente (padrão: ~/.agents/skills) -> instala em <pasta>/video-workflow
  --link               cria symlink para este pacote em vez de copiar
  --apply              roda o bootstrap do workspace com --mode apply (instala skills extras, pillow/numpy, addon/MCP do Blender, pastas)
  --verify             roda o bootstrap com --verify (estrito)
  --workspace <pasta>  workspace de vídeos (padrão: env VIDEO_WORKSPACE ou ~/Videos/WORKSPACE)
  --no-bootstrap       não roda o bootstrap
  --help, -h           esta ajuda`);
  process.exit(0);
}

// 1) install skill files
if (resolve(agentsDir) === resolve(dirname(pkgRoot)) && has("--link")) {
  log(`origem e destino iguais (${dest}); nada a fazer`);
} else if (has("--link")) {
  mkdirSync(agentsDir, { recursive: true });
  try { if (lstatSync(dest)) rmSync(dest, { recursive: true, force: true }); } catch { /* not exists */ }
  symlinkSync(pkgRoot, dest, process.platform === "win32" ? "junction" : "dir");
  log(`skill linkada: ${dest} -> ${pkgRoot}`);
} else {
  mkdirSync(agentsDir, { recursive: true });
  try {
    if (existsSync(dest) && realpathSync(dest) === realpathSync(pkgRoot)) {
      log("rodando de dentro do próprio destino; pulando cópia");
    } else {
      try { if (lstatSync(dest)) rmSync(dest, { recursive: true, force: true }); } catch { /* not exists */ }
      mkdirSync(dest, { recursive: true });
      for (const it of items) {
        const src = join(pkgRoot, it);
        if (existsSync(src)) cpSync(src, join(dest, it), { recursive: true });
      }
      log(`skill instalada em ${dest}`);
    }
  } catch (e) {
    // dest may be a symlink/junction to pkgRoot (dev install): never delete the source
    if (existsSync(join(pkgRoot, "SKILL.md")) && existsSync(join(dest, "SKILL.md"))) {
      log(`destino já aponta para a skill (${dest}); pulando cópia`);
    } else {
      throw e;
    }
  }
}

// 2) bootstrap
if (has("--no-bootstrap")) process.exit(0);
const pyScript = join(dest, "scripts", "bootstrap_workspace.py");
if (!existsSync(pyScript)) {
  log(`bootstrap não encontrado em ${pyScript}`);
  process.exit(0);
}
const pyArgs = [pyScript, "--mode", has("--apply") ? "apply" : "check"];
if (has("--verify")) pyArgs.push("--verify");
const ws = opt("--workspace", "");
if (ws) pyArgs.push("--workspace", ws);
const r = spawnSync("python", pyArgs, { stdio: "inherit" });
if (r.error) {
  log("Python 3 não encontrado no PATH. Instale Python 3.11+ e rode de novo: python " + pyScript + " --mode check");
  process.exit(0);
}
log("depois do bootstrap rode o modo apply/verify conforme o relatório. A skill está em " + dest);
process.exit(r.status ?? 0);
