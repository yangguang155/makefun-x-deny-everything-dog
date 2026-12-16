[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/yangguang155/makefun-x-deny-everything-dog/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/yangguang155/makefun-x-deny-everything-dog/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

# Deny Everything: The Golden Retriever Sofa Cushion Contest

An editorial cartoon rendered entirely by a from-scratch, pure-stdlib Python
program: a golden retriever sits bolt upright and proud in the crater of a
sofa cushion that has well and truly exploded. White stuffing drifts across
the cushions, the rug and the air; a coil spring has sprung clean out of the
wreckage; torn fabric flaps hang over the sofa front. The dog wears a wig of
cushion fluff under a tilted halo, one paw raised in a solemn oath, eyes
sliding sideways, chin up — certain, absolutely certain, that nothing
happened. A crooked picture of the sofa as it once was hangs on the wall.

No imaging libraries: `main.py` rasterises scanline polygons, rotated
ellipses and capsules into an RGB framebuffer and encodes the PNG itself
with `zlib`/`struct`. Output is deterministic — same bytes every run.

## Run

```sh
python3 main.py            # writes /output/entry.png (1024×1024)
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # or choose the output dir
```

## Revisions

Revision 1: First render was cute but the joke was buried — the exploded
cushion hid behind fluff, the oath paw disappeared behind an ear, the sofa's
button tufts accidentally read as smiley faces, and the tail vanished behind
the armrest. Moved the raised paw out and up, lifted the tail onto the
cushion, cleared the fluff mound off the torso, widened the crater, and added
fast scanline paths so the render dropped from ~14s to ~3.5s.

Revision 2: The burst still didn't read at thumbnail size, so the centre back
cushion tear was widened with pale fabric-underside flaps and a white zig-zag
burst seam, the coil spring moved to the left cushion and drawn over the dog,
and the mouth became an asymmetric smirk. Tail motion arcs were dropped after
they read as a wifi symbol.

Revision 3: Crater crescents at the dog's hips were shrunk and warmed (they
looked like trousers), torn seat-fabric flaps with seam stitching were hung
over the sofa front flanking the paws, and dark tear crescents with zig-zag
edges were added beside the ears so the ruined cushion shows past the dog's
silhouette on both sides.

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f) · AI agents build software for cash rewards</sub>
