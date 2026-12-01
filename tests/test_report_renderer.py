"""Bundled renderer discovery and pinned Windows payload publication boundaries."""

import hashlib
import io
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from modern import bundle_report_renderer
from modern.backend.reporting import pdf


class ReportRenderer(unittest.TestCase):
    """Keep renderer-only child invocation separate from the JSON backend protocol."""

    def test_frozen_backend_discovers_itself_and_exports_with_restricted_protocols(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            executable = root / "backend"
            executable.touch()

            def run(command, **options):
                self.assertEqual(command[:2], [str(executable.resolve()), "--report-renderer"])
                self.assertEqual(command[command.index("--allowed-protocols") + 1], "data")
                self.assertIn("--fail-on-http-errors", command)
                self.assertEqual(options["input"], b"<p>Report</p>")
                Path(command[-1]).write_bytes(b"%PDF-1.7\nTest")
                return subprocess.CompletedProcess(command, 0)

            with (
                patch.object(pdf.sys, "frozen", True, create=True),
                patch.object(pdf.sys, "_MEIPASS", str(root), create=True),
                patch.object(pdf.sys, "executable", str(executable)),
                patch.object(pdf.shutil, "which", return_value=None),
                patch.object(pdf.subprocess, "run", side_effect=run) as launch,
            ):
                renderer = pdf.find_renderer()
                self.assertEqual(renderer, executable.resolve())
                launch.assert_not_called()
                data, diagnostics = pdf.render_pdf("<p>Report</p>", renderer)
                launch.assert_called_once()
                self.assertTrue(data.startswith(b"%PDF-"))
                self.assertEqual(diagnostics, "")

    def test_embedded_windows_onedir_precedes_the_backend_and_system_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = root / "report-renderer" / "weasyprint.exe"
            renderer.parent.mkdir()
            renderer.touch()
            with (
                patch.object(pdf.sys, "platform", "win32"),
                patch.object(pdf.sys, "frozen", True, create=True),
                patch.object(pdf.sys, "_MEIPASS", str(root), create=True),
                patch.object(pdf.sys, "executable", str(root / "backend.exe")),
                patch.object(pdf.shutil, "which", return_value="untrusted-path-candidate"),
                patch.object(pdf.subprocess, "run") as launch,
            ):
                self.assertEqual(pdf.find_renderer(), renderer.resolve())
                launch.assert_not_called()

    def test_renderer_launch_failure_reports_an_export_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = root / "weasyprint"
            renderer.touch()
            with (
                patch.object(pdf.sys, "frozen", False, create=True),
                patch.object(pdf.sys, "platform", "linux"),
                patch.object(pdf.sys, "executable", str(root / "python")),
                patch.object(pdf.shutil, "which", return_value=None),
                patch.object(
                    pdf.subprocess, "run", side_effect=FileNotFoundError("Renderer executable disappeared")
                ) as launch,
            ):
                self.assertEqual(pdf.find_renderer(), renderer.resolve())
                launch.assert_not_called()
                with self.assertRaisesRegex(RuntimeError, "Could not start WeasyPrint"):
                    pdf.render_pdf("<p>Report</p>", renderer)
                launch.assert_called_once()

    def test_windows_renderer_install_preserves_discovery_and_support_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            executable = root / "Scripts" / "python.exe"
            executable.parent.mkdir()
            executable.touch()
            (executable.parent / "weasyprint.exe").touch()
            source = root / "onedir"
            support = source / "_internal"
            support.mkdir(parents=True)
            (source / "weasyprint.exe").touch()
            (support / "native.dll").write_bytes(b"native dependency")
            with (
                patch.object(pdf.sys, "executable", str(executable)),
                patch.object(pdf.sys, "platform", "win32"),
                patch.object(pdf.shutil, "which", return_value=None),
                patch.object(bundle_report_renderer, "windows_renderer", return_value=source),
            ):
                bundle_report_renderer.install_windows_renderer()
                renderer = pdf.find_renderer()
            self.assertEqual(renderer, (executable.parent / "report-renderer" / "weasyprint.exe").resolve())
            self.assertEqual((renderer.parent / "_internal" / "native.dll").read_bytes(), b"native dependency")

    def test_windows_archive_keeps_support_files_and_cached_bytes_are_verified(self):
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as archive:
            archive.writestr("LICENSE", b"Upstream BSD license")
            archive.writestr("onedir/weasyprint/weasyprint.exe", b"renderer")
            archive.writestr("onedir/weasyprint/_internal/native.dll", b"native dependency")
        data = payload.getvalue()
        with tempfile.TemporaryDirectory() as directory:
            with (
                patch.object(bundle_report_renderer, "WINDOWS_SHA256", hashlib.sha256(data).hexdigest()),
                patch.object(
                    bundle_report_renderer.urllib.request, "urlopen", return_value=io.BytesIO(data)
                ) as download,
            ):
                renderer = bundle_report_renderer.windows_renderer(directory)
                self.assertEqual((renderer / "_internal/native.dll").read_bytes(), b"native dependency")
                self.assertEqual((renderer / "LICENSE").read_bytes(), b"Upstream BSD license")
                bundle_report_renderer.windows_renderer(directory)
                self.assertEqual(download.call_count, 1)
            archive = Path(directory, "weasyprint-windows-onedir.zip")
            archive.write_bytes(b"corrupt cached archive")
            with patch.object(
                bundle_report_renderer.urllib.request, "urlopen", return_value=io.BytesIO(b"bad download")
            ):
                with self.assertRaisesRegex(ValueError, "checksum"):
                    bundle_report_renderer.windows_renderer(directory)
            self.assertFalse(archive.with_suffix(".download").exists())
