"""Interactive `agentkit init`: detect the project's stack, ask a few questions, write agentkit.toml."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

RUNTIMES = ["openclaw", "claude-code", "codex"]
GATES = ["spec", "plan", "tasks", "implement", "qa", "acceptance", "release"]


# ------------------------------------------------------------------ detection
def _read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _git(project: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(project), *args], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""
    except FileNotFoundError:
        return ""


def _major(constraint: str) -> str:
    """'^12.0' -> '12', 'v11.3.1' -> '11', '>=20' -> '20', '' -> ''."""
    m = re.search(r"(\d+)", str(constraint or ""))
    return m.group(1) if m else ""


def _first_existing(project: Path, *paths: str) -> str:
    for p in paths:
        if (project / p).exists():
            return p
    return ""


def source_dir(project: Path, stack: str, role: str = "frontend") -> str:
    """Where a stack keeps its source code, by the framework's own convention."""
    s = stack.lower()
    if "nuxt" in s:
        for name in ("nuxt.config.ts", "nuxt.config.js", "nuxt.config.mjs"):
            m = re.search(r"srcDir\s*:\s*['\"]([^'\"]+)['\"]", (project / name).read_text(encoding="utf-8", errors="ignore")) \
                if (project / name).exists() else None
            if m:
                return m.group(1).strip("./") or "."
        if (project / "app").is_dir() and any((project / "app" / x).exists() for x in ("app.vue", "pages", "components")):
            return "app"                      # Nuxt 4 layout
        return "."                            # Nuxt 3: code at the project root
    if "next" in s:
        return _first_existing(project, "src", "app", "pages") or "."
    if "laravel" in s:
        return "app" if role == "backend" else (_first_existing(project, "resources/js") or "resources/js")
    return _first_existing(project, "resources/js", "frontend", "web", "client", "src", "app") or "."


def detect(project: Path) -> dict:
    """Best-effort guesses used as defaults. Never fails."""
    d = {
        "name": project.resolve().name,
        "release_branch": "pre-production",
        "backend": {"enabled": False, "stack": "", "path": "", "version": ""},
        "frontend": {"enabled": False, "stack": "", "path": "", "version": ""},
        "qa_tests_path": "tests",
        "commands": {k: "" for k in ("test", "lint", "static_analysis", "frontend_test", "frontend_lint", "build", "e2e")},
        "found": [],
    }
    c = d["commands"]

    # release branch: prefer pre-production, then main/master
    branches = _git(project, "branch", "-a", "--format=%(refname:short)").splitlines()
    names = {b.replace("origin/", "") for b in branches}
    for candidate in ("pre-production", "preprod", "main", "master"):
        if candidate in names:
            d["release_branch"] = candidate
            d["release_branch_detected"] = True
            break

    # backend: PHP / Laravel
    composer = project / "composer.json"
    if composer.exists():
        cj = _read_json(composer)
        deps = {**cj.get("require", {}), **cj.get("require-dev", {})}
        laravel = "laravel/framework" in deps
        b = d["backend"]
        b.update(enabled=True, stack="Laravel (PHP)" if laravel else "PHP",
                 path="app" if laravel else (_first_existing(project, "src", "app") or "src"))
        lock = _read_json(project / "composer.lock")
        locked = {x.get("name"): x.get("version", "") for x in lock.get("packages", [])} if lock else {}
        b["version"] = _major(locked.get("laravel/framework") or deps.get("laravel/framework", "")) if laravel \
            else _major(deps.get("php", ""))
        c["test"] = "php artisan test" if laravel else "vendor/bin/phpunit"
        if "laravel/pint" in deps:
            c["lint"] = "vendor/bin/pint --test"
        elif "friendsofphp/php-cs-fixer" in deps:
            c["lint"] = "vendor/bin/php-cs-fixer fix --dry-run"
        if "phpstan/phpstan" in deps or "larastan/larastan" in deps or "nunomaduro/larastan" in deps:
            c["static_analysis"] = "vendor/bin/phpstan analyse"
        d["found"].append(b["stack"])

    # backend: Go
    elif (project / "go.mod").exists():
        b = d["backend"]
        gomod = (project / "go.mod").read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^go\s+(\d+\.\d+)", gomod, re.M)
        router = next((n for k, n in [("github.com/go-chi/chi", "chi"), ("github.com/gin-gonic/gin", "Gin"),
                                      ("github.com/labstack/echo", "Echo"), ("github.com/gofiber/fiber", "Fiber")] if k in gomod), "")
        b.update(enabled=True, stack="Go" + (f" ({router})" if router else ""),
                 path=_first_existing(project, "internal", "pkg", "cmd") or ".", version=m.group(1) if m else "")
        c.update(test="go test ./...", static_analysis="go vet ./...", build="go build ./...")
        if (project / ".golangci.yml").exists() or (project / ".golangci.yaml").exists():
            c["lint"] = "golangci-lint run"
        d["found"].append(b["stack"])

    # frontend / node
    pkg = project / "package.json"
    if pkg.exists():
        pj = _read_json(pkg)
        deps = {**pj.get("dependencies", {}), **pj.get("devDependencies", {})}
        scripts = pj.get("scripts", {})
        pm = ("pnpm" if (project / "pnpm-lock.yaml").exists() else
              "yarn" if (project / "yarn.lock").exists() else
              "bun" if (project / "bun.lockb").exists() or (project / "bun.lock").exists() else "npm")
        run = (lambda s: f"{pm} run {s}") if pm == "npm" else (lambda s: f"{pm} {s}")
        fw_key, fw = next(((k, n) for k, n in [("next", "Next.js"), ("nuxt", "Nuxt"), ("@sveltejs/kit", "SvelteKit"),
                                                ("@angular/core", "Angular"), ("svelte", "Svelte"), ("vue", "Vue"),
                                                ("react", "React")] if k in deps), ("", ""))
        if "typescript" in deps and fw:
            fw += " / TypeScript"
        backend_node = any(k in deps for k in ("express", "@nestjs/core", "fastify", "koa", "hono"))
        if fw:
            f = d["frontend"]
            f.update(enabled=True, stack=fw, version=_major(deps.get(fw_key, "")),
                     path=source_dir(project, fw))
            c["frontend_test"] = run("test") if "test" in scripts else ""
            c["frontend_lint"] = run("lint") if "lint" in scripts else ""
            c["build"] = c["build"] or (run("build") if "build" in scripts else "")
            d["found"].append(fw)
        if backend_node and not d["backend"]["enabled"]:
            b = d["backend"]
            b.update(enabled=True, stack="Node.js" + (" / TypeScript" if "typescript" in deps else ""),
                     path=_first_existing(project, "src", "server", "api") or "src",
                     version=_major(pj.get("engines", {}).get("node", "")))
            c["test"] = run("test") if "test" in scripts else ""
            c["lint"] = c["lint"] or (run("lint") if "lint" in scripts else "")
            d["found"].append(b["stack"])
        if "@playwright/test" in deps or list(project.glob("playwright.config.*")):
            c["e2e"] = "npx playwright test"
            d["qa_tests_detected"] = True
            d["qa_tests_path"] = _first_existing(project, "tests/e2e", "e2e", "tests") or "tests/e2e"
        elif "cypress" in deps:
            c["e2e"] = "npx cypress run"
            d["qa_tests_detected"] = True
            d["qa_tests_path"] = _first_existing(project, "cypress", "tests/e2e") or "cypress"

    if d["backend"]["enabled"] and not d["frontend"]["enabled"]:
        d["frontend"]["path"] = ""
    return d


