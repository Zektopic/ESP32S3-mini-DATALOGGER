# Security Policy

## Supported Versions

Only the latest revision on `HEAD` of the default branch (`main`) is actively maintained. Please verify against the latest commit before reporting an issue.

## Reporting a Vulnerability or Safety Defect

Please **do not** open a public issue for security vulnerabilities or critical electrical safety defects.

Report privately via GitHub: **Security → Report a vulnerability** (Private Vulnerability Reporting) on this repository. Include:

- Affected board variant and commit hash
- Schematic sheet / PCB reference designators or reproduction steps
- Impact assessment (electrical safety, galvanic isolation, hardware integrity, or future firmware security)

You can expect an initial acknowledgement within 7 days. Confirmed issues will be addressed on a priority basis and credited in the release notes (unless you prefer anonymity).

## Scope Notes

- **Mains Electrical Safety**: The `power_module.kicad_sch` sheet includes a 230V AC mains input stage (`J501`, `F501`, `TH501`, `RV501`, `C502`, `R502`, `R503`, `FL501`, `PS502` / `HLK-5M05`). Revision 2.0 has been checked on a computer only and has not been built. A qualified person must verify creepage, clearance, fuse protection, isolation barriers and the enclosure before any board made from these designs is connected to the mains.
- **Repository Hygiene**: Never commit secrets (`.env`, Wi-Fi credentials, API keys, certificates) or KiCad lock/autosave files (`*.lck`, `#auto_saved_files#`) containing local hostnames or paths. If a secret is ever committed, rotate it immediately — removing it from history alone is not sufficient.
