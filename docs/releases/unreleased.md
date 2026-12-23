# Unreleased changes

- The bundled DSR 2023 Civil library includes CPWD correction slips through CS 12 (4 August 2026) and applies OM 02-E. Item 5.48.3 uses ₹646.90/m³, in line with its two converted sub-analyses.
- Standard schedule imports keep the library’s stored rate. MCP clients that previously relied on automatic recalculation can set `rate_mode` to `recalculate`. The import reports any difference between the stored and calculated figures.
- Check the item remarks before recalculating if your estimate must follow the adjusted schedule. For example, DSR 2023 item 22.27A.2 has a stored rate of ₹2,807.40/m² and a calculated rate of ₹3,134.45/m² because of arithmetic in the published correction slip. Both rates are recorded in the item’s remarks.

See the [user manual](../manual/README.md) and the [DSR 2023 amendment notes](<../../spreadsheets/DSR2023/rev 1/README.md>).
