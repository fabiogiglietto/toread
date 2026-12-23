"""Code and workflows must not carry one deployment's identity.

Anything that identifies a deployment belongs in config.yml,
pipeline_targets.json, or the repo's Actions variables and secrets.
"""

import re
from pathlib import Path

import pytest

from src.main import _substitute_env_vars

ROOT = Path(__file__).resolve().parents[1]
CODE = sorted(p for d in ("src", "scripts", ".github")
              for p in (ROOT / d).rglob("*")
              if p.suffix in {".py", ".yml", ".sh"})

OWNER = re.compile(r"giglietto", re.IGNORECASE)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
ALLOWED_EMAIL = re.compile(r"@(example\.(com|org)|users\.noreply\.github\.com|github\.com"
                           r"|v?\d[\d.]*)$")  # last: pinned action versions
EXPORT_LINK = re.compile(r"paperpile\.com/eb/\w+")


def personal_emails(text):
    return [e for e in EMAIL.findall(text) if not ALLOWED_EMAIL.search(e)]


@pytest.mark.parametrize("path", CODE, ids=lambda p: str(p.relative_to(ROOT)))
def test_code_names_no_deployment(path):
    text = path.read_text(encoding="utf-8")
    assert not OWNER.findall(text)
    assert not EXPORT_LINK.findall(text)
    assert not personal_emails(text)


def test_config_holds_no_private_values():
    text = (ROOT / "config.yml").read_text(encoding="utf-8")
    assert not EXPORT_LINK.findall(text)
    assert not personal_emails(text)


def test_unset_variable_reads_as_unset(monkeypatch):
    monkeypatch.delenv("OPENALEX_EMAIL", raising=False)
    assert _substitute_env_vars({"email": "${OPENALEX_EMAIL}"}) == {"email": ""}
    monkeypatch.setenv("OPENALEX_EMAIL", "me@example.com")
    assert _substitute_env_vars({"email": "${OPENALEX_EMAIL}"}) == {"email": "me@example.com"}
