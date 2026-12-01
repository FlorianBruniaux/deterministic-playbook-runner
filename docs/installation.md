# Installation and platform requirements

DPR 0.1 is a source-first alpha. No PyPI package, release archive or hosted
service is provided. Runtime code uses only the Python standard library.

## Run from a checkout

```sh
git clone https://github.com/FlorianBruniaux/deterministic-playbook-runner.git
cd deterministic-playbook-runner
DPR_PYTHON=/opt/homebrew/bin/python3
"$DPR_PYTHON" --version
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" -m unittest discover -s tests -v
```

The supported/tested deployment uses macOS, `/usr/bin/sandbox-exec`, and
Homebrew Python 3.11+ under `/opt/homebrew` on Apple Silicon. Adjusting the
Python executable without checking its runtime paths can break Seatbelt
startup. The system Apple Python and arbitrary framework locations are not
supported by the current policy. Linux and Windows have no confinement adapter.
Do not disable isolation to make an unsupported interpreter work.

The CI runs on an ARM macOS runner with Homebrew Python. The model cases are
not CI dependencies and no account credentials are supplied to CI.

## Optional local CLI installation

The module interface, `"$DPR_PYTHON" -m dpr`, needs no installation. A local
wheel can also provide the `dpr` entry point. The distribution includes the
public worker scripts. See [testing the built wheel](testing.md#built-wheel)
before relying on an installed copy.

## State and environment

The default trusted state directory is `.dpr/` in your working directory.
`--trust /path/to/private/state` can select another host-owned directory. Keep
it outside the system/Homebrew read roots allowed by the worker policy.

An approval stores the exact source path and code hashes. Retain the approved
source/code version for verification. A fresh clone creates fresh approvals;
it does not inherit someone else's signed evidence or keys.

Workers receive a sanitized environment, not the host's authentication
variables. Extra inherited descriptors are closed. Runtime files and proofs
must remain outside worker scratch. All paths in example commands are local
synthetic fixtures.

If a parent sandbox prevents applying Seatbelt, run the tests from an authorized
host terminal. An unavailable boundary produces a failure, never an unconfined
fallback. [Continue with a real run](getting-started.md).
