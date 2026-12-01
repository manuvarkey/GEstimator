"""PyInstaller entry point (absolute import required for frozen execution)."""

import sys

if sys.argv[1:2] == ["--report-renderer"]:
    from modern.backend.report_renderer import main

    main(sys.argv[2:])
else:
    from modern.backend.__main__ import main

    main()
