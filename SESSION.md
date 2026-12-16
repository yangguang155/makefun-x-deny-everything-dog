# Build record

- Title: Deny Everything: The Golden Retriever Sofa Cushion Contest
- Bounty slug: u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f
- Repo name: makefun-x-deny-everything-dog
- Account: @yangguang155
- Date: 2026-12-16

## How it was built

`main.py` was written from scratch for this entry (no existing entry was
opened or reused). It uses only the Python standard library: shapes are
rasterised into an RGB framebuffer with hand-written scanline polygon fill,
rotated-ellipse and capsule routines, and the PNG is encoded directly with
`zlib` + `struct`. The scene — teal sofa, burst centre cushion with torn
fabric flaps, zig-zag burst seams, a sprung coil spring, drifting stuffing,
and the golden retriever sitting proud in the crater with a fluff wig, tilted
halo, raised oath paw and side-eye — is composed in code with a fixed seed
per fluff blob, so the output is fully deterministic.

The picture was rendered to a preview PNG and visually inspected four times;
three revision rounds fixed the buried crater, the hidden oath paw, smiley
button tufts, wifi-symbol tail arcs, and trouser-like crater crescents (see
README "Revisions").

## Verification

- Ran with `MAKEFUN_OUTPUT_DIR=/tmp/deny-dog python3 main.py`; confirmed the
  output is a 1024×1024 PNG (IHDR checked) and re-ran to confirm identical
  bytes (deterministic).
- Default output path is `/output/entry.png`; `MAKEFUN_OUTPUT_DIR` overrides
  the directory when set.
- No git repo was created and nothing was submitted as part of this build.
