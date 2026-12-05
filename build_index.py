#!/usr/bin/env python3
"""Generate extera-plugins.json from every plugin under plugins/.

Works with PyYAML installed (GitHub Actions) or with a minimal YAML fallback
for the simple metainfo files used here.
"""

import ast
import hashlib
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:  # local builds without PyYAML
    yaml = None

ROOT = Path(__file__).resolve().parent
PLUGINS_DIR = ROOT / "plugins"
INDEX = ROOT / "extera-plugins.json"
ARCHIVE_SUFFIXES = {".elyx", ".eaf"}

REPOSITORY = {
    "schema": 1,
    "name": "Aether Plugins",
    "description": "Plugins do AetherMoments para exteraGram.",
    "author": "ටී𝒆𝒏𝒛𝒖 - @senzuafk",
    "homepage": "https://github.com/senzuafk/aether-plugin-store",
}

FIELDS = (
    "id", "name", "description", "author", "version", "icon",
    "app_version", "sdk_version", "requirements", "category",
)


def mini_yaml(text):
    """Parse the flat `key: value` YAML used by our metainfo/refmap files."""
    result = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key or key.startswith("-") or not value:
            continue
        if value == "{}":
            value = {}
        elif value == "[]":
            value = []
        elif len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        result[key] = value
    return result


def load_structured(name, data):
    text = data.decode("utf-8")
    if name.endswith(".json"):
        return json.loads(text)
    if yaml is not None:
        return yaml.safe_load(text)
    return mini_yaml(text)


def read_plugin_file(path):
    meta = {}
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        target = node.targets[0]
        if isinstance(target, ast.Name) and target.id.startswith("__") and target.id.endswith("__"):
            key = target.id[2:-2]
            if key in FIELDS:
                try:
                    meta[key] = ast.literal_eval(node.value)
                except Exception:
                    pass
    return meta


def _localized_description(archive, names, description):
    if not isinstance(description, str) or not (description.startswith("{") and description.endswith("}")):
        return description
    key = description[1:-1]
    for name in names:
        if name.endswith(("strings_en.yml", "strings_en.yaml", "strings_en.json")):
            try:
                catalog = load_structured(name, archive.read(name)) or {}
                if isinstance(catalog, dict) and catalog.get(key):
                    return str(catalog[key])
            except Exception:
                pass
    return description


def read_archive(path):
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        meta_path = None
        for refmap in ("refmap.yaml", "refmap.yml", "refmap.json"):
            if refmap in names:
                ref = load_structured(refmap, archive.read(refmap)) or {}
                meta_path = ref.get("metainfo")
                break
        if meta_path is None:
            meta_path = next(
                (n for n in ("metainfo.yaml", "metainfo.yml", "metainfo.json") if n in names),
                None,
            )
        if meta_path is None:
            sys.exit(f"{path}: no metadata file")
        raw = load_structured(meta_path, archive.read(meta_path)) or {}
        meta = {key.strip("_"): value for key, value in raw.items() if key.strip("_") in FIELDS}
        meta["description"] = _localized_description(archive, names, meta.get("description"))
    return meta


def main():
    previous = {}
    if INDEX.exists():
        try:
            previous = {
                item["id"]: item
                for item in json.loads(INDEX.read_text(encoding="utf-8")).get("plugins", [])
            }
        except Exception:
            previous = {}

    plugins = []
    for path in sorted(PLUGINS_DIR.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix == ".plugin":
            meta = read_plugin_file(path)
        elif path.suffix in ARCHIVE_SUFFIXES:
            meta = read_archive(path)
        else:
            continue

        missing = [key for key in ("id", "name", "version") if not meta.get(key)]
        if missing:
            sys.exit(f"{path}: missing {', '.join(missing)}")
        if isinstance(meta.get("requirements"), list):
            meta["requirements"] = ", ".join(meta["requirements"])

        data = path.read_bytes()
        entry = {
            **meta,
            "file": path.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        }
        old = previous.get(meta["id"], {})
        if old.get("sha256") == entry["sha256"] and old.get("updated_at"):
            entry["updated_at"] = old["updated_at"]
        else:
            entry["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        plugins.append(entry)

    ids = [item["id"] for item in plugins]
    duplicates = sorted({item for item in ids if ids.count(item) > 1})
    if duplicates:
        sys.exit(f"duplicate plugin ids: {', '.join(duplicates)}")

    index = {**REPOSITORY, "plugins": plugins}
    INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{INDEX.name}: {len(plugins)} plugins")


if __name__ == "__main__":
    main()
