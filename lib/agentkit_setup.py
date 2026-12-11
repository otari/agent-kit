"""Optional install + init of the spec-driven framework (GitHub Spec Kit or OpenSpec) from the wizard.

Nothing runs without a yes: the plan (exact commands) is shown first, prerequisites are checked, and each
command runs in the terminal with its own output, so the framework's own questions can still be answered.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

SPECKIT_SOURCE = "git+https://github.com/github/spec-kit.git"
OPENSPEC_PACKAGE = "@fission-ai/openspec@latest"


def _version(cmd: list[str]) -> tuple[int, ...] | None:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", out)
    return tuple(int(x) for x in m.groups() if x is not None) if m else None


def _cli_path(name: str, framework: str) -> str | None:
    """Find the framework CLI, also in the installer's bin folder when it is not on PATH yet."""
    found = shutil.which(name)
    if found:
        return found
    try:
        if framework == "speckit" and shutil.which("uv"):
            bindir = subprocess.run(["uv", "tool", "dir", "--bin"], capture_output=True, text=True, timeout=20).stdout.strip()
        elif framework == "openspec" and shutil.which("npm"):
            prefix = subprocess.run(["npm", "prefix", "-g"], capture_output=True, text=True, timeout=20).stdout.strip()
            bindir = prefix if os.name == "nt" else str(Path(prefix) / "bin")
        else:
            return None
    except (OSError, subprocess.SubprocessError):
        return None
    for candidate in (name, f"{name}.cmd", f"{name}.exe"):
        p = Path(bindir) / candidate
        if p.exists():
            return str(p)
    return None


def _help(cli: str, *args: str) -> str:
    try:
        r = subprocess.run([cli, *args, "--help"], capture_output=True, text=True, timeout=30)
        return r.stdout + r.stderr
    except (OSError, subprocess.SubprocessError):
        return ""


INIT_TIMEOUT = 300
_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def _clean(text: str) -> list[str]:
    return [l.rstrip() for l in _ANSI.sub("", text).splitlines() if l.strip()]


VERSION_FILE = ".agentkit/framework-version.json"   # committed: which framework version set the project up
_VER = re.compile(r"(\d+)\.(\d+)\.(\d+)\S*")


def cli_version(framework: str) -> str | None:
    """Version of the framework CLI installed on this machine."""
    cli = _cli_path("specify" if framework == "speckit" else "openspec", framework)
    if not cli:
        return None
    try:
        out = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    m = _VER.search(out.stdout + out.stderr)
    return m.group(0) if m else None


def project_version(project: Path, framework: str) -> str | None:
    """Version that set the project up: recorded by agentkit, or by Spec Kit itself."""
    try:
        v = json.loads((project / VERSION_FILE).read_text(encoding="utf-8")).get(framework)
        if v:
            return v
    except (OSError, ValueError):
        pass
    if framework == "speckit":
        try:
            return json.loads((project / ".specify" / "init-options.json").read_text(encoding="utf-8")).get("speckit_version")
        except (OSError, ValueError):
            return None
    return None


def record_version(project: Path, framework: str, version: str | None) -> None:
    if not version:
        return
    f = project / VERSION_FILE
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data[framework] = version
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def pinned_install(framework: str, version: str) -> str:
    if framework == "speckit":
        return f"uv tool install --force specify-cli --from {SPECKIT_SOURCE}@v{version}"
    return f"npm install -g @fission-ai/openspec@{version}"


def compare_versions(project: Path, framework: str) -> tuple[str, str]:
    """('ok'|'warn'|'unknown'|'missing', message). Only a different major version is a warning."""
    mine, theirs = cli_version(framework), project_version(project, framework)
    if not mine:
        return "missing", "not installed on this machine"
    if not theirs:
        return "unknown", f"{mine} installed (the project doesn't record which version set it up)"
    if mine.split(".")[0] != theirs.split(".")[0]:
        return "warn", (f"{mine} installed, but the project was set up with {theirs} (different major version) — "
                        f"to match: {pinned_install(framework, theirs)}")
    return "ok", f"{mine} installed — matches the project ({theirs})"


