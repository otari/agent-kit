"""Stack skills: load the kit's skill packs, pick defaults per role, resolve dependencies, name skills per runtime."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROLE_PREFIX = {"backend": "backend", "frontend": "frontend", "qa": "qa", "product_owner": "product-owner", "jira": "jira"}


def load_packs(kit_root: Path) -> dict[str, dict]:
    packs = {}
    for d in sorted((kit_root / "skills").iterdir()):
        meta_file = d / "pack.toml"
        if d.is_dir() and meta_file.exists():
            meta = tomllib.loads(meta_file.read_text(encoding="utf-8"))
            meta["path"] = d
            meta["major"] = int(str(meta.get("version", "1")).split(".")[0])
            packs[meta["name"]] = meta
    return packs


def parse_spec(spec: str) -> tuple[str, int | None]:
    """'laravel@1' -> ('laravel', 1); 'laravel' -> ('laravel', None)."""
    name, _, major = spec.partition("@")
    return name.strip(), (int(major) if major.strip().isdigit() else None)


def _has(stack: str, word: str) -> bool:
    return re.search(rf"(?<![a-z]){re.escape(word)}(?![a-z])", stack.lower()) is not None


def default_skill_names(role: str, cfg: dict) -> list[str]:
    """Skills a role gets by default, from the stacks in the config (no versions)."""
    roles = cfg.get("roles", {})
    be = str(roles.get("backend", {}).get("stack", "")) if roles.get("backend", {}).get("enabled", True) else ""
    fe = str(roles.get("frontend", {}).get("stack", "")) if roles.get("frontend", {}).get("enabled", True) else ""

    def backend(stack: str) -> list[str]:
        if _has(stack, "laravel"):
            return ["php", "laravel"]
        if _has(stack, "php") or _has(stack, "symfony"):
            return ["php"]
        if _has(stack, "go") or _has(stack, "golang"):
            return ["go"]
        if _has(stack, "node") or _has(stack, "nestjs") or _has(stack, "express") or _has(stack, "fastify"):
            return ["typescript", "node"]
        return []

    def frontend(stack: str) -> list[str]:
        s = stack.lower()
        if not s:
            return []
        if "next" in s:
            return ["typescript", "react", "next"]
        if "nuxt" in s:
            return ["typescript", "vue", "nuxt"]
        if "sveltekit" in s or "svelte kit" in s:
            return ["typescript", "svelte", "sveltekit"]
        if "svelte" in s:
            return ["typescript", "svelte"]
        if "angular" in s:
            return ["typescript", "angular"]
        if "react" in s:
            return ["typescript", "react"]
        if "vue" in s or "inertia" in s:
            return ["typescript", "vue"]
        return ["typescript"]

    if role == "backend":
        return backend(be)
    if role == "frontend":
        return frontend(fe)
    if role == "qa":
        out = []
        b = backend(be)
        out += ["qa-laravel"] if "laravel" in b else ["qa-go"] if "go" in b else ["qa-node"] if "node" in b else []
        f = frontend(fe)
        out += (["qa-react"] if "react" in f else ["qa-vue"] if "vue" in f else
                ["qa-svelte"] if "svelte" in f else ["qa-angular"] if "angular" in f else [])
        e2e = str(cfg.get("commands", {}).get("e2e", "")).lower()
        if "cypress" in e2e:
            out += ["qa-cypress"]
        elif e2e or f:   # browser e2e only where there is a UI or an e2e command; Playwright is the default
            out += ["qa-playwright"]
        return out
    if role == "product_owner":
        fw = cfg.get("project", {}).get("spec_framework", "speckit")
        return ["openspec-writing"] if fw == "openspec" else ["spec-writing"]
    if role == "jira":
        return ["jira-workflow"]
    return []


def default_skills(role: str, cfg: dict, packs: dict[str, dict]) -> list[str]:
    """Default skills pinned to the kit's major versions, e.g. ['php@1', 'laravel@1']."""
    return [f"{n}@{packs[n]['major']}" for n in default_skill_names(role, cfg) if n in packs]


def resolve(specs: list[str], packs: dict[str, dict]) -> tuple[list[dict], list[str]]:
    """Expand dependencies (dependencies first, no duplicates). Returns (packs in order, problems)."""
    ordered: list[dict] = []
    seen: set[str] = set()
    problems: list[str] = []

    def add(name: str, wanted_major: int | None, chain: tuple[str, ...]) -> None:
        if name in seen:
            return
        if name not in packs:
            problems.append(f"unknown skill '{name}'" + (f" (needed by {chain[-1]})" if chain else ""))
            return
        if name in chain:
            problems.append(f"dependency cycle: {' -> '.join(chain + (name,))}")
            return
        meta = packs[name]
        if wanted_major is not None and wanted_major != meta["major"]:
            problems.append(f"skill '{name}' is pinned to @{wanted_major} but the kit has {meta['version']}")
        for dep in meta.get("depends_on", []):
            add(dep, None, chain + (name,))
        seen.add(name)
        ordered.append(meta)

    for spec in specs:
        n, m = parse_spec(spec)
        add(n, m, ())
    return ordered, problems


def skill_name(role: str, pack: str) -> str:
    """Role-scoped runtime name: backend-laravel, frontend-nuxt, qa-playwright, product-owner-spec-writing, jira-workflow."""
    prefix = ROLE_PREFIX.get(role, role)
    if pack == prefix or pack.startswith(prefix + "-") or (role == "jira" and pack.startswith("jira")):
        return pack
    return f"{prefix}-{pack}"


def pack_files(meta: dict) -> list[tuple[str, str]]:
    """(relative path, text) for a pack's content files, excluding pack.toml and tooling/."""
    root: Path = meta["path"]
    out = []
    for f in sorted(root.rglob("*")):
        rel = f.relative_to(root).as_posix()
        if f.is_file() and rel != "pack.toml" and not rel.startswith("tooling/"):
            out.append((rel, f.read_text(encoding="utf-8")))
    return out


def tooling_files(meta: dict) -> list[tuple[str, str]]:
    root: Path = meta["path"]
    return [(Path(t).name, (root / t).read_text(encoding="utf-8")) for t in meta.get("tooling", []) if (root / t).exists()]


ROLE_LABEL = {"backend": "Backend developer", "frontend": "Frontend developer", "qa": "QA", "product_owner": "Product Owner", "jira": "Jira agent"}


def skill_md(role: str, meta: dict) -> tuple[str, str]:
    """(name, SKILL.md text) for a role-scoped skill."""
    name = skill_name(role, meta["name"])
    desc = (f"{meta['title']} standards for the {ROLE_LABEL.get(role, role)} agent only. {meta['description']} "
            f"Use when writing, changing, testing or reviewing {meta['title']} work.")
    import json
    core = (meta["path"] / "core.md").read_text(encoding="utf-8")
    return name, f"---\nname: {name}\ndescription: {json.dumps(desc, ensure_ascii=False)}\n---\n\n{core.rstrip()}\n"


def framework_major(version: str | float | int | None) -> float | None:
    """'^12.0' -> 12, '15.1.0' -> 15, '1.23' -> 1.23 (Go keeps minor), None -> None."""
    if version is None or version == "":
        return None
    m = re.search(r"(\d+)(?:\.(\d+))?", str(version))
    if not m:
        return None
    return float(f"{m.group(1)}.{m.group(2)}") if m.group(2) and m.group(1) == "1" else float(m.group(1))
