"""
Post-generation hook.

Reads configuration from JT_ env vars (same prefix as Settings).
Falls back to the same defaults as settings.py.

Steps:
  1. Symlink assets/ → awesome_cv_dir/assets
  2. Symlink awesome-cv.cls → awesome_cv_dir/awesome-cv.cls
  3. Symlink each attachment → its absolute Drive path
  4. git init + initial commit
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

PROJECT_DIR = Path.cwd()

# ── Resolve config from env (mirrors Settings defaults) ──────────────────────

_GDRIVE = os.path.expanduser(
    "~/Library/CloudStorage/GoogleDrive-philippe.sa.costa@gmail.com/My Drive"
)
_ZEUGNISSE = f"{_GDRIVE}/03_Work/01_Zeugnisse"

AWESOME_CV_DIR = Path(
    os.environ.get("JT_AWESOME_CV_DIR", "~/Developer/philippe-awesome-cv")
).expanduser()

# JT_ATTACHMENTS may be a JSON string: '{"link.pdf": "/abs/path.pdf", ...}'
_attachments_env = os.environ.get("JT_ATTACHMENTS", "")
if _attachments_env:
    ATTACHMENTS: dict[str, str] = json.loads(_attachments_env)
else:
    ATTACHMENTS = {
        "BASF_Praktikantenzeugnis_2020.pdf": (
            f"{_ZEUGNISSE}/03_Arbeitszeugnisse/2020_BASF_Praktikumszeignis.pdf"
        ),
        "BASF_Zeugnis_2022-2024.pdf": (
            f"{_ZEUGNISSE}/03_Arbeitszeugnisse/2022-2024_BASF_Arbeitszeugnis.pdf"
        ),
        "TUBerlin_Zeugnis_MSc.pdf": (
            f"{_ZEUGNISSE}/02_TUB Zeugnisse/2021_TUB_Zeugnis_Msc.pdf"
        ),
        "UFMG_Zeugnis_DE_PT.pdf": (
            f"{_ZEUGNISSE}/10_Translated and Signed Documents/Abschluss_original+Deutsch.pdf"
        ),
    }


# ── Helpers ───────────────────────────────────────────────────────────────────

def symlink(link_path: Path, target: Path) -> None:
    if link_path.exists() or link_path.is_symlink():
        print(f"  [skip] {link_path.name} already exists")
        return
    if not target.exists():
        print(f"  [warn] target not found, skipping: {target}")
        print(f"         Manual fix: ln -s '{target}' '{link_path}'")
        return
    link_path.symlink_to(target)
    print(f"  [ok]   {link_path.name} → {target}")


# ── Steps ─────────────────────────────────────────────────────────────────────

def create_cv_symlinks() -> None:
    symlink(PROJECT_DIR / "assets", AWESOME_CV_DIR / "assets")
    symlink(PROJECT_DIR / "awesome-cv.cls", AWESOME_CV_DIR / "awesome-cv.cls")


def create_attachment_symlinks() -> None:
    attachments_dir = PROJECT_DIR / "attachments"
    attachments_dir.mkdir(exist_ok=True)
    for link_name, target_str in ATTACHMENTS.items():
        symlink(attachments_dir / link_name, Path(target_str).expanduser())


def git_init() -> None:
    subprocess.run(["git", "init"], cwd=PROJECT_DIR, capture_output=True)

    gitignore = PROJECT_DIR / ".gitignore"
    gitignore.write_text(
        "*.aux\n*.log\n*.out\n*.toc\n*.fls\n*.fdb_latexmk\n*.synctex.gz\n*.pdf\n"
    )

    subprocess.run(["git", "add", "."], cwd=PROJECT_DIR, capture_output=True)
    result = subprocess.run(
        ["git", "commit", "-m", "chore: scaffold application folder"],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        print("  [ok]   git init + initial commit")
    else:
        print(f"  [warn] git commit failed: {result.stderr.strip()}")


def prune_unused_language() -> None:
    language = "{{ cookiecutter.language }}"
    resume_dir = PROJECT_DIR / "resume"
    for lang_dir in resume_dir.iterdir():
        if lang_dir.is_dir() and lang_dir.name != language:
            shutil.rmtree(lang_dir)
            print(f"  [ok]   removed resume/{lang_dir.name}")

# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n── Post-generation hooks ────────────────────────────────")
    create_cv_symlinks()
    create_attachment_symlinks()
    git_init()
    prune_unused_language()
    print("── Done ─────────────────────────────────────────────────\n")