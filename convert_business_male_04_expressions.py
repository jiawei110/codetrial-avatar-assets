"""Build the balanced multi-region v3 using the preserved v2 source recipe.

Requires the same seven upstream inputs, Blender build and VRM add-on as v2.
Only retained shape keys, relaxed/happy bindings and output filenames change.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
source = (ROOT / "convert_business_male_04.py").read_text()


def replace_once(old, new):
    global source
    assert source.count(old) == 1, f"baseline recipe anchor drift: {old}"
    source = source.replace(old, new)


replace_once('"jim-business-male-04-upperbody-v2.blend"', '"jim-business-male-04-upperbody-v3.blend"')
replace_once('"jim-business-male-04-upperbody-v2.vrm"', '"jim-business-male-04-upperbody-v3.vrm"')
replace_once('    "AU_41_LidDroop",\n}', '''    "AU_41_LidDroop",
    "AK_04_BrowOuterUpLeft",
    "AK_05_BrowOuterUpRight",
    "AK_07_CheekSquintLeft",
    "AK_08_CheekSquintRight",
}''')


def bindings(smile, cheek, outer_brow, lid_droop=None):
    pairs = [
        ("AK_44_MouthSmileLeft", smile),
        ("AK_45_MouthSmileRight", smile),
        ("AK_07_CheekSquintLeft", cheek),
        ("AK_08_CheekSquintRight", cheek),
        ("AK_04_BrowOuterUpLeft", outer_brow),
        ("AK_05_BrowOuterUpRight", outer_brow),
    ]
    if lid_droop is not None:
        pairs.append(("AU_41_LidDroop", lid_droop))
    return pairs


start = source.index('bind(\n    preset.happy,')
end = source.index('bind(preset.neutral, [])', start)
source = (source[:start]
          + f'bind(preset.happy, {bindings(.85, .35, .10)!r})\n'
          + f'bind(preset.relaxed, {bindings(.20, .10, .05, .04)!r})\n'
          + source[end:])
exec(compile(source, str(ROOT / "convert_business_male_04.py"), "exec"))