# ------------------------------------------------------------------ prompting
_readline_ready = False


def ask(prompt: str) -> str:
    """input() that never returns broken text.

    Without line editing, a terminal's Backspace can delete only half of a multi-byte
    character (Georgian letters, dashes, accents…); Python then receives invalid UTF-8,
    which later crashes when the answer is written to a file. Loading readline gives
    proper character-aware editing (and arrow keys); as a safety net, an answer that
    still contains invalid bytes is rejected and the question is asked again.
    """
    global _readline_ready
    if not _readline_ready:
        _readline_ready = True
        try:
            import readline  # noqa: F401  (enables line editing for input())
        except ImportError:
            pass
    while True:
        raw = input(prompt)
        try:
            raw.encode("utf-8")
            return raw
        except UnicodeEncodeError:
            cleaned = raw.encode("utf-8", "surrogateescape").decode("utf-8", "ignore")
            print(f"  that answer contained an unreadable character (often a half-deleted letter); "
                  f"readable part: {cleaned!r} — please type it again")


class Asker:
    def __init__(self, interactive: bool):
        self.interactive = interactive
        # arrow-key radio lists and Yes/No toggles when the terminal supports them; numbered prompts otherwise
        import agentkit_tui
        self.tui = agentkit_tui if interactive and agentkit_tui.supported() else None

    def text(self, question: str, default: str = "", allow_empty: bool = True, no_spaces: bool = False) -> str:
        if not self.interactive:
            return default
        hint = f" [{default}]" if default else ""
        while True:
            ans = ask(f"? {question}{hint}: ").strip()
            if ans == "-":            # explicit "clear this value"
                return ""
            if ans and no_spaces and any(ch.isspace() for ch in ans):
                print("  no spaces allowed here (branch names and folder paths)")
                continue
            if ans:
                return ans
            if default or allow_empty:
                return default
            print("  a value is required")

    def secret(self, question: str) -> str:
        """Hidden input (tokens). Never echoed, never stored."""
        if not self.interactive:
            return ""
        import getpass
        try:
            return getpass.getpass(f"? {question}: ").strip()
        except (EOFError, KeyboardInterrupt):
            raise
        except Exception:
            return ask(f"? {question}: ").strip()

    def yes(self, question: str, default: bool = True) -> bool:
        if not self.interactive:
            return default
        if self.tui:
            return self.tui.confirm(question, default)
        hint = "Y/n" if default else "y/N"
        while True:
            ans = ask(f"? {question} ({hint}): ").strip().lower()
            if not ans:
                return default
            if ans in ("y", "yes"):
                return True
            if ans in ("n", "no"):
                return False

    def choice(self, question: str, options: list[str], default: str) -> str:
        if not self.interactive:
            return default
        if self.tui:
            picked = self.tui.select(question, [(o, o) for o in options] + [("__other__", "other (type a name, e.g. an ACP harness id)")],
                                     default)
            return self.text("  runtime name", allow_empty=False, no_spaces=True) if picked == "__other__" else picked
        print(f"? {question}")
        for i, opt in enumerate(options, 1):
            mark = "  (default)" if opt == default else ""
            print(f"    {i}) {opt}{mark}")
        print(f"    {len(options) + 1}) other (type a name, e.g. an ACP harness id)")
        while True:
            ans = ask("  choose: ").strip()
            if not ans:
                return default
            if ans.isdigit() and 1 <= int(ans) <= len(options):
                return options[int(ans) - 1]
            if ans.isdigit() and int(ans) == len(options) + 1:
                return self.text("runtime name", allow_empty=False)
            if ans in options or not ans.isdigit():
                return ans

    def pick(self, question: str, options: list[tuple[str, str]], default: str) -> str:
        """Choose one of a fixed set of options (no free text)."""
        if not self.interactive:
            return default
        if self.tui:
            return self.tui.select(question, options, default)
        print(f"? {question}")
        for i, (value, label) in enumerate(options, 1):
            mark = "  (default)" if value == default else ""
            print(f"    {i}) {label}{mark}")
        while True:
            ans = ask("  choose: ").strip()
            if not ans:
                return default
            if ans.isdigit() and 1 <= int(ans) <= len(options):
                return options[int(ans) - 1][0]
            for value, _ in options:
                if ans == value:
                    return value
            print(f"  enter a number from 1 to {len(options)}")

    def model(self, runtime: str, role: str, label: str) -> str:
        """Model question for an agent: options come from its runtime, the role's recommendation is preselected."""
        from agentkit_models import OTHER, options_for
        opts, default, note = options_for(runtime, role)
        if not self.interactive:
            return default
        if note:
            print(f"  {note}")
        names = {"claude-code": "Claude Code", "openclaw": "OpenClaw", "codex": "Codex"}
        value = self.pick(f"Model for the {label} ({names.get(runtime, runtime)})", opts, default)
        if value == OTHER:
            value = self.text("  model id", allow_empty=False, no_spaces=True)
        return value

    def known(self, label: str, value: str, how: str = "detected") -> str:
        """A value accepted without asking; shown so the user can see what was used."""
        if self.interactive:
            print(f"  ✓ {label}: {value or '(empty)'}  ({how})")
        return value

    def section(self, title: str) -> None:
        if self.interactive:
            print(f"\n— {title} —")


