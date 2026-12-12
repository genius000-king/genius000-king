"""شخصيات v5: جسم MakeHuman (إضافة MPFB المجانية، مخرجاتها CC0) بدل الأنابيب المبنية يدوياً.

التشغيل:  blender -b -P tools/pixel-pipeline/build_char_v5.py -- ghanim|sakhr OUT.glb [--blend]

الخطوات:
1. جسم بشري حقيقي بالماكرو (الجنس، والعمر، والعضلات، والوزن، والطول، والعرق) + رأس أكبر قليلاً (ستايل).
2. هيكل game_engine (نفس أسماء العظام في كل الشخصيات) بأوزان MakeHuman الجاهزة.
3. عيون وحواجب وملابس وشعر من حزم MakeHuman (CC0).
4. إعادة تلوين كل نسيج بألوان صورة المغارة مع الحفاظ على الثنيات (الإضاءة من النسيج، واللون من اللوحة).
5. تخفيف المثلثات لميزانية الجوال، ثم التصدير glb مع الحركات.
"""
import bpy, sys, os, math
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
WHO, DST = argv[0], argv[1]
SAVE_BLEND = "--blend" in argv
OUTDIR = os.path.dirname(os.path.abspath(DST))

from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService

DATA = LocationService.get_user_data("")


def asset(kind, name, ext=".mhclo"):
    d = os.path.join(DATA, kind, name)
    for f in os.listdir(d):
        if f.endswith(ext):
            return os.path.join(d, f)
    raise FileNotFoundError(d)


# ---------- المواصفات ----------
# الألوان من صورة المغارة (بنيات دافئة، أبيض مصفر، زيتي)
SPEC = {
    "ghanim": {
        "macro": {"gender": 1.0, "age": 0.56, "muscle": 0.62, "weight": 0.58, "height": 0.55,
                  "proportions": 0.6, "race": {"african": 0.35, "asian": 0.0, "caucasian": 0.65}},
        "head": 0.35,
        "skin": "young_caucasian_male", "skin_tint": (0.62, 0.42, 0.30),
        "clothes": [("male_casualsuit05", None), ("culturalibre_male_boots", (0.33, 0.21, 0.13))],
        "hair": ("short02", (0.16, 0.11, 0.08)),
        "brows": "eyebrow001",
        # ألوان أجزاء البدلة: تُحدد حسب سطوع النسيج الأصلي (الجاكيت غامق، والقميص فاتح، والجينز أزرق)
        "suit_map": {"jacket": (0.42, 0.25, 0.14), "shirt": (0.86, 0.80, 0.66), "pants": (0.36, 0.35, 0.22)},
    },
    "sakhr": {
        "macro": {"gender": 1.0, "age": 0.40, "muscle": 0.45, "weight": 0.42, "height": 0.42,
                  "proportions": 0.6, "race": {"african": 0.35, "asian": 0.0, "caucasian": 0.65}},
        "head": 0.30,
        "skin": "young_caucasian_male", "skin_tint": (0.64, 0.45, 0.32),
        "clothes": [("mindfront_kimono", (0.66, 0.64, 0.58)), ("toigo_mj_cloth_shoes", (0.40, 0.28, 0.18))],
        "hair": ("afro01", (0.13, 0.09, 0.07)),
        "brows": "eyebrow002",
    },
}
S = SPEC[WHO]

# ---------- مشهد نظيف ----------
bpy.ops.wm.read_homefile(use_empty=True)

macro = TargetService.get_default_macro_info_dict()
for k, v in S["macro"].items():
    macro[k] = v
human = HumanService.create_human(macro_detail_dict=macro, scale=0.1)
human.name = WHO + "_body"
for t, w in (("head-scale-vert-incr", S["head"]), ("head-scale-horiz-incr", S["head"]), ("head-scale-depth-incr", S["head"] * 0.8),
             ("neck-scale-vert-decr", 0.3)):
    p = TargetService.target_full_path(t)
    if p:
        TargetService.load_target(human, p, weight=w)

HumanService.add_builtin_rig(human, "game_engine")
rig = human.parent
HumanService.set_character_skin(asset("skins", S["skin"], ".mhmat"), human, skin_type="MAKESKIN")

eq = []
eq.append(HumanService.add_mhclo_asset(asset("eyes", "low-poly"), human, asset_type="Eyes", subdiv_levels=0))
eq.append(HumanService.add_mhclo_asset(asset("eyebrows", S["brows"]), human, asset_type="Eyebrows", subdiv_levels=0))
for name, _c in S["clothes"]:
    eq.append(HumanService.add_mhclo_asset(asset("clothes", name), human, asset_type="Clothes", subdiv_levels=0))
eq.append(HumanService.add_mhclo_asset(asset("hair", S["hair"][0]), human, asset_type="Hair", subdiv_levels=0))

objs = [o for o in bpy.data.objects if o.type == "MESH"]
print("V5 objects", [(o.name, len(o.data.polygons)) for o in objs])
if SAVE_BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR, WHO + "_v5_raw.blend"))
print("V5 done")
