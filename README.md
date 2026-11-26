# Rocketbox-derived Jim interviewer candidate

Prepared for CodeTrial issue https://github.com/sysprog21/codetrial/issues/795.
This repository holds the preprocessed VRM and its conversion evidence.

The VRM is derived from Microsoft Rocketbox `Business_Male_04`, revision
`0943055db6ec570bcef9f2c8b41c9e5467c808f9`. Microsoft source authorship and
the complete MIT notice are preserved in LICENSE and NOTICE. The conversion
is identified separately as `jiawei110 (VRM conversion)`.

The final VRM has SHA-256
`b1bc3920078215ae0bc5ce4865b18ddbe60189edfcbfd2c4374c5159f5e01c5c`,
3,164,144 bytes, 6,147 triangles, two materials, and two embedded 1024x1024
textures. `metadata.json` reports the actual embedded metadata.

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

Final metadata and adoption in CodeTrial await maintainer review. Use the
full commit SHA in the raw model URL. Never silently replace the
reviewed model with a metadata-edited file under its old checksum.
