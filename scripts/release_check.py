#!/usr/bin/env python3
"""Read-only preflight. Does not stage, commit, export, create remotes, or push."""

import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import zlib

from catalog import ROOT, load, render


LOCAL_ONLY = {"docs/REPO_PLAN.md", "docs/HANDOFF.md"}
BLOCKED_PARTS = {".local", "review_runs", "outputs", "artifacts", ".env", ".venv", "__pycache__"}
PATTERNS = {
    "internal host": r"(?:ata\.atatech\.org|yuque\.(?:antfin|alipay)\.com|zeta\.alipay\.com|code\.alipay\.com|aliyun-inc\.com)",
    "machine path": r"/(?:Users/|mnt/|sfs_[a-z]|r-contentsecurity/)",
    "embedded media": r"data:(?:image|audio|video)/",
    "staff mention": r"@[\u3400-\u9fff]",
    "private key": r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----",
    "credential assignment": r"(?i)(?:api[_-]?key|access[_-]?token|password)\s*[:=]\s*[\"'][^\"'\n]{8,}",
}


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True)
    return result.stdout


def load_media(root, allowed):
    document = json.loads((root / "assets/manifest.json").read_text(encoding="utf-8"))
    if document.get("schema_version") != 1 or not isinstance(document.get("assets"), list):
        raise ValueError("Invalid image manifest")
    records = {}
    for item in document["assets"]:
        name = item["path"]
        path = Path(name)
        if (not name.startswith("assets/images/") or path.suffix != ".png"
                or path.is_absolute() or ".." in path.parts or name not in allowed or name in records):
            raise ValueError(f"Invalid or unapproved image path: {name}")
        if (item.get("media_type") != "image/png"
                or not re.fullmatch(r"[a-f0-9]{64}", item.get("sha256", ""))
                or any(type(item.get(key)) is not int or not 1 <= item[key] <= 10000
                       for key in ("width", "height"))):
            raise ValueError(f"Invalid image metadata: {name}")
        records[name] = item
    return records


def image_errors(name, content, record):
    errors = []
    if hashlib.sha256(content).hexdigest() != record["sha256"]:
        errors.append(f"{name}: image checksum mismatch")
    if len(content) > 8 * 1024 * 1024 or not content.startswith(b"\x89PNG\r\n\x1a\n"):
        return errors + [f"{name}: invalid or oversized PNG"]
    offset, chunks, dimensions = 8, [], None
    while offset + 12 <= len(content):
        size = struct.unpack(">I", content[offset:offset + 4])[0]
        kind = content[offset + 4:offset + 8]
        end = offset + 12 + size
        if end > len(content):
            return errors + [f"{name}: truncated PNG"]
        payload = content[offset + 8:offset + 8 + size]
        crc = struct.unpack(">I", content[end - 4:end])[0]
        if zlib.crc32(kind + payload) & 0xffffffff != crc:
            errors.append(f"{name}: invalid PNG checksum")
        if kind not in {b"IHDR", b"IDAT", b"IEND", b"PLTE", b"tRNS", b"pHYs", b"sRGB", b"gAMA", b"cHRM"}:
            errors.append(f"{name}: unreviewed PNG metadata/chunk")
        if kind == b"IHDR" and size == 13:
            dimensions = struct.unpack(">II", payload[:8])
        chunks.append(kind)
        offset = end
        if kind == b"IEND":
            if size or offset != len(content):
                errors.append(f"{name}: PNG trailing content")
            break
    if (not chunks or chunks[0] != b"IHDR" or chunks[-1] != b"IEND"
            or chunks.count(b"IHDR") != 1 or b"IDAT" not in chunks):
        errors.append(f"{name}: incomplete PNG structure")
    if dimensions != (record["width"], record["height"]):
        errors.append(f"{name}: image dimensions mismatch")
    return errors


def content_errors(name, content, media=None):
    canonical = name.removeprefix("index:")
    if media and canonical in media:
        return image_errors(name, content, media[canonical])
    errors = []
    if len(content) > 512 * 1024:
        errors.append(f"{name}: unexpectedly large public text file")
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        return errors + [f"{name}: binary/non-UTF-8 content"]
    if "\x00" in text:
        errors.append(f"{name}: binary NUL byte")
    for label, pattern in PATTERNS.items():
        if re.search(pattern, text):
            errors.append(f"{name}: {label}")
    return errors


