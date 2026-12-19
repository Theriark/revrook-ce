"""The text files of the repository, for the tests that guard what they hold."""

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_SUFFIXES = {
    ".py",
    ".html",
    ".md",
    ".sh",
    ".yml",
    ".yaml",
    ".css",
    ".json",
    ".toml",
    ".txt",
    ".in",
    ".mako",
    ".cfg",
    ".ini",
}
SOURCE_NAMES = {".env.example", ".dockerignore", ".gitignore", "Dockerfile"}
SKIPPED_DIRECTORIES = {
    ".git",
    ".mypy_cache",
    ".ruff_cache",
    ".pytest_cache",
    "__pycache__",
    "build",
    "node_modules",
    "vendor",
}


def source_files() -> list[Path]:
    """Every text file of the repository, without caches and vendored files."""
    found: list[Path] = []
    for folder, names, files in os.walk(ROOT):
        names[:] = [name for name in names if name not in SKIPPED_DIRECTORIES]
        found.extend(
            Path(folder) / name
            for name in files
            if Path(name).suffix in SOURCE_SUFFIXES or name in SOURCE_NAMES
        )
    return sorted(found)


def text_files() -> list[Path]:
    """Every text file of the repository whatever its suffix: the files git tracks,
    or, without git, every file outside the skipped folders; binary files (with a
    NUL byte) left out."""
    git = shutil.which("git")
    listed: list[Path] | None = None
    if git is not None and (ROOT / ".git").exists():
        result = subprocess.run(
            [git, "ls-files", "-z"], cwd=ROOT, capture_output=True, check=False
        )
        if result.returncode == 0:
            listed = [
                ROOT / name for name in result.stdout.decode().split("\0") if name
            ]
    if listed is None:
        listed = []
        for folder, names, files in os.walk(ROOT):
            names[:] = [name for name in names if name not in SKIPPED_DIRECTORIES]
            listed.extend(Path(folder) / name for name in files)
    return sorted(
        path for path in listed if path.is_file() and b"\0" not in path.read_bytes()
    )
