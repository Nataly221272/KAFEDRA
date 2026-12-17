"""Build a self-contained GitHub Pages directory from synthetic data only."""
import base64
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile, ZIP_DEFLATED

from make_demo import generate
from preview import read_demo

VERSION = "0.27.7"
INTEGRITY = "RUSVJlhQdfWfgO9hVHCiXoG+nVZQRS5D9FzgpLJ/VcgGBLSAKoPL8kTiOikxbHQm1kRISeWUBdulEgO26qpSRA=="
ROOT = Path(__file__).resolve().parent


def runtime(dest):
    url = f"https://registry.npmjs.org/pyodide/-/pyodide-{VERSION}.tgz"
    archive = urlopen(url, timeout=90).read()
    if hashlib.sha512(archive).digest() != base64.b64decode(INTEGRITY):
        raise ValueError("Pyodide archive checksum mismatch")
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for name in ("pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm",
                     "pyodide-lock.json", "python_stdlib.zip"):
            (dest / name).write_bytes(tar.extractfile("package/" + name).read())
    license_url = f"https://raw.githubusercontent.com/pyodide/pyodide/{VERSION}/LICENSE"
    (dest / "LICENSE").write_bytes(urlopen(license_url, timeout=30).read())
    packages = json.loads((dest / "pyodide-lock.json").read_bytes())["packages"]
    for key in ("lxml", "typing-extensions"):
        item = packages[key]
        name = item["file_name"]
        url = f"https://cdn.jsdelivr.net/pyodide/v{VERSION}/full/{name}"
        data = urlopen(url, timeout=90).read()
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(name)
        (dest / name).write_bytes(data)


def build(dest):
    dest.mkdir(parents=True)
    (dest / ".nojekyll").touch()
    for name in ("index.html", "schedule.js", "style.css", "worker.js"):
        shutil.copyfile(ROOT / "web" / name, dest / name)
    html = dest / "index.html"
    html.write_text(html.read_text(encoding="utf8").replace(
        '<html lang="ru">', '<html lang="ru" data-pages>'), encoding="utf8")
    generate(dest / "demo")
    (dest / "schedule.json").write_text(json.dumps(read_demo(dest / "demo"),
                                         ensure_ascii=False), encoding="utf8")
    runtime(dest)
    with TemporaryDirectory() as tmp, ZipFile(dest / "importer.zip", "w", ZIP_DEFLATED) as out:
        subprocess.run([sys.executable, "-m", "pip", "download", "--only-binary=:all:",
                        "--no-deps", "-d", tmp, "openpyxl==3.1.5", "et-xmlfile==2.0.0",
                        "python-docx==1.2.0"], check=True)
        for wheel in Path(tmp).glob("*.whl"):
            with ZipFile(wheel) as src:
                for name in src.namelist():
                    out.writestr(name, src.read(name))
        for name in ("importer.py", "workload.py"):
            out.write(ROOT / name, name)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
