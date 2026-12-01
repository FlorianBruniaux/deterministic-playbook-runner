# Security policy

DPR 0.1 is an experimental alpha. The maintained line is the current default
branch. It is not a security certification or a general agent sandbox.

Read the detailed [trust boundary](docs/SECURITY.md): the host, approval
operator, runtime/checkers and OS administrator are trusted. A confined worker
cannot authorize effects or self-attest final completion. This project does
not defend against an administrator or authoring agent with unrestricted host
rights.

## Report a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/FlorianBruniaux/deterministic-playbook-runner/security/advisories/new)
for a sensitive issue. Include the affected commit, platform/Python version,
minimal synthetic reproducer, expected/observed behavior and which boundary is
crossed. Do not include live credentials or private proof keys.

For non-sensitive bugs, use [GitHub Issues](https://github.com/FlorianBruniaux/deterministic-playbook-runner/issues).
No response-time commitment is stated. Report unsupported environments as such;
do not disable confinement to make a protection test pass.
