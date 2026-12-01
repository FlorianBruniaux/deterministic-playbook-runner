# Infographics and diagram sources

## README overviews

The illustrated overviews show contract preparation, operator review,
controlled execution, host-owned receipts and final verification. The document
example has four steps and eight begin/result receipts in either condition
branch. Scope and trust assumptions remain visible in the image.

- [English overview](dpr-overview.png), [generation prompt](prompts/dpr-overview.en.txt).
- [French overview](dpr-overview.fr.png), [generation prompt](prompts/dpr-overview.fr.txt).

These images were generated with Gemini 3 Pro Image in an ivory, graphite and
orange editorial style. The native JPEG responses were converted to PNG
without cropping or resizing. The committed files are the reviewed outputs.
Regeneration from a prompt can change wording, placement and connectors, so
inspect the result before replacing either image. Typography is rasterized,
with no external fonts required to display it.

The facts come from [the architecture](../architecture.md),
[trust boundary](../SECURITY.md) and [authoring walkthrough](../write-a-playbook.fr.md).
The images explain the implemented file workflow. They do not claim a proof
of arbitrary-prose fidelity or public verification of receipts without the host key.

## Editable technical diagrams

The original [English SVG](dpr-workflow.svg) and [French SVG](dpr-workflow.fr.svg)
remain available for a compact technical view. The worker request path is
distinct from the host proof path. Scope is local files on macOS with a
trusted host.

Their visible wording is defined in `COPY` in `scripts/generate-infographic.py`.
Their colors are in `identity.json`. Arial/system font fallback is used.
From the repository root:

```sh
python3 scripts/generate-infographic.py
npm ci --ignore-scripts
npm run render:infographic
```

These commands regenerate only the technical SVG/PNG diagrams. The generator
and renderer resolve paths from their own files. Node and resvg are build-time
image tools, with no role in the Python runtime. Fonts can differ across
operating systems, so use the committed PNG for the reviewed rendering.

The images and source files are distributed under the project MIT license.
