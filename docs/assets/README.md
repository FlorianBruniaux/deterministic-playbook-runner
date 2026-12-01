# Infographic sources

The EN and FR diagrams describe the same implemented flow: structured contract,
reviewed version-bound approval, broker-controlled effects, host-owned receipts
and final verification. The worker request path is distinct from the host
proof path. Scope is local files on macOS with a trusted host.

Visible wording is defined in `COPY` in `scripts/generate-infographic.py`,
based on [the architecture](../architecture.md) and [trust boundary](../SECURITY.md).
No unsupported cloud capability or universal guarantee appears in the diagram.
Colors are in `identity.json`. Arial/system font fallback is used, with no
third-party fonts bundled. Images and original source use the project MIT license.

From the repository root:

```sh
python3 scripts/generate-infographic.py
npm ci --ignore-scripts
npm run render:infographic
```

The generator and renderer resolve their paths from their own files, so they
also work when invoked from another directory. Node and resvg are build-time
image tools only. They are not dependencies of the Python CLI. The committed
SVG and PNG files let users read the diagrams without any build tools. Fonts
can differ across operating systems; use the committed PNG for the reviewed
rendering.
