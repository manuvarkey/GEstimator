"""Pinned Windows renderer asset; Linux uses the sidecar's embedded WeasyPrint CLI."""

import hashlib
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

WINDOWS_URL = "https://github.com/Kozea/WeasyPrint/releases/download/v70.0/weasyprint-windows-onedir.zip"
WINDOWS_SHA256 = "ab1151f210b4e6bb7aa7a79e91a67e8ddb760094c107bfda55241b6aaefe7d53"


def verify_native_libraries(executable):
    """Reject Linux bundles whose successful smoke test could rely on host libraries."""
    # PyInstaller is a build dependency, not needed when testing archive download helpers.
    from PyInstaller.archive.readers import CArchiveReader

    names = {Path(name).name for name in CArchiveReader(executable).toc}
    required = ("libpango-1.0.so", "libpangoft2-1.0.so", "libharfbuzz.so", "libharfbuzz-subset.so", "libfontconfig.so")
    missing = [library for library in required if not any(name.startswith(library + ".") for name in names)]
    if missing:
        raise RuntimeError("Renderer native libraries missing from sidecar: " + ", ".join(missing))


def windows_renderer(directory):
    """Cache a checksum-verified upstream archive and retain its complete support tree."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    archive = directory / "weasyprint-windows-onedir.zip"
    if not archive.is_file() or hashlib.sha256(archive.read_bytes()).hexdigest() != WINDOWS_SHA256:
        partial = archive.with_suffix(".download")
        try:
            with urllib.request.urlopen(WINDOWS_URL, timeout=120) as response, partial.open("wb") as output:
                shutil.copyfileobj(response, output)
            if hashlib.sha256(partial.read_bytes()).hexdigest() != WINDOWS_SHA256:
                raise ValueError("Windows WeasyPrint archive checksum does not match the pinned release")
            partial.replace(archive)
        finally:
            partial.unlink(missing_ok=True)
    extracted = directory / "windows-renderer"
    if extracted.exists():
        shutil.rmtree(extracted)
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(extracted)
    executables = list(extracted.rglob("weasyprint.exe"))
    if len(executables) != 1 or not (executables[0].parent / "_internal").is_dir():
        raise ValueError("Windows renderer must include weasyprint.exe and its _internal support directory")
    shutil.copy2(extracted / "LICENSE", executables[0].parent / "LICENSE")
    return executables[0].parent


def install_windows_renderer():
    """Install the pinned renderer beside Python for Windows integration tests."""
    destination = Path(sys.executable).parent / "report-renderer"
    with tempfile.TemporaryDirectory() as directory:
        shutil.copytree(windows_renderer(directory), destination)


if __name__ == "__main__":
    install_windows_renderer()