def adapt_init(framework: str, init: list[str], cli: str) -> list[str]:
    """Match the init flags to the installed version, so it runs without stopping on questions we already answered."""
    text = _help(cli, "init")
    out = list(init)
    if framework == "speckit":
        if "--integration" in out and "--integration" not in text and "--ai" in text:
            out[out.index("--integration")] = "--ai"          # older Spec Kit releases
        if "--script" in out and "--script" not in text:
            i = out.index("--script"); del out[i:i + 2]
        if "--force" in text and "--force" not in out:
            out.append("--force")     # agentkit files already live here; skip the "folder not empty" question
        if "--ignore-agent-tools" in text:
            out.append("--ignore-agent-tools")   # don't fail when the claude/codex CLI isn't installed on this machine
    if framework == "openspec":
        if "--scope" in text and "--scope" not in out:
            out += ["--scope", "project"]                      # OpenSpec 2.x: keep its skills in this project
        if "--no-copilot-cloud" in text:
            out += ["--no-copilot-cloud"]
    return out


def plan(framework: str, targets: dict) -> dict:
    """What would run. Returns {name, problems, install, init, cli} — problems block the setup."""
    problems: list[str] = []
    claude, codex = bool(targets.get("claude_code")), bool(targets.get("codex"))
    if framework == "speckit":
        cli = _cli_path("specify", "speckit")
        install = None
        if not cli:
            if not shutil.which("uv"):
                problems.append("`uv` is needed to install Spec Kit — install it first: https://docs.astral.sh/uv/ "
                                "(macOS: `brew install uv`)")
            install = ["uv", "tool", "install", "specify-cli", "--from", SPECKIT_SOURCE]
        init = ["specify", "init", "--here"]
        # one integration: Spec Kit asks interactively when none is given
        if claude:
            init += ["--integration", "claude"]
        elif codex:
            init += ["--integration", "codex"]
        init += ["--script", "ps" if os.name == "nt" else "sh"]
        return {"name": "GitHub Spec Kit", "problems": problems, "install": install, "init": init, "cli": "specify"}

    if framework == "openspec":
        cli = _cli_path("openspec", "openspec")
        install = None
        if not cli:
            node = _version(["node", "--version"]) if shutil.which("node") else None
            if node is None:
                problems.append("Node.js 20.19+ is needed for OpenSpec — install it first (e.g. via nvm or brew install node)")
            elif node[:2] < (20, 19):
                problems.append(f"Node.js {'.'.join(map(str, node))} is too old for OpenSpec — it needs 20.19 or newer")
            if not shutil.which("npm"):
                problems.append("`npm` is needed to install OpenSpec")
            install = ["npm", "install", "-g", OPENSPEC_PACKAGE]
        tools = [t for t, on in (("claude", claude), ("codex", codex),
                                 ("openclaw", bool(targets.get("openclaw")))) if on]
        # always pass --tools: without it OpenSpec stops to ask
        init = ["openspec", "init", "--tools", ",".join(tools) if tools else "none"]
        return {"name": "OpenSpec", "problems": problems, "install": install, "init": init, "cli": "openspec"}

    return {"name": framework, "problems": [f"no automatic setup for '{framework}'"], "install": None, "init": None, "cli": framework}


def describe(p: dict) -> list[str]:
    lines = []
    if p["install"]:
        lines.append("$ " + " ".join(p["install"]))
    if p["init"]:
        lines.append("$ " + " ".join(p["init"]))
    return lines


def run(p: dict, project: Path, framework: str, detect_dir: str) -> tuple[bool, str]:
    """Run install (if needed) and init in the project folder, with the terminal attached. Returns (ok, message)."""
    env = dict(os.environ, OPENSPEC_NO_ANIMATION="1")
    if p["install"]:
        print(f"\n$ {' '.join(p['install'])}")
        try:
            rc = subprocess.run(p["install"], cwd=project, env=env).returncode
        except OSError as e:
            return False, f"could not start the installer: {e}"
        if rc != 0:
            hint = (" — on macOS/Linux a global npm install may need a user-level Node (nvm) or "
                    "`npm config set prefix ~/.npm-global`; agentkit never uses sudo") if framework == "openspec" else ""
            return False, f"install failed (exit code {rc}){hint}"
    cli = _cli_path(p["cli"], framework)
    if not cli:
        then = ' '.join(p['init']) if p["init"] else "agentkit doctor"
        return False, (f"`{p['cli']}` was installed but is not on your PATH yet — open a new terminal "
                       f"(or add the installer's bin folder to PATH), then run: {then}")
    if not p["init"]:
        return True, f"{p['name']} CLI installed ({cli_version(framework) or 'version unknown'})"
    init = adapt_init(framework, [cli] + p["init"][1:], cli)
    shown = [p["cli"]] + init[1:]
    print(f"\n$ {' '.join(shown)}")
    # init gets every answer as flags, so it runs without a terminal: some versions draw an
    # interactive screen when they see one and wait forever. Output is shown afterwards.
    try:
        r = subprocess.run(init, cwd=project, env=dict(env, CI="1"), stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=INIT_TIMEOUT)
    except OSError as e:
        return False, f"could not start `{p['cli']}`: {e}"
    except subprocess.TimeoutExpired:
        return False, (f"`{' '.join(shown)}` did not finish in {INIT_TIMEOUT}s — it may be waiting for input; "
                       f"run it yourself in this folder")
    for line in _clean(r.stdout + r.stderr)[-15:]:
        print(f"    {line}")
    if r.returncode != 0:
        return False, f"`{' '.join(shown)}` failed (exit code {r.returncode})"
    if not (project / detect_dir).is_dir():
        return False, f"init finished but `{detect_dir}/` was not created — check the output above"
    return True, f"{p['name']} is set up ({detect_dir}/ created)"


