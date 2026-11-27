# Rocketbox-derived Jim interviewer candidate

Prepared for CodeTrial issue https://github.com/sysprog21/codetrial/issues/795.
This repository holds the preprocessed VRM and its conversion evidence.

The VRM is derived from Microsoft Rocketbox `Business_Male_04`, revision
`0943055db6ec570bcef9f2c8b41c9e5467c808f9`. Microsoft source authorship and
the complete MIT notice are preserved in LICENSE and NOTICE. The conversion
is identified separately as `jiawei110 (VRM conversion)`.

The v2 VRM has SHA-256
`b1bc3920078215ae0bc5ce4865b18ddbe60189edfcbfd2c4374c5159f5e01c5c`,
3,164,144 bytes, 6,147 triangles, two materials, and two embedded 1024x1024
textures. `metadata.json` reports the actual embedded metadata.

The current v3 candidate adds restrained multi-region relaxed/happy bindings:
mouth corners, cheeks and outer brows, with less listening eyelid droop. Its
SHA-256 is `d78146bc5edb21fce98d31d17127a2199a276f6f60396242dd432501fd922aef`,
3,524,024 bytes, with the same 6,147 triangles, two materials and texture
atlases. `metadata-v3.json` reports the exported properties. Jaw/blink shapes,
base geometry, skinning, gaze calibration and embedded license metadata are
unchanged. v3 is an asset filename revision; the embedded version remains
`0.2.0-poc` and is disclosed as exported.

Model binding weights per side are relaxed: smile 0.20, cheek 0.10, outer brow
0.05 and lid droop 0.04; happy: smile 0.85, cheek 0.35 and outer brow 0.10.
CodeTrial's existing relaxed 0.35 / happy 0.15 state weights scale these down.
No browser-side conversion or mouth-amplitude configuration is part of this
asset update. v2 remains available for comparison and older pinned consumers.

The converted file was rebuilt twice on 2026-11-27 and reproduced the exact
hash previously recorded in the issue. The converter is included. To rerun,
place the pinned FBX and six `m015_*.tga` source textures under
`source/Business_Male_04/Export/` and `source/Business_Male_04/Textures/`,
respectively. The upstream directory is:

https://github.com/microsoft/Microsoft-Rocketbox/tree/0943055db6ec570bcef9f2c8b41c9e5467c808f9/Assets/Avatars/Professions/Business_Male_04

Use Blender 5.3.0 build `02f0899d78e3` and VRM Add-on 4.10.5 from:

https://github.com/saturday06/VRM-Addon-for-Blender/releases/tag/v4.10.5

Enable the add-on under `bl_ext.user_default.vrm` in an isolated Blender
extension path and run `blender --background --python-exit-code 1 --python
convert_business_male_04.py`. Output is written to `output/`.

For v3, run `convert_business_male_04_expressions.py` instead. This recipe
uses the preserved v2 converter with checked replacements for the four
additional source morphs, two binding lists and output filenames. The source
paths, tool versions and offline processing are identical. It was rebuilt
from this portable recipe and matched the inspected balanced preview exactly.

Final metadata and adoption in CodeTrial await maintainer review. Use the
full commit SHA in the raw model URL. Never silently replace the
reviewed model with a metadata-edited file under its old checksum.
