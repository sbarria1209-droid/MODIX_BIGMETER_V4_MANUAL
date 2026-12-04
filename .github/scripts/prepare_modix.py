from pathlib import Path
import hashlib
import io
import shutil
import urllib.request
import zipfile

ROOT = Path.cwd()
RELEASE = "https://github.com/sbarria1209-droid/MODIX_BIGMETER_V4_MANUAL/releases/download/v1.0/"
WEB_ZIP = "MODIX_BIGMETER_V4_WEB_GitHubPages.zip"
WEB_SHA = "d83623bc10d7017af5e5a81590c79be6fcf7a29d53b33ac3892cf67b45c9ab4c"
PDF = "Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf"
PDF_SHA = "5793610b95e39490e2863fb07b0ed9fe26e00599c9ebab09429c5a545046b3b7"
FOLDERS = ["assets", "data", "descargas", "documentos"]
FILES = ["Manual-Modix-BigMeter-V4.html", "index.html", ".nojekyll"]

def download(name, expected):
    with urllib.request.urlopen(RELEASE + name, timeout=120) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != expected:
        raise RuntimeError("Archivo distinto al original: " + name)
    return payload

if not (ROOT / "Manual-Modix-BigMeter-V4.html").exists():
    with zipfile.ZipFile(io.BytesIO(download(WEB_ZIP, WEB_SHA))) as archive:
        for item in archive.infolist():
            target = (ROOT / item.filename).resolve()
            if not target.is_relative_to(ROOT.resolve()):
                raise RuntimeError("Ruta de ZIP no permitida")
            if item.filename.startswith(".github/") or item.filename.startswith(".git/"):
                raise RuntimeError("Ruta de ZIP no permitida")
        archive.extractall(ROOT)
pdf_path = ROOT / "documentos" / PDF
if not pdf_path.exists():
    pdf_path.write_bytes(download(PDF, PDF_SHA))

(ROOT / "README.md").write_text("""# Manual Modix BIG-Meter V4

**[ABRIR EL MANUAL COMPLETO EN LÍNEA](https://sbarria1209-droid.github.io/MODIX_BIGMETER_V4_MANUAL/Manual-Modix-BigMeter-V4.html)**

Acceso público al manual interactivo, sin descargar archivos ni iniciar sesión.

Las carpetas `assets/`, `data/`, `descargas/` y `documentos/` contienen los recursos del manual.

La guía resumida original está en `documentos/Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf`.
Los archivos originales se conservan en Releases. Se mantienen los avisos y atribuciones del material.
""", encoding="utf-8")
site = ROOT / "_site"
site.mkdir(exist_ok=True)
for name in FOLDERS + FILES:
    source = ROOT / name
    if source.is_dir():
        shutil.copytree(source, site / name, dirs_exist_ok=True)
    else:
        shutil.copy2(source, site / name)
print("Sitio Modix preparado con sus recursos y PDF original.")
