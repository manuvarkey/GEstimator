"""Renderer-only child process entry; normal backend startup avoids native PDF imports."""

import os
import sys
from pathlib import Path


def main(arguments):
    """Run the installed WeasyPrint CLI using libraries embedded in the sidecar."""
    if getattr(sys, "frozen", False):
        fonts = Path(sys._MEIPASS, "etc", "fonts")
        if fonts.is_dir():
            os.environ["FONTCONFIG_PATH"] = str(fonts)
    # This import is intentionally confined to the disposable rendering process.
    from weasyprint.__main__ import main as weasyprint_main

    weasyprint_main(arguments)
