"""Jira Cloud access for the wizard and doctor: token help, auth that works for classic and scoped tokens,
project listing and checks. Standard library only. Credentials are used in memory and never written to disk."""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from urllib.parse import quote

TOKEN_HELP = """\
  The agents act in Jira as one account — ideally a dedicated service account, not a person.
  To create its API token (Jira Cloud):
    1. Sign in to Atlassian as that account.
    2. Open https://id.atlassian.com/manage-profile/security/api-tokens
       (or: profile picture → Account settings → Security → Create and manage API tokens).
    3. Choose "Create API token" (or "Create API token with scopes" with Jira read and write scopes).
    4. Name it, e.g. "agent-kit (rune)", and pick an expiry — at most 365 days; note the date.
    5. Copy the token right away — Atlassian shows it only once. Keep it in a password manager.
  The account needs access to the project: browse, create and edit issues, add comments, transition issues.
  Jira Server / Data Center: use a personal access token instead (profile → Personal access tokens)."""

ENV_HINT = """\
  To let `agentkit doctor` check Jira later, set these in your shell (never in a file in the repo):
    export JIRA_EMAIL="{email}"
    export JIRA_API_TOKEN="<the token>\""""


class JiraError(Exception):
    pass


class Jira:
    """GET against Jira Cloud REST v3. Tries the site URL with basic auth (classic tokens); on 401/403 tries the
    api.atlassian.com gateway with the site's cloud id (scoped and service-account tokens), basic then bearer."""

    def __init__(self, site: str, email: str, token: str):
        self.site = site.rstrip("/")
        self.email, self.token = email, token
        self.mode: tuple[str, str] | None = None      # (base url, auth header) that worked

    def _basic(self) -> str:
        return "Basic " + base64.b64encode(f"{self.email}:{self.token}".encode()).decode()

    def _raw(self, url: str, auth: str | None) -> tuple[int, object]:
        headers = {"Accept": "application/json"}
        if auth:
            headers["Authorization"] = auth
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=15) as r:
                return r.status, json.loads(r.read().decode("utf-8") or "null")
        except urllib.error.HTTPError as e:
            return e.code, None
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise JiraError(f"could not reach {url.split('/rest/')[0]}: {getattr(e, 'reason', e)}") from e

    def _modes(self):
        yield self.site, self._basic()
        try:
            status, info = self._raw(self.site + "/_edge/tenant_info", None)
        except JiraError:
            return
        cloud = isinstance(info, dict) and info.get("cloudId")
        if status == 200 and cloud:
            gw = f"https://api.atlassian.com/ex/jira/{cloud}"
            yield gw, self._basic()
            yield gw, f"Bearer {self.token}"

    def get(self, path: str) -> tuple[int, object]:
        if self.mode:
            return self._raw(self.mode[0] + path, self.mode[1])
        first = None
        for base, auth in self._modes():
            status, body = self._raw(base + path, auth)
            if status not in (401, 403):
                self.mode = (base, auth)
                return status, body
            first = first or (status, body)
        return first or (401, None)

    # ---- helpers
    def projects(self) -> list[tuple[str, str]]:
        status, body = self.get("/rest/api/3/project/search?maxResults=100&orderBy=key")
        if status == 200 and isinstance(body, dict):
            items = body.get("values", [])
        else:
            status, body = self.get("/rest/api/3/project")
            items = body if status == 200 and isinstance(body, list) else []
        if status in (401, 403):
            raise JiraError("Jira rejected the email/token (check both, and that the token hasn't expired)")
        return [(p.get("key", ""), p.get("name", "")) for p in items if p.get("key")]

    def project_statuses(self, key: str) -> dict[str, set[str]]:
        """{issue type: {status names}} for the project, or {} when not visible."""
        status, body = self.get(f"/rest/api/3/project/{quote(key)}/statuses")
        if status != 200 or not isinstance(body, list):
            return {}
        return {it.get("name"): {s.get("name") for s in it.get("statuses", [])} for it in body}


def env_credentials() -> tuple[str, str] | None:
    email, token = os.environ.get("JIRA_EMAIL"), os.environ.get("JIRA_API_TOKEN")
    return (email, token) if email and token else None


def connect(asker, site: str) -> Jira | None:
    """Wizard step: use JIRA_EMAIL/JIRA_API_TOKEN if set, otherwise explain how to get a token and offer to use one
    for this run only. Returns a working client, or None (the wizard then asks for the key by hand)."""
    creds = env_credentials()
    typed = False
    if creds:
        print(f"  using JIRA_EMAIL / JIRA_API_TOKEN from your environment ({creds[0]})")
    else:
        print(TOKEN_HELP)
        if not asker.pick("Connect to Jira now to pick the project and check it?", [
                ("yes", "Yes — I have the account email and API token  (used for this run only, never saved)"),
                ("no", "Not now — type the project key  (`agentkit doctor` checks it later)"),
        ], "yes") == "yes":
            return None
        email = asker.text("Jira account email (the account the agents use)", "", allow_empty=False, no_spaces=True)
        token = asker.secret("API token (hidden, not saved)")
        if not token:
            return None
        creds, typed = (email, token), True
    jira = Jira(site, *creds)
    try:
        jira.projects_cache = jira.projects()
    except JiraError as e:
        print(f"  ✗ {e}")
        print("    continuing without a live check — `agentkit doctor` can check it later")
        return None
    if typed:
        print(ENV_HINT.format(email=creds[0]))
    return jira


def pick_project(asker, jira: Jira) -> str | None:
    projects = getattr(jira, "projects_cache", []) or []
    if not projects:
        print("  ! the account can't see any projects — give it access in Jira, or type the key")
        return None
    options = [(k, f"{k} — {n}") for k, n in projects]
    return asker.pick("Jira project for the agents", options, options[0][0])


def check_project(jira: Jira, key: str, intake_status: str, issue_types: list[str]) -> None:
    """Print what the project has and what's missing, right in the wizard."""
    by_type = jira.project_statuses(key)
    if not by_type:
        print(f"  ! couldn't read statuses of {key} — `agentkit doctor` will check again")
        return
    all_status = set().union(*by_type.values())
    print(("  ✓" if intake_status in all_status else "  !") + f" status '{intake_status}'"
          + ("" if intake_status in all_status else f" not in {key} yet — add it to the workflow (see adapters/jira/README.md)"))
    for t in issue_types:
        print(("  ✓" if t in by_type else "  !") + f" issue type '{t}'" + ("" if t in by_type else f" not in {key}"))