# ------------------------------------------------------------------ toml writing
def _s(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(_s(x) for x in v) + "]"
    return json.dumps(str(v), ensure_ascii=False)   # JSON string escapes are valid TOML basic strings


KEY_NOTES = {"feature_numbering": "   # Spec Kit feature ids: timestamp | jira-key | sequential (sequential can clash in parallel work)"}


def to_toml(cfg: dict, kit_version: str) -> str:
    out = ["# agent-kit project configuration — generated by `agentkit init`",
           "# Edit freely, then run `agentkit sync`. Full reference: <kit>/templates/agentkit.toml",
           "", f"kit_version = {_s(kit_version)}"]
    comments = {
        "targets": "# which runtime files `agentkit sync` generates",
        "roles.orchestrator": "# runtime: openclaw | claude-code | codex | ACP harness id.  model: empty = the runtime's default; claude-code: opus | sonnet | haiku | inherit; openclaw: a provider/model from your OpenClaw config",
        "commands": "# empty = not available in this project",
        "gates": "# gates that need a recorded human approval; when an agent asks a person (needs_input): one reminder after answer_reminder_hours, blocked after answer_timeout_hours",
        "repos.coordination": "# multi-repo: where specs/state live (path is relative to this folder)",
        "contract": "# multi-repo: API contract between backend and frontend; drives the api-ready gate",
        "jira": "# Jira agent: the only agent that talks to Jira (setup guide: <kit>/adapters/jira/README.md)",
        "jira.statuses": "# feature status per phase; spec_approved, plan_approved and released are set by people only",
        "roles.jira": "# runtime for the Jira agent (it needs Jira access there: Atlassian MCP, REST API or acli)",
    }
    for section, values in cfg.items():
        plain = {k: v for k, v in values.items() if not isinstance(v, dict)}
        tables = {k: v for k, v in values.items() if isinstance(v, dict)}
        if plain:
            out.append("")
            if section in comments:
                out.append(comments[section])
            out.append(f"[{section}]")
            out += [f"{k} = {_s(v)}" + KEY_NOTES.get(k, "") for k, v in plain.items()]
        for sub, subvals in tables.items():
            key = f"{section}.{sub}"
            out.append("")
            if key in comments:
                out.append(comments[key])
            out.append(f"[{key}]")
            out += [f"{k} = {_s(v)}" for k, v in subvals.items()]
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ main flow
CONTRACT_CANDIDATES = ["docs/openapi.yaml", "docs/openapi.yml", "openapi.yaml", "openapi.yml", "api/openapi.yaml",
                       "docs/api/openapi.yaml", "storage/api-docs/api-docs.json", "openapi.json"]


def _guess_sibling(project: Path, words: tuple[str, ...]) -> str:
    """Find a sibling folder that looks like the backend/frontend repo, e.g. ../rune-backend."""
    parent = project.resolve().parent
    try:
        for entry in sorted(parent.iterdir()):
            if entry.is_dir() and entry.resolve() != project.resolve() and any(w in entry.name.lower() for w in words):
                return f"../{entry.name}"
    except OSError:
        pass
    return ""


def _remote(path: Path) -> str:
    return _git(path, "remote", "get-url", "origin")


def _ask_repo(a: "Asker", label: str, project: Path, words: tuple[str, ...], ask_all: bool) -> dict:
    guess = _guess_sibling(project, words)
    while True:
        rel = a.text(f"Path to the {label} repo (local checkout, relative to this folder)", guess, allow_empty=False, no_spaces=True)
        path = (project / rel).resolve()
        if path.is_dir() or not a.interactive:
            break
        if a.yes(f"  {path} does not exist. Use it anyway (clone it there later)?", False):
            break
    name = path.name
    url = _remote(path) if path.is_dir() else ""
    if url and not ask_all:
        a.known(f"{label} remote", url)
    else:
        url = a.text(f"  {label} git remote URL (optional)", url)
    return {"name": name, "path": rel, "url": url}


def _role_block(a: "Asker", role: str, label: str, det: dict, ask_all: bool, *, always_on: bool, default_on: bool,
                anything_detected: bool = True) -> dict:
    """Detection decides whether the agent exists:
    stack detected → agent on (no question); not detected while another stack was → agent off (no question);
    nothing detected at all → ask. --ask-all asks every time, with detection as the default."""
    detected = bool(det["enabled"])
    use_detected = detected and not ask_all
    if ask_all:
        on = True if always_on else a.yes(f"Does this project have a {label.lower()}?", detected or default_on)
    elif detected:
        a.known(f"{label} agent", f"on — {det['stack']} detected in {det['path']}")
        on = True
    elif always_on:                       # multi-repo: the repo exists, its stack is asked below
        on = True
    elif anything_detected:
        if a.interactive:
            print(f"  ✗ {label} agent: off — no {label.lower()} stack detected  (use --ask-all to add one)")
        on = False
    elif not a.interactive:               # --yes on an empty repo: nothing to base a decision on
        on = False
    else:
        on = a.yes(f"No stack detected yet. Will this project have a {label.lower()}?", default_on)
    cfg = {"enabled": on}
    if on:
        runtime = a.choice(f"Runtime for the {label} developer", RUNTIMES, "claude-code")
        model = a.model(runtime, role, f"{label} developer")
        if use_detected:
            stack, path, version = det["stack"], det["path"], det.get("version", "")
            if version:
                a.known(f"{label} framework version", version)
        else:
            guess = det["stack"] or (("Laravel (PHP)" if role == "backend" else "Vue / TypeScript") if a.interactive else "")
            examples = "Laravel, Go, Node.js" if role == "backend" else "Nuxt, Next.js, React, Vue, Angular, SvelteKit"
            stack = a.text(f"  {label} stack (e.g. {examples})",
                           guess, allow_empty=not a.interactive)
            path = a.text(f"  {label} code folder" + (" (inside its repo)" if always_on else ""),
                          det["path"] or ("app" if role == "backend" else "resources/js"), allow_empty=False, no_spaces=True)
            version = a.text(f"  {label} framework major version (optional, e.g. 12)", det.get("version", "")) if ask_all else det.get("version", "")
        cfg.update(runtime=runtime, model=model, stack=stack, path=path, framework_version=version, extra_rules=[])
    return cfg


def run_init(project: Path, kit_version: str, *, name: str | None, interactive: bool, ask_all: bool = False) -> str:
    a = Asker(interactive)
    if interactive:
        print("agent-kit init — press Enter to accept the [default], type '-' to leave a value empty.")

    # 1. layout first: everything else depends on it
    a.section("Repository layout")
    layout = a.pick("How is this project organised?", [
        ("single-repo", "single repo: backend and/or frontend live in this repository"),
        ("multi-repo", "multi repo: backend and frontend are separate repositories"),
    ], "single-repo")
    multi = layout == "multi-repo"

    repos: dict = {}
    if multi:
        home = a.pick("Where do specs, plans and state.json live?", [
            ("coordination", "this repo is a dedicated coordination repo (only specs, no app code)"),
            ("backend", "this repo is the backend repo, and it also holds the specs"),
        ], "coordination")
        repos["coordination"] = {"name": project.resolve().name, "path": ".", "url": _remote(project)}
        if home == "backend":
            repos["backend"] = dict(repos["coordination"])
            a.known("Backend repo", f"{project.resolve().name} (this repo)")
        else:
            repos["backend"] = _ask_repo(a, "backend", project, ("back", "api", "server"), ask_all)
        repos["frontend"] = _ask_repo(a, "frontend", project, ("front", "web", "client", "ui", "app"), ask_all)
        be_root = (project / repos["backend"]["path"]).resolve()
        fe_root = (project / repos["frontend"]["path"]).resolve()
        d_be, d_fe, d_home = detect(be_root), detect(fe_root), detect(project)
        found = [f"backend repo: {x}" for x in d_be["found"]] + [f"frontend repo: {x}" for x in d_fe["found"]]
    else:
        d_home = d_be = d_fe = detect(project)
        found = d_home["found"]

    if interactive:
        if found:
            print(f"\ndetected: {', '.join(found)}")
            if not ask_all:
                print("detected values are used without asking (marked ✓) — run `agentkit init --ask-all` to change them.")

    # 1b. spec-driven framework: detected from the repo when it already uses one, otherwise chosen
    a.section("Spec-driven framework")
    import tomllib as _toml
    fw_dir = Path(__file__).resolve().parent.parent / "frameworks"
    frameworks = {f.stem: _toml.loads(f.read_text(encoding="utf-8")) for f in sorted(fw_dir.glob("*.toml"))}
    present = [k for k, v in frameworks.items() if (project / v["detect"]).is_dir()]
    if len(present) == 1 and not ask_all:
        spec_framework = a.known("Framework", frameworks[present[0]]["name"] + f" (`{frameworks[present[0]]['detect']}/` found)")
        spec_framework = present[0]
    else:
        if len(present) > 1 and interactive:
            print("  both Spec Kit and OpenSpec folders exist here — pick the one the agents should use")
        order = ["speckit", "openspec"] + [k for k in frameworks if k not in ("speckit", "openspec")]
        labels = {
            "speckit": "GitHub Spec Kit — constitution, specs/<feature>/: spec → plan → tasks → implement",
            "openspec": "OpenSpec — living specs in openspec/specs/, changes with delta specs: propose → apply → archive",
        }
        spec_framework = a.pick("Which spec-driven framework should the agents use?",
                                [(k, labels.get(k, frameworks[k]["name"])) for k in order if k in frameworks],
                                present[0] if present else "speckit")
    fw = frameworks[spec_framework]
    if interactive and not (project / fw["detect"]).is_dir():
        print(f"  note: {fw['name']} is not initialised here yet — run `{fw['init_cmd'].split('   ')[0]}` before `agentkit sync`"
              f"  (install: {fw['install'].split('   ')[0]})")

    # 2. project
    a.section("Project")
    rb_source = d_be if multi and d_be.get("release_branch_detected") else d_home
    proj = {
        "name": a.text("Project name", name or d_home["name"], allow_empty=False),
        "layout": layout,
        "release_branch": (a.known("Release branch", rb_source["release_branch"])
                           if rb_source.get("release_branch_detected") and not ask_all else
                           a.text("Release branch agents must never push to" + (" (same name in every repo)" if multi else ""),
                                  rb_source["release_branch"], allow_empty=False, no_spaces=True)),
        "feature_branch_pattern": a.text("Feature branch pattern ({id} = feature dir)", "feature/{id}", allow_empty=False, no_spaces=True),
        "spec_framework": spec_framework,
        "specs_dir": (a.text(f"{fw['name']} folder for {fw['feature_word']}s", fw["specs_dir"], allow_empty=False, no_spaces=True)
                      if ask_all else fw["specs_dir"]),
        "constitution": (a.text(f"{fw['principles_title']} file", fw["principles_file"], allow_empty=False, no_spaces=True)
                         if ask_all else fw["principles_file"]),
    }

    # 3. team
    a.section("Team")
    roles: dict = {}
    roles["orchestrator"] = {
        "runtime": (orch_rt := a.choice("Runtime for the Orchestrator", RUNTIMES, "openclaw")),
        "model": a.model(orch_rt, "orchestrator", "Orchestrator"),
        "extra_rules": [],
    }
    po = a.yes("Use a Product Owner agent?", True)
    roles["product_owner"] = {"enabled": po}
    if po:
        po_rt = a.choice("Runtime for the Product Owner", RUNTIMES, "openclaw")
        roles["product_owner"].update(runtime=po_rt, model=a.model(po_rt, "product_owner", "Product Owner"), extra_rules=[])
    if multi:
        roles["backend"] = _role_block(a, "backend", "Backend", d_be["backend"], ask_all, always_on=True, default_on=True)
        roles["frontend"] = _role_block(a, "frontend", "Frontend", d_fe["frontend"], ask_all, always_on=True, default_on=True)
    else:
        anything = bool(d_home["backend"]["enabled"] or d_home["frontend"]["enabled"])
        roles["backend"] = _role_block(a, "backend", "Backend", d_home["backend"], ask_all, always_on=False, anything_detected=anything,
                                       default_on=d_home["backend"]["enabled"] or not d_home["frontend"]["enabled"])
        roles["frontend"] = _role_block(a, "frontend", "Frontend", d_home["frontend"], ask_all, always_on=False, anything_detected=anything,
                                        default_on=d_home["frontend"]["enabled"])

    qa = a.yes("Use a QA agent?", True)
    roles["qa"] = {"enabled": qa}
    if qa:
        dev_runtimes = {roles[r].get("runtime") for r in ("backend", "frontend") if roles[r]["enabled"]}
        qa_default = next((r for r in ("codex", "claude-code", "openclaw") if r not in dev_runtimes), "codex")
        roles["qa"]["runtime"] = a.choice("Runtime for QA (a different agent than the developers is recommended)", RUNTIMES, qa_default)
        roles["qa"]["model"] = a.model(roles["qa"]["runtime"], "qa", "QA agent")
        d_qa = d_home
        if multi:
            qa_repo = a.pick("Which repo holds the QA integration/e2e tests?", [
                ("frontend", "frontend repo (usual for end-to-end tests)"),
                ("backend", "backend repo"),
                ("coordination", "coordination repo"),
            ], "frontend")
            roles["qa"]["repo"] = qa_repo
            d_qa = {"frontend": d_fe, "backend": d_be, "coordination": d_home}[qa_repo]
        roles["qa"]["tests_path"] = (a.known("QA tests folder", d_qa["qa_tests_path"]) if d_qa.get("qa_tests_detected") and not ask_all else
                                     a.text("  Folder for QA integration/e2e tests", d_qa["qa_tests_path"], allow_empty=False, no_spaces=True))
        roles["qa"]["extra_rules"] = []

    # 3b. Jira agent (optional)
    jira_cfg: dict = {"enabled": False}
    use_jira = a.yes("Use a Jira agent (intake from Jira, keeps Jira in step with the work)?", False)
    if use_jira:
        jira_rt = a.choice("Runtime for the Jira agent", RUNTIMES, "openclaw")
        roles["jira"] = {"runtime": jira_rt, "model": a.model(jira_rt, "jira", "Jira agent"),
                         "extra_rules": []}
        a.section("Jira")
        site = a.text("Jira site URL (e.g. https://yourcompany.atlassian.net)", "", allow_empty=False, no_spaces=True).rstrip("/")
        if not site.startswith("http"):
            site = "https://" + site
        jira_live = None
        key = ""
        if a.interactive:
            from agentkit_jira import connect, pick_project
            jira_live = connect(a, site)
            if jira_live:
                key = pick_project(a, jira_live) or ""
        while not key:
            key = a.text("Jira project key", "", allow_empty=False, no_spaces=True).upper()
            if key.isalnum() and key[0].isalpha() or not a.interactive:
                break
            print("  a project key is letters and digits, starting with a letter (e.g. RUNE)")
            key = ""
        access = a.pick("How does the Jira agent reach Jira?", [
            ("atlassian-mcp", "Atlassian's MCP server, connected to the agent's runtime (recommended)"),
            ("rest-api", "Jira REST API with a service-account token"),
            ("acli", "Atlassian CLI (acli), logged in as the service account"),
        ], "atlassian-mcp")
        intake = a.text("Status a person sets to hand an issue to the agents", "Ready for agents", allow_empty=False)
        groups_raw = a.text("Jira groups allowed to hand issues to the agents (comma-separated)", "product, tech-leads", allow_empty=False)
        types_raw = a.text("Issue types the agents accept as new work (comma-separated)", "Story, Epic", allow_empty=False)
        max_wip = a.text("Max features in progress at once", "3")
        if jira_live:
            from agentkit_jira import check_project
            check_project(jira_live, key, intake, [s.strip() for s in types_raw.split(",") if s.strip()])
        jira_cfg = {
            "enabled": True, "site": site, "project": key, "access": access,
            "intake_status": intake,
            "claimed_status": a.text("  Status when the agents claim an issue", "In spec", allow_empty=False) if ask_all else "In spec",
            "needs_info_status": a.text("  Status when an issue lacks details", "Needs info", allow_empty=False) if ask_all else "Needs info",
            "allowed_groups": [g.strip() for g in groups_raw.split(",") if g.strip()],
            "intake_issue_types": [x.strip() for x in types_raw.split(",") if x.strip()],
            "poll_minutes": int(v) if (v := (a.text("  Safety-net check every N minutes", "15") if ask_all else "15")).isdigit() else 15,
            "max_features_in_progress": int(max_wip) if max_wip.isdigit() else 3,
        }
        statuses = {"planning": "In planning", "spec": "Spec review", "spec_approved": "Spec approved",
                    "plan": "Plan review", "plan_approved": "Plan approved", "implement": "In development",
                    "qa": "In QA", "acceptance": "Acceptance", "release": "Ready for release", "released": "Released"}
        issue_types = {"feature": "Epic", "story": "Story", "task": "Task", "bug": "Bug"}
        if ask_all:
            for k in statuses:
                statuses[k] = a.text(f"  Jira status for '{k}'", statuses[k], allow_empty=False)
            for k in issue_types:
                issue_types[k] = a.text(f"  Jira issue type for a {k}", issue_types[k], allow_empty=False)
        elif interactive:
            print("  ✓ phase statuses and issue types: kit defaults (see [jira.statuses]; change with --ask-all or in agentkit.toml)")
        jira_cfg["statuses"] = statuses
        jira_cfg["issue_types"] = issue_types

    # feature numbering (Spec Kit only; OpenSpec changes have names, not numbers)
    if spec_framework == "speckit":
        a.section("Feature numbering")
        options = [("timestamp", "Timestamp — 20261209-143022-booking-refunds  (never clashes when people start features in parallel)")]
        if use_jira:
            options.insert(0, ("jira-key", "Jira key — RUNE-412-booking-refunds  (unique, matches the Jira issue)"))
        options.append(("sequential", "Sequential — 004-booking-refunds  (Spec Kit's default; two people starting at once get the same number)"))
        default = "jira-key" if use_jira else "timestamp"
        proj["feature_numbering"] = a.pick("How should features be numbered?", options, default)
    if use_jira and proj.get("feature_numbering") != "jira-key" and "{jira_key}" not in proj["feature_branch_pattern"] and a.yes(
            "Put the Jira issue key in branch names, e.g. feature/RUNE-120-004-booking-refunds?", True):
        proj["feature_branch_pattern"] = proj["feature_branch_pattern"].replace("{id}", "{jira_key}-{id}")

    # 4. API contract (multi-repo only)
    contract: dict = {}
    if multi:
        a.section("API contract between backend and frontend")
        found_contract = next((c for c in CONTRACT_CANDIDATES if (be_root / c).exists()), "")
        contract["file"] = (a.known("Contract file in the backend repo", found_contract) if found_contract and not ask_all else
                            a.text("OpenAPI contract file in the backend repo", found_contract or "docs/openapi.yaml", allow_empty=False, no_spaces=True))
        contract["version_tag"] = a.text("  Git tag for a contract version", "api-contract@{version}", allow_empty=False, no_spaces=True) if ask_all else "api-contract@{version}"
        contract["preview_url"] = a.text("Backend preview URL per feature ({id} = feature id; '-' if none)", "")
        contract["version_endpoint"] = a.text("  Endpoint that reports the deployed commit + contract version", "/version", allow_empty=False, no_spaces=True) if ask_all else "/version"
        contract["test_command"] = a.text("Contract test against the deployed API, e.g. `schemathesis run {contract} --url {base_url}` ('-' if none)", "")
        contract["frontend_start"] = a.pick("When may the Frontend agent start?", [
            ("after-deploy", "after the backend is deployed and the API passed the api-ready gate"),
            ("mock-first", "right after the plan is approved, against a mock of the contract; integration waits for api-ready"),
        ], "after-deploy")
        contract["mock_command"] = (a.text("  Mock server command", "npx @stoplight/prism-cli mock {contract}", allow_empty=False)
                                    if contract["frontend_start"] == "mock-first" else "npx @stoplight/prism-cli mock {contract}")

    # 5. commands
    a.section("Commands" + ("  (each runs in its own repo)" if multi else ""))
    labels = {"test": "Backend test command", "lint": "Backend lint command", "static_analysis": "Static analysis command",
              "frontend_test": "Frontend test command", "frontend_lint": "Frontend lint command",
              "build": "Frontend build command" if multi else "Build command", "e2e": "End-to-end test command"}
    commands = {}
    for key, label in labels.items():
        is_fe = key.startswith("frontend_") or (multi and key == "build")
        is_be = key in ("test", "lint", "static_analysis")
        if (is_fe and not roles["frontend"]["enabled"]) or (is_be and not roles["backend"]["enabled"]):
            commands[key] = ""
            continue
        src = d_be if is_be else d_fe if is_fe else (d_qa if qa and multi else d_home)
        found_cmd = src["commands"].get(key, "")
        commands[key] = a.known(label, found_cmd) if found_cmd and not ask_all else a.text(label, found_cmd)

    # 5b. skills per agent, from the stack
    a.section("Skills  (industry standards per agent, from the detected stack)")
    from agentkit_skills import default_skills, load_packs, resolve, skill_name
    packs = load_packs(Path(__file__).resolve().parent.parent)
    probe = {"roles": roles, "commands": commands, "project": proj}
    det_by_role = {"backend": d_be["backend"]["enabled"], "frontend": d_fe["frontend"]["enabled"]}
    labels_by_role = {"product_owner": "Product Owner", "backend": "Backend", "frontend": "Frontend", "qa": "QA", "jira": "Jira agent"}
    for role, label in labels_by_role.items():
        rc = roles.get(role)
        if not rc or not rc.get("enabled", True):
            continue
        specs = default_skills(role, probe, packs)
        if ask_all:
            raw = a.text(f"{label} skills (comma-separated; available: `agentkit skills`)", ", ".join(specs))
            chosen = [s.strip() for s in raw.split(",") if s.strip()]
            _, problems = resolve(chosen, packs)
            for msg in problems:
                print(f"  warning: {msg} — ignored")
            specs = [s for s in chosen if s.split("@")[0] in packs]
        else:
            resolved, _ = resolve(specs, packs)
            how = "from the detected stack" if (role in ("backend", "frontend") and det_by_role.get(role)) else "from the stack"
            a.known(f"{label} skills", ", ".join(skill_name(role, m["name"]) for m in resolved) or "none", how)
        rc["skills"] = specs

    # 6. generated files
    a.section("Generated files")
    targets = {
        "claude_code": a.yes("Generate Claude Code subagents + /orchestrate command?", True),
        "codex": a.yes("Add the team block to AGENTS.md (Codex, Cursor, Gemini CLI…)?", True),
        "openclaw": a.yes("Generate the OpenClaw agents snippet + workspaces?",
                          any(roles[r].get("runtime") == "openclaw" for r in roles if roles[r].get("enabled", True))),
    }
    if multi and interactive:
        print("  note: `agentkit sync` also writes each role's files into the backend and frontend repos")

    # 7. gates
    a.section("Gates")
    gates_raw = a.text(f"Gates needing human approval ({', '.join(GATES)})", "spec, plan, release")
    gates = [g.strip() for g in gates_raw.split(",") if g.strip()]
    bad = [g for g in gates if g not in GATES]
    if bad:
        print(f"  ignoring unknown gates: {', '.join(bad)}")
        gates = [g for g in gates if g in GATES]
    if "release" not in gates:
        print("  note: 'release' added — a human always merges into the release branch")
        gates.append("release")
    loops = a.text("Max QA ↔ Dev loops before escalating to a human", "3")
    gates_cfg = {"human_approval": gates, "max_qa_loops": int(loops) if loops.isdigit() else 3,
                 "answer_reminder_hours": 4, "answer_timeout_hours": 72}   # waiting for a person's answer (needs_input)

    cfg = {"project": proj}
    if multi:
        cfg["repos"] = repos
        cfg["contract"] = contract
    cfg.update({"targets": targets, "roles": roles, "commands": commands, "gates": gates_cfg})
    if jira_cfg.get("enabled"):
        cfg["jira"] = jira_cfg
    return to_toml(cfg, kit_version)


def summarize(toml_text: str) -> str:
    import tomllib
    c = tomllib.loads(toml_text)
    p = c["project"]
    lines = [f"project      {p['name']}  ({p.get('layout', 'single-repo')}, release branch: {p['release_branch']})",
             f"framework    {'OpenSpec' if p.get('spec_framework') == 'openspec' else 'GitHub Spec Kit'}  ({p.get('specs_dir')})"
             + (f" · feature ids: {p['feature_numbering']}" if p.get('feature_numbering') else "")]
    for r, v in c.get("repos", {}).items():
        lines.append(f"repo         {r}: {v['name']} at {v['path']}")
    for r, v in c["roles"].items():
        if v.get("enabled", True):
            extra = f", {v['stack']} in {v['path']}" if "stack" in v else ""
            if "repo" in v:
                extra += f" (tests in {v['repo']} repo)"
            lines.append(f"{r:<12} {v.get('runtime')}{extra}")
        else:
            lines.append(f"{r:<12} disabled")
    if c.get("contract"):
        k = c["contract"]
        lines.append(f"contract     {k['file']} · frontend starts {k['frontend_start']}"
                     + (f" · preview {k['preview_url']}" if k.get("preview_url") else ""))
    if c.get("jira", {}).get("enabled"):
        j = c["jira"]
        lines.append(f"jira         {j['project']} at {j['site']} via {j['access']} · intake status '{j['intake_status']}'"
                     f" · groups {', '.join(j['allowed_groups'])}")
    cmds = [f"{k}={v}" for k, v in c["commands"].items() if v]
    lines.append("commands     " + ("; ".join(cmds) if cmds else "none"))
    lines.append("targets      " + ", ".join(k for k, v in c["targets"].items() if v))
    lines.append("human gates  " + ", ".join(c["gates"]["human_approval"]))
    return "\n".join("  " + l for l in lines)
