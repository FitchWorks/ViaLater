#!/usr/bin/env python3
"""Package ViaLater release archives for modern (1.21.4+) and legacy (1.20.1-1.21.1) clients."""

from __future__ import annotations

import argparse
from collections import Counter
import copy
from dataclasses import dataclass
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import zipfile

ROOT_METADATA_FILES = ("pack.png", "Credits.txt", "LICENSE")
IGNORED_FILENAMES = {".gitkeep", ".DS_Store", "Thumbs.db", "desktop.ini"}
IGNORED_SUFFIXES = {".bak", ".tmp", ".zip"}
TRACKED_EXTENSIONS = (".png", ".jem", ".properties", ".json", ".ogg", ".mcmeta")
VERSION_PATTERN = re.compile(r"^[A-Za-z0-9._+-]+$")


@dataclass
class BuildResult:
    """Metadata and metrics for a packaged release zip."""

    label: str
    zip_path: Path
    size_bytes: int
    total_files: int
    extension_counts: Counter[str]
    included_overlays: list[str]
    skipped_overlays: list[str]
    pack_mcmeta_text: str


def normalize_version(raw_version: str) -> str:
    """Strip an optional leading 'v' and validate safe filename characters."""
    version = raw_version.strip()
    if version.startswith(("v", "V")):
        version = version[1:]
    if not version or version in {".", ".."} or not VERSION_PATTERN.fullmatch(version):
        raise ValueError(
            f"Invalid version '{raw_version}'. Expected non-empty characters matching [A-Za-z0-9._+-]."
        )
    return version


def should_ignore_file(path: Path) -> bool:
    """Return True if a file should be excluded from release archives."""
    return path.name in IGNORED_FILENAMES or path.suffix.lower() in IGNORED_SUFFIXES


def iter_filtered_files(root_dir: Path) -> list[Path]:
    """Return sorted relative paths of all non-ignored files under root_dir."""
    if not root_dir.is_dir():
        return []
    files = [
        path.relative_to(root_dir)
        for path in root_dir.rglob("*")
        if path.is_file() and not should_ignore_file(path)
    ]
    files.sort(key=lambda p: p.as_posix())
    return files


def copy_root_metadata(repo_root: Path, staging_dir: Path) -> None:
    """Copy allowlisted root metadata files into staging_dir."""
    for filename in ROOT_METADATA_FILES:
        src = repo_root / filename
        if src.is_file():
            shutil.copy2(src, staging_dir / filename)


def copy_filtered_tree(
    src_root: Path,
    dst_root: Path,
    source_label: str,
    key_prefix: str = "",
    seen_targets: dict[str, str] | None = None,
    allow_override: bool = False,
) -> int:
    """Copy filtered files from src_root into dst_root, checking for collisions when tracked."""
    rel_files = iter_filtered_files(src_root)
    for rel_path in rel_files:
        src_file = src_root / rel_path
        dst_file = dst_root / rel_path
        rel_key = (Path(key_prefix) / rel_path).as_posix() if key_prefix else rel_path.as_posix()

        if seen_targets is not None:
            previous_source = seen_targets.get(rel_key)
            if previous_source is not None and not allow_override:
                raise RuntimeError(
                    f"Asset collision for '{rel_key}': defined in both '{previous_source}' and '{source_label}'. "
                    "Pass --allow-overlay-override to permit intentional overrides."
                )
            seen_targets[rel_key] = source_label

        dst_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dst_file)
    return len(rel_files)


