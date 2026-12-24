"""Light repository checks that do not need Unreal Engine.

Checks what is staged or committed in git, not the files on disk.
Run from anywhere inside the repo: python Tools/check_repo.py
"""
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import PurePosixPath

MAX_PLAIN_BYTES = 10 * 1024 * 1024
MAX_POINTER_BYTES = 1024
LFS_HEADER = b"version https://git-lfs.github.com/spec/v1\n"
BINARY_EXTENSIONS = {
    ".uasset", ".umap", ".fbx", ".blend", ".png", ".jpg", ".jpeg", ".tga", ".exr",
    ".hdr", ".psd", ".wav", ".ogg", ".mp3", ".mp4", ".ttf", ".otf",
}
GENERATED_DIR = re.compile(
    r"^(Plugins/([^/]+/)+?)?(Binaries|DerivedDataCache|Intermediate|Saved)/", re.IGNORECASE
)
CONFLICT_MARKER = re.compile(rb"^(<{7}|>{7}) ", re.MULTILINE)


def git(*args, stdin=None):
    return subprocess.run(
        ["git", *args], input=stdin, stdout=subprocess.PIPE, check=True
    ).stdout


def tracked_files():
    """Return {path: (blob id, size)} for every regular file in the index."""
    blobs = {}
    for entry in git("ls-files", "-s", "-z").decode("utf-8").split("\0"):
        if entry:
            meta, path = entry.split("\t", 1)
            mode, blob, _stage = meta.split()
            if mode.startswith("100"):
                blobs[path] = blob
    request = "".join(f"{blob}\n" for blob in blobs.values()).encode()
    sizes = git("cat-file", "--batch-check=%(objectsize)", stdin=request).split()
    return {path: (blob, int(size)) for (path, blob), size in zip(blobs.items(), sizes)}


def read_blobs(blobs):
    """Return {blob id: content}, read through one git process."""
    unique = list(dict.fromkeys(blobs))
    output = git("cat-file", "--batch", stdin="".join(f"{b}\n" for b in unique).encode())
    contents, position = {}, 0
    for blob in unique:
        header_end = output.index(b"\n", position)
        size = int(output[position:header_end].split()[2])
        contents[blob] = output[header_end + 1 : header_end + 1 + size]
        position = header_end + size + 2
    return contents


def lfs_paths(paths):
    request = "\0".join(paths).encode("utf-8")
    fields = git("check-attr", "-z", "--stdin", "filter", stdin=request).decode("utf-8").split("\0")
    return {path for path, value in zip(fields[0::3], fields[2::3]) if value == "lfs"}


def check_descriptor(path, content, files):
    """Check that a .uproject or .uplugin parses and that its modules exist."""
    try:
        modules = json.loads(content.decode("utf-8-sig")).get("Modules", [])
        names = [module["Name"] for module in modules]
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        return [(path, f"not a valid Unreal descriptor: {error!r}")]
    source = PurePosixPath(path).parent / "Source"
    known = {PurePosixPath(p).name for p in files if PurePosixPath(p).is_relative_to(source)}
    return [
        (path, f"module '{name}' has no {name}.Build.cs under {source}/")
        for name in names
        if f"{name}.Build.cs" not in known
    ]


def find_problems():
    files = tracked_files()
    in_lfs = lfs_paths(files)
    binaries = {p for p in files if p in in_lfs or PurePosixPath(p).suffix.lower() in BINARY_EXTENSIONS}
    contents = read_blobs(
        blob
        for path, (blob, size) in files.items()
        if size <= (MAX_POINTER_BYTES if path in binaries else MAX_PLAIN_BYTES)
    )
    problems = []
    by_lowercase = defaultdict(list)

    for path, (blob, size) in files.items():
        by_lowercase[path.lower()].append(path)
        extension = PurePosixPath(path).suffix.lower()

        if GENERATED_DIR.match(path):
            problems.append((path, "generated folder, remove it with: git rm -r --cached"))
            continue

        if path in binaries:
            is_pointer = contents.get(blob, b"").startswith(LFS_HEADER)
            if size and not is_pointer:
                fix = (
                    "run: git lfs install, then git add --renormalize on it"
                    if path in in_lfs
                    else f"add this exact spelling to .gitattributes first: *{PurePosixPath(path).suffix}"
                )
                problems.append((path, f"binary file is not in Git LFS, {fix}"))
            continue

        if size > MAX_PLAIN_BYTES:
            problems.append((path, f"{size / 1024 / 1024:.0f} MB file is not in Git LFS"))
            continue

        content = contents[blob]
        if CONFLICT_MARKER.search(content):
            problems.append((path, "contains leftover merge conflict markers"))
        elif extension in {".uproject", ".uplugin"}:
            problems.extend(check_descriptor(path, content, files))

    for paths in by_lowercase.values():
        if len(paths) > 1:
            problems.append((paths[0], f"same name as {paths[1]} on Windows, rename one"))

    projects = [path for path in files if path.lower().endswith(".uproject")]
    if len(projects) > 1:
        problems.append((projects[1], f"second Unreal project, {projects[0]} already exists"))

    return len(files), problems


def main():
    count, problems = find_problems()
    for path, message in problems:
        print(f"FAIL {path}: {message}")
    print(f"{count} files checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