class HTMLReferences(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.targets = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "img" and attributes.get("src"):
            self.targets.append((True, attributes["src"]))
        if attributes.get("href"):
            self.targets.append((False, attributes["href"]))


def reference_errors(root, path, text, allowed, media):
    parser = HTMLReferences()
    parser.feed(text)
    targets = [(False, target) for target in re.findall(r"\]\(([^)]+)\)", text)]
    targets += [(True, target) for target in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)]
    targets += parser.targets
    errors = []
    for is_image, target in targets:
        if not is_image and target.startswith(("https://", "#")):
            continue
        target_path = (path.parent / target.split("#")[0]).resolve()
        try:
            relative = target_path.relative_to(root.resolve()).as_posix()
        except ValueError:
            errors.append(f"{path.name}: link escapes public repository")
            continue
        if relative not in allowed:
            errors.append(f"{path.name}: link to non-public/missing path: {relative}")
        if is_image and relative not in media:
            errors.append(f"{path.name}: image is not registered local media: {target}")
    return errors


def audit(root=ROOT):
    errors = []
    manifest = json.loads((root / "public-files.json").read_text(encoding="utf-8"))
    if not isinstance(manifest, list) or len(set(manifest)) != len(manifest):
        raise ValueError("Invalid publication allowlist")
    allowed = set(manifest)
    media = load_media(root, allowed)
    for name in allowed:
        path = Path(name)
        if path.is_absolute() or ".." in path.parts or name in LOCAL_ONLY or BLOCKED_PARTS.intersection(path.parts):
            errors.append(f"Forbidden publication path: {name}")
    visible = set(git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z").decode().split("\0")) - {""}
    for name in sorted(visible - allowed):
        errors.append(f"Not on publication allowlist: {name}")
    for name in sorted(allowed):
        path = root / name
        if path.is_symlink() or root.resolve() not in path.resolve().parents:
            errors.append(f"Unsafe publication path: {name}")
            continue
        if not path.is_file():
            errors.append(f"Missing public file: {name}")
            continue
        errors += content_errors(name, path.read_bytes(), media)
        if name.endswith(".md"):
            text = path.read_text(encoding="utf-8")
            errors += reference_errors(root, path, text, allowed, media)
    # Check the index too: a clean worktree scan must not mask stale staged secrets.
    staged = set(git(root, "ls-files", "-z").decode().split("\0")) - {""}
    for name in sorted(staged & allowed):
        staged_bytes = git(root, "show", ":" + name)
        errors += content_errors("index:" + name, staged_bytes, media)
        if (root / name).is_file() and staged_bytes != (root / name).read_bytes():
            errors.append(f"{name}: staged bytes differ from audited working tree")
    for name in LOCAL_ONLY:
        if (root / name).exists():
            result = subprocess.run(["git", "-C", str(root), "check-ignore", "-q", name], capture_output=True)
            if result.returncode:
                errors.append(f"Local-only file is not ignored: {name}")
    data = load(root)
    for name, expected in render(data, root).items():
        path = root / name
        if not path.exists() or path.read_text(encoding="utf-8") != expected:
            errors.append(f"Generated file is stale: {name}")
    return errors, sorted(allowed)


def manifest_digest(root, names):
    digest = hashlib.sha256()
    for name in names:
        digest.update(name.encode() + b"\0")
        digest.update((root / name).read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def approval_errors(root, digest):
    path = root / ".local/release-approval.json"
    if not path.is_file():
        return ["Release review is absent; publication is blocked."]
    review = json.loads(path.read_text(encoding="utf-8"))
    required = ("content_review", "resource_rights_review", "repository_license_review", "destination_review", "user_publish_authorization")
    missing = [key for key in required if review.get(key) is not True]
    errors = ["Unapproved release gates: " + ", ".join(missing)] if missing else []
    if review.get("manifest_sha256") != digest:
        errors.append("Approval does not bind the current public-file digest.")
    if not isinstance(review.get("destination"), str) or not review["destination"].strip():
        errors.append("Destination has not been approved.")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ready", action="store_true", help="Also require human release approvals")
    args = parser.parse_args()
    try:
        errors, names = audit()
        if not errors:
            digest = manifest_digest(ROOT, names)
            print(f"Public candidate: {len(names)} files; sha256={digest}")
            if args.ready:
                errors += approval_errors(ROOT, digest)
        if errors:
            for error in errors:
                print("ERROR: " + error, file=sys.stderr)
            return 1
        print("Preflight passed. " + ("Approval records match; no publication performed." if args.ready else
                                      "This is NOT release approval. Use --ready to check human gates."))
        return 0
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
