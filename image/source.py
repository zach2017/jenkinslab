"""Resolve administrator-selected URLs or read a strict file from a Git checkout."""
from pathlib import Path
import re
import sys
import os

LOCAL = "http://env-app:8080/jobs.env"

def resolve(source):
    if source == LOCAL:
        return source
    if source.startswith("github:"):
        parts = source[7:].split("/")
        if len(parts) < 4 or not all(re.fullmatch(r"[A-Za-z0-9_.-]+", x) and x not in (".", "..") for x in parts):
            raise ValueError("Use github:OWNER/REPOSITORY/REF/path/to/jobs.env")
        source = "https://raw.githubusercontent.com/" + "/".join(parts)
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+(?::[0-9]{1,5})?/[A-Za-z0-9_./-]+", source):
        raise ValueError("Use HTTPS, github:OWNER/REPO/REF/path or repo:relative/path")
    return source

def read_repo(root, name):
    if not re.fullmatch(r"[A-Za-z0-9_./-]+", name) or any(x in ("", ".", "..") for x in name.split("/")):
        raise ValueError("Use a relative file path without traversal")
    path = Path(root).resolve(strict=True)
    for part in name.split("/"):
        path = path / part
        if path.is_symlink():
            raise ValueError("Symlinks are not accepted")
    if not path.is_file():
        raise ValueError("Missing environment file")
    with path.open("rb") as stream:
        raw = stream.read(16385)
    if len(raw) > 16384:
        raise ValueError("File exceeds 16 KiB")
    result = {}
    for i, line in enumerate(raw.decode("utf-8").replace("\r\n", "\n").split("\n"), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition("=")
        if (not sep or not re.fullmatch(r"LAB_[A-Z][A-Z0-9_]{0,59}", key)
                or not re.fullmatch(r"[a-zA-Z0-9_./:@,= +%-]{1,512}", value)
                or key in result or len(result) >= 64):
            raise ValueError(f"Invalid or duplicate variable on line {i}")
        result[key] = value
    if not result:
        raise ValueError("No variables found")
    return result

if __name__ == "__main__":
    try:
        arg = sys.argv[1]
        if arg.startswith("repo:"):
            for key, value in read_repo(os.environ.get("JOB_REPO_ROOT", "."), arg[5:]).items():
                print(key + "=" + value)
        else:
            print(resolve(arg))
    except (IndexError, ValueError, OSError) as error:
        sys.exit(str(error))
