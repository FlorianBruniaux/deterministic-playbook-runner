# Contributing

DPR is an alpha for local file contracts and a trusted host with confined
workers. Read the [architecture](docs/architecture.md) and
[security model](docs/SECURITY.md) before proposing a new effect or authority.

## Development

Use a source checkout and the supported macOS/Homebrew interpreter:

```sh
DPR_PYTHON=/opt/homebrew/bin/python3
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" -m unittest discover -s tests -v
```

Add a behavioral regression test before changing a boundary. Use literal,
hand-checked expected results and actual controlled file operations. A skipped
or unattempted injection must not be reported as a successful protection test.

New actions require a closed argument schema, separately implemented
postconditions, success/failure/partial-effect tests and a reconciliation
policy. No dynamic Python imports or unrestricted shell operation in plans.
Review worker access and update the [operation reference](docs/playbook-format.md).
A trusted code change invalidates existing approvals by design.

## Pull requests

Explain the concrete trigger, the resulting behavior, the tests actually run
and any evidence limits. Keep changes scoped. Do not include `.dpr/`, host keys,
account authentication, signed local bundles, personal paths, raw model logs,
or private audit working notes. Generated SVG/PNG assets should include their
regeneration source. Update CHANGELOG.md for behavior or documentation changes.

Report sensitive vulnerabilities through the [security policy](SECURITY.md).
Code and original contributions use the [MIT License](LICENSE).
