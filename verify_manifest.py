"""Verify the public candidate against its exact file allowlist and manifest."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = "manifest.sha256.json"


def expected_manifest(*, writing: bool) -> dict:
    allowed = set(json.loads((ROOT / "allowlist.json").read_bytes()))
    if MANIFEST not in allowed:
        raise ValueError("Manifesto ausente da allowlist.")
    directories = {p.as_posix() for name in allowed for p in Path(name).parents}
    actual = set()
    for path in ROOT.rglob("*"):
        name = path.relative_to(ROOT).as_posix()
        attributes = getattr(path.lstat(), "st_file_attributes", 0)
        if path.is_symlink() or attributes & 0x400:
            raise ValueError(f"Link não permitido: {name}")
        if path.is_dir() and name in directories:
            continue
        if not path.is_file() or name not in allowed:
            raise ValueError(f"Caminho fora da allowlist: {name}")
        actual.add(name)
    if actual | ({MANIFEST} if writing else set()) != allowed:
        raise ValueError("A distribuição não contém todos os arquivos da allowlist.")
    files = []
    for name in sorted(allowed - {MANIFEST}):
        content = (ROOT / name).read_bytes()
        files.append({"path": name, "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()})
    return {"algorithm": "SHA-256", "authorization": "pending_human_review", "files": files}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Inventariar uma candidata para revisão humana.")
    args = parser.parse_args()
    path = ROOT / MANIFEST
    try:
        expected = expected_manifest(writing=args.write)
        if args.write:
            path.write_bytes((json.dumps(expected, indent=2) + "\n").encode("utf-8"))
        elif json.loads(path.read_bytes()) != expected:
            raise ValueError("Manifesto divergente dos arquivos atuais.")
    except (OSError, ValueError, TypeError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{len(expected['files'])} arquivos | SHA-256 do manifesto: {hashlib.sha256(path.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
