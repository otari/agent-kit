"""OpenClaw integration: reading the user's openclaw.json, telling whether this project's agents are known to it,
and the include-roots check. Standard library only.

The user's config holds tokens and other secrets. Nothing here prints or logs values from it: only agent ids,
include paths, workspace paths and the default agent id ever leave this module in messages."""
from __future__ import annotations

import json
import os
from pathlib import Path

# Readable names in the OpenClaw Control UI (identity.name = "<label> · <project>"); fixed per role (decision D-11).
ROLE_LABEL = {
    "orchestrator": "Orchestrator",
    "product_owner": "Product Owner",
    "backend": "Backend",
    "frontend": "Frontend",
    "qa": "QA",
    "jira": "Jira",
}
ROLE_EMOJI = {
    "orchestrator": "🧭",
    "product_owner": "📋",
    "backend": "🛠",
    "frontend": "🎨",
    "qa": "🔍",
    "jira": "🎫",
}

ENTRIES_NAME = "entries.json"          # include target, strict JSON (decision D-4)
INCLUDE_SUFFIX = "/.agentkit/openclaw/" + ENTRIES_NAME
DEFAULT_CONFIG = "~/.openclaw/openclaw.json"
ROOTS_VAR = "OPENCLAW_INCLUDE_ROOTS"


def config_path(arg: str | os.PathLike | None = None) -> Path:
    """--config, else $OPENCLAW_CONFIG_PATH, else ~/.openclaw/openclaw.json."""
    raw = arg or os.environ.get("OPENCLAW_CONFIG_PATH") or DEFAULT_CONFIG
    return Path(os.path.expanduser(str(raw)))


def _indent_of(text: str) -> int:
    for line in text.splitlines()[1:]:
        stripped = line.lstrip(" ")
        if stripped and len(stripped) < len(line):
            return len(line) - len(stripped)
    return 2


def dump(data: dict, indent: int) -> str:
    return json.dumps(data, indent=indent, ensure_ascii=False) + "\n"


class Config:
    """A loaded openclaw.json. `state` is ok | missing | unreadable; `editable` means rewriting it loses nothing."""

    def __init__(self, path: Path):
        self.path = path
        self.data: dict = {}
        self.indent = 2
        self.text = ""
        self.editable = False
        self.state = "missing"
        if not path.is_file():
            return
        try:
            self.text = path.read_text(encoding="utf-8")
            data = json.loads(self.text)
        except (OSError, UnicodeDecodeError, ValueError):
            self.state = "unreadable"      # JSON5 features (comments, trailing commas) or broken; never echo it
            return
        if not isinstance(data, dict):
            self.state = "unreadable"
            return
        self.data, self.state = data, "ok"
        self.indent = _indent_of(self.text)
        # round-trip check (decision D-6): only rewrite what we can reproduce exactly
        self.editable = dump(data, self.indent).rstrip("\n") == self.text.rstrip("\n")

    # --- the only parts of the config this module looks at ---
    def includes(self) -> list[str]:
        inc = self._entries().get("$include")
        if isinstance(inc, str):
            return [inc]
        if isinstance(inc, list):
            return [i for i in inc if isinstance(i, str)]
        return []

    def _entries(self) -> dict:
        agents = self.data.get("agents")
        entries = agents.get("entries") if isinstance(agents, dict) else None
        return entries if isinstance(entries, dict) else {}

    def inline_entries(self) -> dict:
        return {k: v for k, v in self._entries().items() if k != "$include" and isinstance(v, dict)}

    def default_agent(self) -> str | None:
        agents = self.data.get("agents")
        defaults = agents.get("defaults") if isinstance(agents, dict) else None
        sa = defaults.get("systemAgent") if isinstance(defaults, dict) else None
        return sa.get("agentId") if isinstance(sa, dict) else None


def load(path: Path) -> Config:
    return Config(path)


def _resolve(p: str, base: Path) -> Path:
    q = Path(os.path.expanduser(p))
    if not q.is_absolute():
        q = base / q                      # includes resolve relative to the including file
    try:
        return q.resolve()
    except OSError:
        return q


def _same_ws(a, b) -> bool:
    try:
        return Path(str(a)).resolve() == Path(str(b)).resolve()
    except OSError:
        return str(a) == str(b)


def status(cfg: Config, entries_file: Path, generated: dict) -> tuple[str, str]:
    """Is this project's agent set known to OpenClaw? Returns (status, detail).

    status: no-config | unreadable | linked | merged | missing | stale | partial | not-linked (data-model, D-7).
    "missing" is a stale include whose file no longer exists (detail = the include path).
    `generated` is the entries map sync wrote ({id: entry}); `entries_file` is this project's entries.json."""
    if cfg.state == "missing":
        return "no-config", ""
    if cfg.state == "unreadable":
        return "unreadable", ""
    base = cfg.path.parent
    mine = entries_file.resolve()
    ids = set(generated)
    for inc in cfg.includes():
        if _resolve(inc, base) == mine:
            return "linked", str(cfg.path)
    for inc in cfg.includes():
        if _is_ours(inc, base, mine, ids):
            return ("missing", inc) if not _resolve(inc, base).exists() else ("stale", f"include points to {inc}")
    inline = cfg.inline_entries()
    found = ids & set(inline)
    if not found:
        return "not-linked", ""
    differ = sorted(i for i in found if not _same_ws(inline[i].get("workspace"), generated[i].get("workspace")))
    missing = sorted(ids - found)
    if not differ and not missing:
        return "merged", ""
    what = []
    if differ:
        what.append("different workspace: " + ", ".join(differ))
    if missing:
        what.append("missing: " + ", ".join(missing))
    return ("stale" if differ and not missing else "partial"), "; ".join(what)


