"""Fail package builds when the frozen backend cannot export PDF without a host CLI."""

import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path
from threading import Timer


def stop_process(process):
    """Reap the bootloader and renderer children if a package check stalls."""
    if process.poll() is not None:
        return
    if os.name == "nt":
        taskkill = Path(os.environ["SystemRoot"], "System32", "taskkill.exe")
        subprocess.run(
            [str(taskkill), "/PID", str(process.pid), "/T", "/F"], capture_output=True, timeout=10, check=False
        )
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def check(executable):
    """Exercise report capture and PDF publication from an isolated working directory."""
    with tempfile.TemporaryDirectory(prefix="gestimator-bundle-check-") as directory:
        root = Path(directory)
        environment = {
            key: value
            for key, value in os.environ.items()
            if key
            not in (
                "PYTHONPATH",
                "PYTHONHOME",
                "LD_LIBRARY_PATH",
                "WEASYPRINT_DLL_DIRECTORIES",
                "FONTCONFIG_PATH",
                "FONTCONFIG_FILE",
            )
        }
        environment.update(
            PATH=directory,
            XDG_CONFIG_HOME=str(root / "config"),
            XDG_DATA_HOME=str(root / "data"),
            GESTIMATOR_AUTO_DATABASES="0",
            GESTIMATOR_LOG_LEVEL="WARNING",
        )
        with (root / "backend.log").open("w+") as diagnostics:
            process = subprocess.Popen(
                [str(Path(executable).resolve())],
                cwd=root,
                env=environment,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=diagnostics,
                text=True,
                encoding="utf-8",
                start_new_session=os.name != "nt",
            )
            sequence = 0
            watchdog = Timer(150, stop_process, args=(process,))
            watchdog.start()

            def call(method, params=None):
                nonlocal sequence
                sequence += 1
                process.stdin.write(json.dumps(dict(id=str(sequence), method=method, params=params or {})) + "\n")
                process.stdin.flush()
                while line := process.stdout.readline():
                    response = json.loads(line)
                    if "event" in response:
                        continue
                    if "error" in response:
                        raise RuntimeError(f"Bundled {method}: {response['error']}")
                    return response["result"]
                raise RuntimeError("Bundled backend exited before returning a report response")

            try:
                call("project.new")
                revision = call("state")["revision"]
                specification = dict(title="Bundled PDF check", sections=[dict(id="schedule", kind="schedule")])
                arguments = dict(revision=revision, specification=specification)
                # Verify both standard-cover assets before testing the custom cover.
                if 'class="cover"' not in call("report.preview", arguments)["html"]:
                    raise RuntimeError("Bundled standard cover is unavailable")
                workbook = root / "report.xlsx"
                call("report.export", dict(**arguments, format="xlsx", path=str(workbook)))
                if not workbook.read_bytes().startswith(b"PK\x03\x04"):
                    raise RuntimeError("Bundled standard workbook cover is unavailable")
                source = (
                    "<h1>{{ title }}</h1>"
                    '<p><span style="color:#174e67;background-color:#fff2ae;font-size:16pt">Report editor check</span></p>'
                    '<table><tbody><tr><td style="border:2px solid #174e67">Item</td></tr></tbody></table>'
                    '<hr style="border:0;border-top:1px dashed currentcolor">'
                )
                if call("report.editor.visual", dict(source=source)) != source:
                    raise RuntimeError("Bundled rich text validation is unavailable")
                specification["facing_template"] = source
                preview = call("report.preview", arguments)
                if "data:font/woff2;base64," not in preview["html"]:
                    raise RuntimeError("Bundled report fonts are unavailable")
                destination = root / "report.pdf"
                result = call("report.export", dict(**arguments, format="pdf", path=str(destination)))
                if not destination.read_bytes().startswith(b"%PDF-") or result["warnings"]:
                    raise RuntimeError(f"Bundled PDF export failed: {result}")
                call("shutdown")
                process.stdin.close()
                process.wait(timeout=10)
                if process.returncode:
                    raise RuntimeError(f"Bundled backend exited with {process.returncode}")
            except Exception:
                stop_process(process)
                process.wait()
                diagnostics.seek(0)
                print(diagnostics.read(), file=sys.stderr)
                raise
            finally:
                watchdog.cancel()
                process.stdout.close()
                if not process.stdin.closed:
                    process.stdin.close()
        print("Bundled PDF export passed with no renderer on PATH.")


if __name__ == "__main__":
    check(sys.argv[1])