def prune_empty_dirs(root_dir: Path) -> None:
    """Recursively remove any empty directories below root_dir."""
    for path in sorted(root_dir.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if path.is_dir() and not any(path.iterdir()):
            path.rmdir()


def write_sorted_zip(staging_dir: Path, zip_path: Path) -> tuple[int, Counter[str]]:
    """Create a deterministic deflated zip archive and verify its integrity."""
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    staged_files = sorted(
        (path for path in staging_dir.rglob("*") if path.is_file()),
        key=lambda p: p.relative_to(staging_dir).as_posix(),
    )

    extension_counts: Counter[str] = Counter()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file_path in staged_files:
            arcname = file_path.relative_to(staging_dir).as_posix()
            zf.write(file_path, arcname=arcname)
            ext = file_path.suffix.lower()
            if ext in TRACKED_EXTENSIONS:
                extension_counts[ext] += 1
            else:
                extension_counts["other"] += 1

    with zipfile.ZipFile(zip_path, "r") as zf:
        corrupt_entry = zf.testzip()
        if corrupt_entry is not None:
            raise RuntimeError(f"Zip integrity check failed at entry '{corrupt_entry}' in {zip_path}")
        names = zf.namelist()
        if "pack.mcmeta" not in names:
            raise RuntimeError(f"Zip archive '{zip_path}' is missing root pack.mcmeta")

    return len(staged_files), extension_counts


def load_root_pack_mcmeta(repo_root: Path) -> dict:
    """Load and validate root pack.mcmeta with UTF-8 encoding."""
    mcmeta_path = repo_root / "pack.mcmeta"
    if not mcmeta_path.is_file():
        raise FileNotFoundError(f"Missing pack.mcmeta in repository root: {repo_root}")

    data = json.loads(mcmeta_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("pack"), dict):
        raise ValueError("Root pack.mcmeta must contain a JSON object with a 'pack' object.")
    return data


def build_modern_pack(
    repo_root: Path,
    output_dir: Path,
    version: str,
    root_mcmeta: dict,
) -> BuildResult:
    """Build the 1.21.4+ resource pack preserving active overlay directories."""
    zip_path = output_dir / f"ViaLater-{version}+1.21.4.zip"
    overlay_entries = root_mcmeta.get("overlays", {}).get("entries", [])

    with tempfile.TemporaryDirectory(prefix="vialater_modern_") as tmp_dir:
        staging_dir = Path(tmp_dir)
        copy_root_metadata(repo_root, staging_dir)

        root_assets = repo_root / "assets"
        if iter_filtered_files(root_assets):
            copy_filtered_tree(root_assets, staging_dir / "assets", "assets")

        included_entries: list[dict] = []
        included_overlays: list[str] = []
        skipped_overlays: list[str] = []

        for entry in overlay_entries:
            directory = entry.get("directory")
            if not directory:
                continue
            overlay_src = repo_root / directory
            if iter_filtered_files(overlay_src):
                copy_filtered_tree(overlay_src, staging_dir / directory, directory)
                included_entries.append(copy.deepcopy(entry))
                included_overlays.append(directory)
            else:
                skipped_overlays.append(directory)

        modern_mcmeta = copy.deepcopy(root_mcmeta)
        if "overlays" in modern_mcmeta:
            modern_mcmeta["overlays"]["entries"] = included_entries

        mcmeta_text = json.dumps(modern_mcmeta, indent=2, ensure_ascii=False) + "\n"
        (staging_dir / "pack.mcmeta").write_text(mcmeta_text, encoding="utf-8")

        prune_empty_dirs(staging_dir)
        total_files, extension_counts = write_sorted_zip(staging_dir, zip_path)

    return BuildResult(
        label="Modern Overlay Edition (1.21.4+)",
        zip_path=zip_path,
        size_bytes=zip_path.stat().st_size,
        total_files=total_files,
        extension_counts=extension_counts,
        included_overlays=included_overlays,
        skipped_overlays=skipped_overlays,
        pack_mcmeta_text=mcmeta_text.rstrip(),
    )


def build_legacy_pack(
    repo_root: Path,
    output_dir: Path,
    version: str,
    root_mcmeta: dict,
    allow_override: bool,
) -> BuildResult:
    """Build the 1.20.1-1.21.1 flat resource pack with overlays merged into assets/."""
    zip_path = output_dir / f"ViaLater-{version}+1.20.1-1.21.1.zip"
    overlay_entries = root_mcmeta.get("overlays", {}).get("entries", [])

    with tempfile.TemporaryDirectory(prefix="vialater_legacy_") as tmp_dir:
        staging_dir = Path(tmp_dir)
        copy_root_metadata(repo_root, staging_dir)

        seen_targets: dict[str, str] = {}
        staging_assets = staging_dir / "assets"
        root_assets = repo_root / "assets"
        if iter_filtered_files(root_assets):
            copy_filtered_tree(
                root_assets,
                staging_assets,
                "assets",
                key_prefix="assets",
                seen_targets=seen_targets,
                allow_override=allow_override,
            )

        flattened_overlays: list[str] = []
        skipped_overlays: list[str] = []

        for entry in overlay_entries:
            directory = entry.get("directory")
            if not directory:
                continue
            overlay_assets = repo_root / directory / "assets"
            copied = copy_filtered_tree(
                overlay_assets,
                staging_assets,
                directory,
                key_prefix="assets",
                seen_targets=seen_targets,
                allow_override=allow_override,
            )
            if copied == 0:
                skipped_overlays.append(directory)
            else:
                flattened_overlays.append(directory)

        description = root_mcmeta["pack"].get("description", "ViaLater")
        legacy_mcmeta = {
            "pack": {
                "description": description,
                "pack_format": 15,
                "supported_formats": {
                    "min_inclusive": 15,
                    "max_inclusive": 34,
                },
            }
        }
        mcmeta_text = json.dumps(legacy_mcmeta, indent=2, ensure_ascii=False) + "\n"
        (staging_dir / "pack.mcmeta").write_text(mcmeta_text, encoding="utf-8")

        prune_empty_dirs(staging_dir)
        total_files, extension_counts = write_sorted_zip(staging_dir, zip_path)

        with zipfile.ZipFile(zip_path, "r") as zf:
            bad_entries = [name for name in zf.namelist() if name.startswith("backport_to_")]
            if bad_entries:
                raise RuntimeError(f"Legacy zip unexpectedly contains overlay paths: {bad_entries[:5]}")

    return BuildResult(
        label="Legacy Flat Edition (1.20.1-1.21.1)",
        zip_path=zip_path,
        size_bytes=zip_path.stat().st_size,
        total_files=total_files,
        extension_counts=extension_counts,
        included_overlays=flattened_overlays,
        skipped_overlays=skipped_overlays,
        pack_mcmeta_text=mcmeta_text.rstrip(),
    )


def format_size(size_bytes: int) -> str:
    """Format byte size into human-readable KB/MB alongside exact bytes."""
    if size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MiB ({size_bytes:,} bytes)"
    return f"{size_bytes / 1024:.1f} KiB ({size_bytes:,} bytes)"


def render_summary_markdown(results: list[BuildResult]) -> str:
    """Render a Markdown review summary for built release archives."""
    lines = ["## Packaged Release Archives", ""]
    for res in results:
        ext_parts = [
            f"`{ext}`: {res.extension_counts[ext]}"
            for ext in (*TRACKED_EXTENSIONS, "other")
            if res.extension_counts[ext] > 0
        ]
        ext_summary = ", ".join(ext_parts) if ext_parts else "none"
        included_text = ", ".join(f"`{name}`" for name in res.included_overlays) or "none"
        skipped_text = ", ".join(f"`{name}`" for name in res.skipped_overlays) or "none"

        lines.extend(
            [
                f"### {res.label}",
                f"- **Archive:** `{res.zip_path.name}`",
                f"- **Size:** {format_size(res.size_bytes)}",
                f"- **Total Files:** {res.total_files}",
                f"- **File Types:** {ext_summary}",
                f"- **Overlays Included / Flattened:** {included_text}",
                f"- **Skipped Empty / Missing Overlays:** {skipped_text}",
                "",
                "<details>",
                f"<summary>Packaged <code>pack.mcmeta</code> for <code>{res.zip_path.name}</code></summary>",
                "",
                "```json",
                res.pack_mcmeta_text,
                "```",
                "",
                "</details>",
                "",
            ]
        )
    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Package ViaLater resource pack variants.")
    parser.add_argument("--version", required=True, help="Release version string (e.g. 26.11.19 or v26.11.19).")
    parser.add_argument(
        "--targets",
        choices=("both", "modern", "legacy"),
        default="both",
        help="Which archive variants to build.",
    )
    parser.add_argument("--output-dir", default="dist", help="Directory where zip archives are written.")
    parser.add_argument("--repo-root", default=".", help="Path to the ViaLater repository root.")
    parser.add_argument("--summary-file", default=None, help="Optional Markdown file to append build review details to.")
    parser.add_argument(
        "--allow-overlay-override",
        action="store_true",
        help="Allow later overlays to overwrite earlier files when flattening the legacy build.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    version = normalize_version(args.version)
    repo_root = Path(args.repo_root).resolve()
    output_dir = Path(args.output_dir).resolve()
    root_mcmeta = load_root_pack_mcmeta(repo_root)

    results: list[BuildResult] = []
    if args.targets in ("both", "modern"):
        results.append(build_modern_pack(repo_root, output_dir, version, root_mcmeta))
    if args.targets in ("both", "legacy"):
        results.append(
            build_legacy_pack(
                repo_root,
                output_dir,
                version,
                root_mcmeta,
                allow_override=args.allow_overlay_override,
            )
        )

    summary_md = render_summary_markdown(results)
    if args.summary_file:
        summary_path = Path(args.summary_file)
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        with summary_path.open("a", encoding="utf-8") as fh:
            if summary_path.stat().st_size > 0:
                fh.write("\n")
            fh.write(summary_md)

    for res in results:
        print(f"Built {res.zip_path} ({res.total_files} files, {format_size(res.size_bytes)})")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
