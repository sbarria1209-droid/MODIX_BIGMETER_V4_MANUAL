from pathlib import Path
import hashlib
import io
import json
import shutil
import urllib.request
import zipfile

ROOT = Path.cwd()
VERSION = "v1.0.1"
RELEASE = f"https://github.com/sbarria1209-droid/MODIX_BIGMETER_V4_MANUAL/releases/download/{VERSION}/"
WEB_ZIP = "MODIX_BIGMETER_V4_WEB_GitHubPages.zip"
WEB_SHA = "a7dd2eebbd140668dcf0ba407b2443d08298b98dd5f93360059a50ee767f2b71"
GENERAL_ZIP = "MODIX_BIGMETER_V4_MANUAL_INTERACTIVO_V1.0.zip"
GENERAL_SHA = "5162374d3345b5bfdaa59fd5812bd3ea8a454d4082e4596c80f2fac8b6b20a6d"
PDF = "Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf"
PDF_SHA = "775e5ab39a6acd9ac26e5e8ee0572ed9744180ad0ec672eb60c379162e8778c0"
FOLDERS = ["assets", "data", "descargas", "documentos"]
FILES = ["Manual-Modix-BigMeter-V4.html", "index.html", ".nojekyll"]
MANIFEST = ROOT / "documentos" / "actualizacion.json"
HISTORY = ROOT / "documentos" / "HISTORIAL_ACTUALIZACIONES.md"
expected = {"release": VERSION, "web_sha256": WEB_SHA, "general_sha256": GENERAL_SHA, "pdf_sha256": PDF_SHA}

def download(name, digest):
    with urllib.request.urlopen(RELEASE + name, timeout=180) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != digest:
        raise RuntimeError("Archivo distinto al entregado por el usuario: " + name)
    return payload

current = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
if current != expected or not (ROOT / FILES[0]).exists():
    with zipfile.ZipFile(io.BytesIO(download(WEB_ZIP, WEB_SHA))) as archive:
        incoming = set()
        for item in archive.infolist():
            target = (ROOT / item.filename).resolve()
            if not target.is_relative_to(ROOT.resolve()):
                raise RuntimeError("Ruta de ZIP no permitida")
            parts = Path(item.filename).parts
            if not parts or (parts[0] not in FOLDERS and item.filename not in FILES):
                raise RuntimeError("Archivo inesperado en el paquete web: " + item.filename)
            if not item.is_dir():
                incoming.add(item.filename)
        preserved = {
            f"documentos/{PDF}",
            "documentos/actualizacion.json",
            "documentos/HISTORIAL_ACTUALIZACIONES.md",
        }
        for folder in FOLDERS:
            managed = (ROOT / folder).resolve()
            if not managed.is_relative_to(ROOT.resolve()):
                raise RuntimeError("Carpeta administrada fuera del repositorio")
            if managed.exists():
                for old_file in managed.rglob("*"):
                    if old_file.is_file():
                        relative = old_file.relative_to(ROOT).as_posix()
                        if relative not in incoming and relative not in preserved:
                            old_file.unlink()
        archive.extractall(ROOT)
    with zipfile.ZipFile(io.BytesIO(download(GENERAL_ZIP, GENERAL_SHA))) as archive:
        payload = archive.read("MODIX_BIGMETER_V4_MANUAL/05_PDF/" + PDF)
    if hashlib.sha256(payload).hexdigest() != PDF_SHA:
        raise RuntimeError("El PDF no coincide con la nueva versión")
    (ROOT / "documentos" / PDF).write_bytes(payload)
    MANIFEST.write_text(json.dumps(expected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    history = HISTORY.read_text(encoding="utf-8") if HISTORY.exists() else "# Historial de actualizaciones\n\n## v1.0\nPublicación inicial del manual web.\n"
    if "## v1.0.1" not in history:
        history += "\n## v1.0.1 — 2026-12-04\nActualización del paquete web y del PDF con los archivos corregidos entregados por el usuario. El enlace público permanece igual. Ambos ZIP originales se conservan en la publicación v1.0.1; la publicación v1.0 permanece disponible.\n"
    HISTORY.write_text(history, encoding="utf-8")

(ROOT / "README.md").write_text("""# Manual Modix BIG-Meter V4

**[ABRIR EL MANUAL COMPLETO EN LÍNEA](https://sbarria1209-droid.github.io/MODIX_BIGMETER_V4_MANUAL/Manual-Modix-BigMeter-V4.html)**

Acceso público al manual interactivo, sin descargar archivos ni iniciar sesión.

Actualización publicada: **v1.0.1 — 4 de diciembre de 2026**. El enlace público se conserva.

Las carpetas `assets/`, `data/`, `descargas/` y `documentos/` contienen los recursos del manual.
La guía resumida actualizada está en `documentos/Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf`.

Los dos ZIP originales de esta actualización están en [la publicación v1.0.1](https://github.com/sbarria1209-droid/MODIX_BIGMETER_V4_MANUAL/releases/tag/v1.0.1).
La versión anterior permanece en [v1.0](https://github.com/sbarria1209-droid/MODIX_BIGMETER_V4_MANUAL/releases/tag/v1.0).
""", encoding="utf-8")

site = ROOT / "_site"
site.mkdir(exist_ok=True)
for name in FOLDERS + FILES:
    source = ROOT / name
    if source.is_dir():
        shutil.copytree(source, site / name, dirs_exist_ok=True)
    else:
        shutil.copy2(source, site / name)
print("Manual Modix actualizado a " + VERSION + " con el mismo enlace público.")