def offer(asker, project: Path, framework: str, fw_meta: dict, targets: dict, verbose: bool = False) -> None:
    """The wizard step: explain, check prerequisites, ask once, run, report.

    Project folder missing → install (if needed) + init.  Folder already in git (someone else set the project up)
    → install the CLI on this machine only, never init: init would overwrite the team's committed files."""
    if (project / fw_meta["detect"]).is_dir():
        joined(asker, project, framework, fw_meta, targets, verbose)
        return
    p = plan(framework, targets)
    print(f"\n— {p['name']} setup —")
    if p["problems"]:
        for msg in p["problems"]:
            print(f"  ✗ {msg}")
        print(f"  skipped — after fixing that, run `agentkit setup` (or: {fw_meta['init_cmd'].split('   ')[0]})")
        return
    print(f"  {p['name']} is not set up in this project yet. This would run:")
    for line in describe(p):
        print(f"    {line}")
    if p["install"]:
        print(f"  (the install is global for your user, not just this project)")
    if not asker.yes(f"Install and initialise {p['name']} now?", True):
        print(f"  ok — run `agentkit setup` later, or the commands above yourself")
        return
    ok, msg = run(p, project, framework, fw_meta["detect"])
    print(("  ✓ " if ok else "  ✗ ") + msg)
    if ok:
        record_version(project, framework, cli_version(framework))
    if ok and framework == "speckit":
        print("  next: write the project rules with /speckit.constitution (Claude Code skills: /speckit-constitution) "
              "(agentkit doctor checks for .specify/memory/constitution.md)")
    if ok and framework == "openspec":
        print("  next: describe the project in openspec/config.yaml (context and rules)")


def joined(asker, project: Path, framework: str, fw_meta: dict, targets: dict, verbose: bool) -> None:
    """The project is already set up (its folder came from git); make sure this machine has the CLI."""
    p = plan(framework, targets)
    if not p["install"]:                      # CLI present
        status, msg = compare_versions(project, framework)
        if verbose or status == "warn":
            print(f"\n— {p['name']} —")
            print(f"  ✓ project is set up ({fw_meta['detect']}/)")
            print(("  ! " if status == "warn" else "  ✓ ") + f"`{p['cli']}` {msg}")
        return
    print(f"\n— {p['name']} —")
    print(f"  ✓ project is set up ({fw_meta['detect']}/ is in git)")
    print(f"  ✗ the `{p['cli']}` program is not installed on this machine")
    if p["problems"]:
        for msg in p["problems"]:
            print(f"  ✗ {msg}")
        print("  skipped — after fixing that, run `agentkit setup`")
        return
    theirs = project_version(project, framework)
    p = dict(p, init=None)
    print("  This would run:")
    for line in describe(p):
        print(f"    {line}")
    if theirs:
        print(f"  (the project was set up with {theirs}; this installs the latest — agentkit warns if the major version differs)")
    print("  (the install is global for your user; the project's files are not touched)")
    if not asker.yes("Install it now?", True):
        print("  ok — run `agentkit setup` later, or the command above yourself")
        return
    ok, msg = run(p, project, framework, fw_meta["detect"])
    print(("  ✓ " if ok else "  ✗ ") + msg)
    if ok:
        status, vmsg = compare_versions(project, framework)
        if status in ("ok", "warn"):
            print(("  ! " if status == "warn" else "  ✓ ") + vmsg)
