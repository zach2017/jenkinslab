import io
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import source
import build

def archive():
    # A small metadata fixture for the verifier. It cannot be run as an image.
    with tarfile.open("image.tar", "w") as tar:
        for name, raw in [
            ("manifest.json", json.dumps([dict(RepoTags=["docker.io/lab/hello:1.0.0"],
                                              Config="config.json", Layers=["data"])]).encode()),
            ("config.json", b'{"config":{"Labels":{"org.opencontainers.image.version":"1.0.0"}}}'),
            ("data", b"fixture")
        ]:
            entry = tarfile.TarInfo(name)
            entry.size = len(raw)
            tar.addfile(entry, io.BytesIO(raw))

class Sources(unittest.TestCase):
    def test_urls(self):
        self.assertEqual(source.resolve("github:Org/config/main/ci/jobs.env"),
                         "https://raw.githubusercontent.com/Org/config/main/ci/jobs.env")
        self.assertEqual(source.resolve("https://example.org/jobs.env"), "https://example.org/jobs.env")
        for bad in ["http://example.org/x", "github:org/repo/main/../x", "https://user:pass@host/f", "https://host/x -Dflag"]:
            with self.assertRaises(ValueError):
                source.resolve(bad)

    def test_workspace(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "jobs.env"
            path.write_text("LAB_X=a=b\n")
            self.assertEqual(source.read_repo(folder, "jobs.env"), {"LAB_X": "a=b"})
            (path.parent / "link").symlink_to(path)
            for name in ["../jobs.env", "/etc/passwd", "link"]:
                with self.assertRaises(ValueError):
                    source.read_repo(folder, name)
            for bad in ["LAB_X=$(id)", "PATH=x", "LAB_A=a\nLAB_A=b", "LAB_X="+"x"*17000]:
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    source.read_repo(folder, "jobs.env")

class Image(unittest.TestCase):
    def setUp(self):
        self.env = source.read_repo(Path(__file__).resolve().parents[1], "chart/jobs.env")
        self.env.update(LAB_BASE_IMAGE="docker.io/library/alpine", LAB_BASE_VERSION="3.22",
                        LAB_IMAGE_REF="lab/hello", LAB_IMAGE_VERSION="1.0.0")

    def test_invalid_tags(self):
        for key, value in [("LAB_BASE_IMAGE", "bad;echo"), ("LAB_IMAGE_REF", "x,push=true"),
                           ("LAB_IMAGE_VERSION", "1:2"), ("LAB_BASE_VERSION", "")]:
            with self.assertRaises(ValueError):
                build.settings({**self.env, key: value})

    def test_build_and_archive(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, self.env):
            old = os.getcwd()
            try:
                os.chdir(folder)
                with patch("build.subprocess.run", side_effect=lambda *a, **kw: archive()) as call:
                    build.main()
                    cmd = call.call_args.args[0]
                    for opt in ["build-arg:BASE_IMAGE=docker.io/library/alpine", "build-arg:BASE_VERSION=3.22",
                                "build-arg:IMAGE_VERSION=1.0.0", "type=docker,name=lab/hello:1.0.0,dest=image.tar"]:
                        self.assertIn(opt, cmd)
                self.assertEqual(json.loads(Path("image.json").read_text())["base"], "docker.io/library/alpine:3.22")
                with self.assertRaises(ValueError):
                    build.verify("image.tar", "lab/hello:other", "1.0.0")
                with self.assertRaises(ValueError):
                    build.verify("image.tar", "lab/hello:1.0.0", "wrong")
            finally:
                os.chdir(old)
