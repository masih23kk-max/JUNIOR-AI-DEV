#!/usr/bin/env python3
"""Read-only project structure inspector; uses only Python's standard library."""
from pathlib import Path
import argparse
import json

SKIP_DIRS = {".git", "node_modules", "vendor", ".venv", "venv", "__pycache__", "dist", "build"}
SIGNALS = {
    "Python": {"pyproject.toml", "requirements.txt", "Pipfile", "setup.py"},
    "Node.js": {"package.json"},
    "PHP": {"composer.json", "index.php"},
    "Laravel": {"artisan"},
    "React": {"vite.config.js", "vite.config.ts", "next.config.js", "next.config.ts"},
    "Docker": {"Dockerfile", "docker-compose.yml", "compose.yml"},
    "Supabase": {"supabase"},
    "WordPress": {"wp-config.php", "wp-content"},
}


def inspect(root: Path) -> dict:
    root = root.resolve()
    files = []
    directories = []
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.is_dir():
            directories.append(rel.as_posix())
        elif path.is_file():
            files.append(rel.as_posix())

    top_level = {Path(p).parts[0] for p in files + directories if Path(p).parts}
    detected = []
    for label, indicators in SIGNALS.items():
        if any(item in top_level or item in files for item in indicators):
            detected.append(label)

    return {
        "root": str(root),
        "file_count": len(files),
        "directory_count": len(directories),
        "detected_stack": sorted(set(detected)),
        "top_level_entries": sorted(top_level),
        "sample_files": sorted(files)[:100],
        "excluded_directories": sorted(SKIP_DIRS),
        "read_only": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_path", nargs="?", default=".", type=Path)
    parser.add_argument("--output", type=Path, help="Optional JSON report destination")
    args = parser.parse_args()
    if not args.project_path.is_dir():
        parser.error(f"not a directory: {args.project_path}")
    report = inspect(args.project_path)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(rendered + "\n", encoding="utf-8")
        print(f"Report written: {args.output}")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