def _env_file_value(env_file: Path) -> str | None:
    """Only the OPENCLAW_INCLUDE_ROOTS line is looked at; every other line (API keys) is skipped unread."""
    try:
        with env_file.open(encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if s.startswith("export "):
                    s = s[len("export "):].lstrip()
                if s.startswith(ROOTS_VAR + "="):
                    return s.split("=", 1)[1].strip().strip("'\"")
    except (OSError, UnicodeDecodeError):
        return None
    return None


def include_roots_covered(folder: Path, env_file: Path | None = None) -> bool:
    """True if OPENCLAW_INCLUDE_ROOTS (this process or ~/.openclaw/.env) lets OpenClaw read files in `folder`."""
    env_file = env_file or Path(os.path.expanduser("~/.openclaw/.env"))
    folder = folder.resolve()
    for raw in (os.environ.get(ROOTS_VAR), _env_file_value(env_file)):
        for part in (raw or "").split(os.pathsep):
            part = part.strip()
            if not part:
                continue
            root = Path(os.path.expanduser(part))
            if not root.is_absolute():
                continue
            try:
                folder.relative_to(root.resolve())
                return True
            except ValueError:
                continue
    return False


def roots_line(folder: Path) -> str:
    return f"{ROOTS_VAR}={folder}"


def include_snippet(include_path: Path) -> str:
    """What to add by hand when the config can't be rewritten safely."""
    return ('"agents": {\n  "entries": {\n    "$include": ' + json.dumps(str(include_path)) +
            ",\n    …agents already there stay as they are…\n  }\n}")


def _is_ours(inc: str, base: Path, mine: Path, ids: set) -> bool:
    """An include of this project from an old place: a missing …/.agentkit/openclaw/entries.json, or one listing our ids."""
    target = _resolve(inc, base)
    if target == mine or not str(target).replace(os.sep, "/").endswith(INCLUDE_SUFFIX):
        return False
    if not target.exists():
        return True
    try:
        other = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(other, dict) and bool(ids & set(other))


def plan_link(cfg: Config, include_path: Path, ids: set) -> tuple[dict, list[str]]:
    """New config data with this project's include under agents.entries.$include, and a list of changes to show.

    Only agents.entries.$include changes. Inline agents and other includes stay where they are; a stale include of
    this project (old folder, or a file that no longer exists) is replaced in place (decision D-3)."""
    data = json.loads(json.dumps(cfg.data))          # deep copy; key order kept
    agents = data.setdefault("agents", {})
    entries = agents.setdefault("entries", {})
    old = entries.get("$include")
    olds = [old] if isinstance(old, str) else list(old) if isinstance(old, list) else []
    mine = include_path.resolve()
    changes, new, placed = [], [], False
    for inc in olds:
        if not placed and isinstance(inc, str) and _is_ours(inc, cfg.path.parent, mine, ids):
            new.append(str(include_path))         # only the first one; anything else is left for the person
            placed = True
            changes.append(f"replace {inc} with {include_path}")
        else:
            new.append(inc)
    if not placed:
        new.append(str(include_path))
        changes.append(f'"$include": "{include_path}"' + ("  (added to the existing list)" if olds else ""))
    value = new[0] if len(new) == 1 else new
    if "$include" in entries:
        entries["$include"] = value
    else:                                             # put the include first, inline agents after it
        rest = dict(entries)
        entries.clear()
        entries["$include"] = value
        entries.update(rest)
    return data, changes


def set_default_agent(cfg_data: dict, agent_id: str) -> dict:
    data = json.loads(json.dumps(cfg_data))
    defaults = data.setdefault("agents", {}).setdefault("defaults", {})
    sa = defaults.get("systemAgent")
    if not isinstance(sa, dict):
        sa = defaults["systemAgent"] = {}
    sa["agentId"] = agent_id
    return data


def backup(cfg: Config) -> Path:
    bak = cfg.path.with_name(cfg.path.name + ".bak")
    import shutil
    shutil.copy2(cfg.path, bak)                       # exact bytes, same permissions
    return bak


def write(cfg: Config, data: dict) -> None:
    """Write via a temp file in the same folder, keeping the indent and the file's permissions."""
    tmp = cfg.path.with_name(cfg.path.name + ".agentkit-tmp")
    tmp.write_text(dump(data, cfg.indent), encoding="utf-8")
    try:
        os.chmod(tmp, cfg.path.stat().st_mode & 0o777)
    except OSError:
        pass
    os.replace(tmp, cfg.path)


def restore(cfg: Config, bak: Path) -> None:
    import shutil
    shutil.copy2(bak, cfg.path)


def validate_with_openclaw(path: Path):
    """Run OpenClaw's read-only config check if it is installed. None = not installed; else (ok, [issue lines])."""
    import shutil
    import subprocess
    exe = shutil.which("openclaw")
    if not exe:
        return None
    print("running: openclaw config validate --json")
    env = dict(os.environ, OPENCLAW_CONFIG_PATH=str(path))
    try:
        r = subprocess.run([exe, "config", "validate", "--json"], capture_output=True, text=True, env=env, timeout=120)
        out = json.loads(r.stdout or "{}")
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        return False, [f"couldn't run the check: {e}"]
    if out.get("valid") is True:
        return True, []
    issues = [f"{i.get('path', '?')}: {i.get('message', '')}" for i in out.get("issues", []) if isinstance(i, dict)]
    return False, issues or [str(out.get("error") or "invalid config")]
