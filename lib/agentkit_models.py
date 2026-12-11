"""Model choices per runtime. The runtime owns its model list: the kit only offers models that runtime can use.

- claude-code: Claude Code's model aliases (always valid for the signed-in plan) + inherit.
- openclaw:    OpenClaw's default (gateway primary + fallbacks) + the models in *your* OpenClaw config.
- codex:       Codex's configured default + other.
- other ACP harness ids: the harness default + other.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tomllib
from pathlib import Path

OTHER = "__other__"
INHERIT = ""            # stored as model = "" → the runtime's own default

CLAUDE_ALIASES = {
    "opus": "strongest reasoning, slower, highest cost",
    "sonnet": "strong coding, balanced speed and cost",
    "haiku": "fastest and cheapest, for simple or mechanical work",
    "inherit": "use the model of the Claude Code session",
}
# role → recommended Claude Code alias
CLAUDE_RECOMMENDED = {"orchestrator": "opus", "product_owner": "opus", "backend": "sonnet",
                      "frontend": "sonnet", "qa": "sonnet", "jira": "haiku"}
ROLE_WHY = {"orchestrator": "orchestration and planning", "product_owner": "spec quality",
            "backend": "developers", "frontend": "developers", "qa": "testing", "jira": "mechanical Jira work"}

_MODEL_ID = re.compile(r"\b([a-z0-9][a-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9._:-]*)\b")


# ------------------------------------------------------------------ OpenClaw discovery
def openclaw_config_path() -> Path:
    env = os.environ.get("OPENCLAW_CONFIG_PATH")
    if env:
        return Path(env).expanduser()
    state = os.environ.get("OPENCLAW_STATE_DIR")
    return (Path(state).expanduser() if state else Path.home() / ".openclaw") / "openclaw.json"


def openclaw_models() -> tuple[list[str], str | None, str]:
    """(models, primary, source). Tries `openclaw models list`, then the config's allowlist keys. Never raises."""
    models: list[str] = []
    primary: str | None = None
    source = ""
    exe = shutil.which("openclaw")
    if exe:
        try:
            r = subprocess.run([exe, "models", "list"], capture_output=True, text=True, timeout=15)
            if r.returncode == 0:
                for line in r.stdout.splitlines():
                    m = _MODEL_ID.search(line)
                    if m and m.group(1) not in models:
                        models.append(m.group(1))
                        if re.search(r"\b(default|primary)\b", line, re.I) and primary is None:
                            primary = m.group(1)
                if models:
                    source = "`openclaw models list`"
        except (OSError, subprocess.SubprocessError):
            pass
    cfg = openclaw_config_path()
    if cfg.exists():
        try:
            text = cfg.read_text(encoding="utf-8", errors="replace")
            # JSON5 is not parseable with the stdlib: read object keys that look like provider/model ids
            for m in re.finditer(r'["\']?([a-z0-9][a-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9._:-]*)["\']?\s*:', text):
                if m.group(1) not in models:
                    models.append(m.group(1))
            pm = re.search(r'primary["\']?\s*:\s*["\']([^"\']+)["\']', text)
            if pm and primary is None:
                primary = pm.group(1)
                if primary not in models:
                    models.insert(0, primary)
            if models and not source:
                source = str(cfg)
        except OSError:
            pass
    return models, primary, source


# ------------------------------------------------------------------ Codex discovery
def codex_default_model() -> str | None:
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()
    f = home / "config.toml"
    if f.exists():
        try:
            return tomllib.loads(f.read_text(encoding="utf-8")).get("model")
        except (OSError, tomllib.TOMLDecodeError):
            return None
    return None


# ------------------------------------------------------------------ options for the wizard
def options_for(runtime: str, role: str) -> tuple[list[tuple[str, str]], str, str]:
    """(options [(value, label)], preselected value, note) for the model question."""
    why = ROLE_WHY.get(role, role)
    if runtime == "claude-code":
        rec = CLAUDE_RECOMMENDED.get(role, "sonnet")
        opts = []
        for alias, desc in CLAUDE_ALIASES.items():
            label = f"{alias:<8} — {desc}" + (f"  (recommended for {why})" if alias == rec else "")
            opts.append((alias, label))
        opts.append((OTHER, "other    — type a full Claude model id"))
        return opts, rec, ""
    if runtime == "openclaw":
        models, primary, source = openclaw_models()
        default_label = "OpenClaw's default  (your gateway's primary + fallbacks)"
        if primary:
            default_label = f"OpenClaw's default  (currently {primary}, with your fallbacks)"
        opts = [(INHERIT, default_label)]
        opts += [(m, m) for m in models]
        opts.append((OTHER, "other  — type a provider/model id (must be allowed in your OpenClaw config)"))
        note = (f"models read from {source}" if source else
                "OpenClaw not found on this machine — only its default can be offered; models are checked by `agentkit doctor` later")
        return opts, INHERIT, note
    if runtime == "codex":
        current = codex_default_model()
        label = "Codex's default" + (f"  (currently {current})" if current else "  (its configured model)")
        return [(INHERIT, label), (OTHER, "other  — type a model id Codex supports")], INHERIT, ""
    return [(INHERIT, f"{runtime}'s default model"), (OTHER, "other  — type a model id")], INHERIT, ""


def model_ok(runtime: str, model: str) -> tuple[bool | None, str]:
    """For doctor: (True/False/None=unknown, message)."""
    if not model:
        return True, "runtime default"
    if runtime == "claude-code":
        if model in CLAUDE_ALIASES or model.startswith("claude-"):
            return True, model
        return False, f"'{model}' is not a Claude Code model alias (opus, sonnet, haiku, inherit) or claude-* id"
    if runtime == "openclaw":
        models, _, source = openclaw_models()
        if not source:
            return None, f"'{model}' — OpenClaw config not found here, cannot check"
        if model in models:
            return True, model
        return False, (f"'{model}' is not in your OpenClaw models ({source}) — OpenClaw will refuse it or fall back; "
                       f"add it with `openclaw config set agents.defaults.models ...` or pick another")
    return None, model
