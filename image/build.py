"""Create and verify a Docker-loadable archive. No shell evaluation or registry push."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile

def settings(env):
    names = ("LAB_BASE_IMAGE", "LAB_BASE_VERSION", "LAB_IMAGE_REF", "LAB_IMAGE_VERSION")
    base, tag, output, version = [env.get(key, "") for key in names]
    # Scope the demonstration to public Docker Hub references and tag-safe names.
    component = r"[a-z0-9]+(?:[._-][a-z0-9]+)*"
    for ref in (base, output):
        if len(ref) > 240 or not re.fullmatch(fr"(?:docker\.io/)?{component}(?:/{component})?", ref):
            raise ValueError("Expected a Docker Hub image name without a tag or digest")
        if "/" in ref and "." in ref.split("/")[0] and not ref.startswith("docker.io/"):
            raise ValueError("Only Docker Hub is supported in this sample")
    for value in (tag, version):
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}", value):
            raise ValueError("Invalid image version")
    return base, tag, output, version

def canonical(ref):
    ref = ref.removeprefix("docker.io/")
    return ref if "/" in ref else "library/" + ref

def verify(path, expected, version):
    with tarfile.open(path, "r:*") as archive:
        def load(name):
            entry = archive.getmember(name)
            if not entry.isfile() or entry.size > 2097152:
                raise ValueError("Invalid archive metadata")
            return json.load(archive.extractfile(entry))
        manifest, = load("manifest.json")
        if canonical(expected) not in [canonical(r) for r in manifest["RepoTags"]]:
            raise ValueError("Unexpected output tag")
        config = load(manifest["Config"])["config"]
        if config["Labels"]["org.opencontainers.image.version"] != version:
            raise ValueError("Incorrect version label")
        if not manifest["Layers"] or not all(archive.getmember(n).isfile() for n in manifest["Layers"]):
            raise ValueError("Missing layers")

def main():
    base, tag, output, version = settings(os.environ)
    image = output + ":" + version
    ctx = str(Path(__file__).resolve().parent / "context")
    dest = Path("image.tar")
    dest.unlink(missing_ok=True)
    print(f"Building {image} from {base}:{tag}", flush=True)
    subprocess.run(["buildctl", "build", "--frontend", "dockerfile.v0",
                    "--local", "context=" + ctx, "--local", "dockerfile=" + ctx,
                    "--opt", "build-arg:BASE_IMAGE=" + base,
                    "--opt", "build-arg:BASE_VERSION=" + tag,
                    "--opt", "build-arg:IMAGE_VERSION=" + version,
                    "--output", f"type=docker,name={image},dest=image.tar"], check=True)
    verify(dest, image, version)
    digest = hashlib.sha256()
    with dest.open("rb") as stream:
        for data in iter(lambda: stream.read(1048576), b""):
            digest.update(data)
    Path("SHA256SUMS").write_text(digest.hexdigest() + "  image.tar\n")
    Path("image.json").write_text(json.dumps(dict(image=image, base=base+":"+tag, sha256=digest.hexdigest()), indent=2))
    print(f"IMAGE_OK {image} FROM {base}:{tag}")

if __name__ == "__main__":
    main()
