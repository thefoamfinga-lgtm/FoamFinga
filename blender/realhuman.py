"""Realistic-ish people for Blender videos, built with MPFB (MakeHuman for Blender).

Code: MPFB is GPL; we only call it. Assets (body, skins, eyes, hair, clothes) are the MakeHuman system pack, CC0.
Setup (once per machine, see setup_assets()):
  - MPFB source from github.com/makehumancommunity/mpfb2 installed as the extension bl_ext.user_default.mpfb
  - hm08-mh_system_CC0.zip from github.com/Makehuman-2/MH2_Asset_Repository_CCO/releases/tag/CC0, unpacked
"""
import importlib
import math
import os
import shutil
import subprocess
from pathlib import Path

import addon_utils
import bpy

ASSETS = Path(os.environ.get("MH_ASSETS", "/tmp/assets/mh/sys/assets"))
MPFB_SRC = Path(os.environ.get("MPFB_SRC", "/tmp/assets/mpfb2/src/mpfb"))
PKG = "bl_ext.user_default.mpfb"
EXPR = None          # folder of facial expression unit targets, set in load()
_S = {}


def setup_assets():
    """Download MPFB and the CC0 asset pack if missing (works on GitHub Actions too)."""
    if not MPFB_SRC.exists():
        subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/makehumancommunity/mpfb2.git",
                        str(MPFB_SRC.parents[1])], check=True)
    if not ASSETS.exists():
        z = ASSETS.parents[1] / "hm08-mh_system_CC0.zip"
        z.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-sSL", "-o", str(z), "https://github.com/Makehuman-2/MH2_Asset_Repository_CCO/"
                        "releases/download/CC0/hm08-mh_system_CC0.zip"], check=True)
        subprocess.run(["unzip", "-q", "-o", str(z), "-d", str(ASSETS.parent)], check=True)
    ext = Path(bpy.utils.user_resource("EXTENSIONS")) / "user_default" / "mpfb"
    if not ext.exists():
        ext.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(MPFB_SRC, ext)


def load():
    """Enable MPFB headless and point it at the CC0 assets. Returns the services dict."""
    global EXPR
    if _S:
        return _S
    setup_assets()
    addon_utils.enable(PKG, default_set=True, persistent=True)
    m = lambda name: importlib.import_module(PKG + "." + name)
    m("services.locationservice").LocationService.get_second_root = lambda *a, **k: str(ASSETS)
    _S.update(HS=m("services.humanservice").HumanService, AS=m("services.assetservice").AssetService,
              HOP=m("entities.objectproperties").HumanObjectProperties, TS=m("services.targetservice").TargetService)
    EXPR = MPFB_SRC / "data" / "targets" / "expression" / "units"
    return _S


def _asset(rel):
    p = ASSETS / rel
    if not p.exists():
        raise FileNotFoundError(p)
    return str(p)


# Face shapes for talking / reacting. Each is {unit target: weight}.
FACES = {
    "neutral": {},
    "smile": {"mouth-corner-puller": 0.8, "mouth-upward-retraction": 0.2},
    "grin": {"mouth-corner-puller": 1.0, "mouth-retraction": 0.5, "mouth-parling": 0.3},
    "talk": {"mouth-open": 0.3, "mouth-corner-puller": 0.15},
    "talk_wide": {"mouth-open": 0.5, "mouth-corner-puller": 0.2, "eyebrows-left-up": 0.4, "eyebrows-right-up": 0.4},
    "smug": {"mouth-corner-puller": 0.55, "eyebrows-left-up": 0.5, "eye-left-slit": 0.25, "eye-right-slit": 0.25},
    "shock": {"mouth-open": 0.8, "eyebrows-left-up": 0.9, "eyebrows-right-up": 0.9, "eye-left-opened-up": 0.6,
              "eye-right-opened-up": 0.6},
    "serious": {"eyebrows-left-down": 0.4, "eyebrows-right-down": 0.4, "mouth-compression": 0.3},
}


class Person:
    """A dressed, rigged MakeHuman person. Height ~1.8 m, standing at loc, facing -Y."""

    def __init__(self, loc=(0, 0, 0), rot_z=0.0, gender=1.0, age=0.55, muscle=0.62, weight=0.55, height=0.6,
                 race=(0.55, 0.25, 0.2), skin="middleage_caucasian_male", eyes="brown", hair="short02",
                 hair_color=None, outfit=("male_elegantsuit01", "shoes01"), suit_color=None, brows="eyebrow001",
                 face="smile", body_targets=None, skin_tint=None):
        S = load()
        self.S = S
        h = S["HS"].create_human()
        for k, v in dict(gender=gender, age=age, muscle=muscle, weight=weight, height=height,
                         caucasian=race[0], african=race[1], asian=race[2]).items():
            S["HOP"].set_value(k, v, entity_reference=h)
        S["TS"].reapply_macro_details(h)
        for path, w in (body_targets or {}).items():
            S["TS"].load_target(h, str(MPFB_SRC / "data" / "targets" / path), weight=w)
        self.body = h
        self.rig = S["HS"].add_builtin_rig(h, "default")
        S["HS"].set_character_skin(_asset(f"skins/{skin}/{skin}.mhmat"), h, skin_type="ENHANCED_SSS")
        if skin_tint:
            self._tint(h, skin_tint)
        add = S["HS"].add_mhclo_asset
        self.eyes = add(_asset("eyes/high-poly/high-poly.mhclo"), h, asset_type="Eyes", subdiv_levels=0,
                        material_type="PROCEDURAL_EYES")
        self._eye_color(eyes)
        add(_asset(f"eyebrows/{brows}/{brows}.mhclo"), h, asset_type="Eyebrows", subdiv_levels=0)
        add(_asset("eyelashes/eyelashes01/eyelashes01.mhclo"), h, asset_type="Eyelashes", subdiv_levels=0)
        add(_asset("teeth/teeth_base/teeth_base.mhclo"), h, asset_type="Teeth", subdiv_levels=0)
        add(_asset("tongue/tongue01/tongue01.mhclo"), h, asset_type="Tongue", subdiv_levels=0)
        self.hair = add(_asset(f"hair/{hair}/{hair}.mhclo"), h, asset_type="Hair", subdiv_levels=0) if hair else None
        if hair_color and self.hair:
            self._tint(self.hair, hair_color)
        self.clothes = []
        for c in outfit:
            o = add(_asset(f"clothes/{c}/{c}.mhclo"), h, asset_type="Clothes", subdiv_levels=1)
            self.clothes.append(o)
        if suit_color and self.clothes:
            self._recolor(self.clothes[0], suit_color)
        # face units as shape keys, all at 0
        units = set(k for f in FACES.values() for k in f)
        race_dir = "caucasian" if race[0] >= max(race) else ("african" if race[1] >= race[2] else "asian")
        for u in sorted(units):
            S["TS"].load_target(h, str(EXPR / race_dir / f"{u}.target.gz"), weight=0.0, name="fx_" + u)
        self.face(face)
        self.rig.location = loc
        self.rig.rotation_euler[2] = rot_z
        self.pose("stand")

    # ---------------------------------------------------------------- looks
    EYE_RGB = {"brown": (0.22, 0.12, 0.05), "darkbrown": (0.1, 0.05, 0.02), "blue": (0.15, 0.3, 0.55),
               "green": (0.18, 0.32, 0.15), "hazel": (0.3, 0.22, 0.08)}

    def _eye_color(self, name):
        rgb = self.EYE_RGB.get(name, self.EYE_RGB["brown"])
        for slot in self.eyes.material_slots:
            m = slot.material
            if not m or not m.use_nodes:
                continue
            for n in m.node_tree.nodes:
                for i in n.inputs:
                    if i.type == "RGBA" and "iris" in (n.label + n.name + i.name).lower():
                        i.default_value = (*rgb, 1)

    @staticmethod
    def _tint(obj, rgb):
        """Multiply an object's base color texture by rgb (keeps the fabric/hair detail)."""
        for slot in obj.material_slots:
            m = slot.material
            if not m or not m.use_nodes:
                continue
            nt = m.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf:
                continue
            link = next((l for l in nt.links if l.to_socket == bsdf.inputs["Base Color"]), None)
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs[0].default_value = 1.0
            mix.inputs[7].default_value = (*rgb, 1)
            if link:
                nt.links.new(link.from_socket, mix.inputs[6])
                nt.links.remove(link)
            else:
                mix.inputs[6].default_value = bsdf.inputs["Base Color"].default_value
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    @staticmethod
    def _recolor(obj, rgb, keep_above=0.45):
        """Recolor dark fabric to rgb (keeping its texture detail); light parts (shirt) stay as they are."""
        for slot in obj.material_slots:
            m = slot.material
            if not m or not m.use_nodes:
                continue
            nt = m.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            link = bsdf and next((l for l in nt.links if l.to_socket == bsdf.inputs["Base Color"]), None)
            if not link:
                continue
            src = link.from_socket
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            nt.links.new(src, bw.inputs[0])
            detail = nt.nodes.new("ShaderNodeMath"); detail.operation = "MULTIPLY"; detail.use_clamp = True
            detail.inputs[1].default_value = 1 / 0.16
            nt.links.new(bw.outputs[0], detail.inputs[0])
            tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
            tint.inputs[0].default_value = 1.0
            tint.inputs[7].default_value = (*rgb, 1)
            nt.links.new(detail.outputs[0], tint.inputs[6])
            ramp = nt.nodes.new("ShaderNodeMapRange")
            ramp.inputs["From Min"].default_value = keep_above - 0.1
            ramp.inputs["From Max"].default_value = keep_above + 0.1
            ramp.inputs["To Min"].default_value = 1.0
            ramp.inputs["To Max"].default_value = 0.0
            nt.links.new(bw.outputs[0], ramp.inputs["Value"])
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
            nt.links.new(ramp.outputs[0], mix.inputs[0])
            nt.links.new(src, mix.inputs[6])
            nt.links.new(tint.outputs[2], mix.inputs[7])
            nt.links.remove(link)
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    def face(self, name, extra=None):
        keys = self.body.data.shape_keys.key_blocks
        want = dict(FACES.get(name, {}))
        want.update(extra or {})
        for kb in keys:
            if kb.name.startswith("fx_"):
                kb.value = want.get(kb.name[3:], 0.0)

    # ---------------------------------------------------------------- posing (IK hands)
    # Hand targets in the person's own frame: +x = his left, -y = in front of him, z = height (m).
    POSES = {
        "stand": dict(L=(0.25, 0.03, 0.86), R=(-0.25, 0.03, 0.86)),
        "present_r": dict(L=(0.25, 0.03, 0.86), R=(-0.68, -0.28, 1.18)),
        "present_l": dict(L=(0.68, -0.28, 1.18), R=(-0.25, 0.03, 0.86)),
        "hands_wide": dict(L=(0.42, -0.38, 1.12), R=(-0.42, -0.38, 1.12)),
        "hands_up": dict(L=(0.5, -0.25, 1.55), R=(-0.5, -0.25, 1.55)),
        "point": dict(L=(0.25, 0.03, 0.86), R=(-0.22, -0.62, 1.42)),
        "count": dict(L=(0.2, -0.35, 1.2), R=(-0.12, -0.38, 1.25)),
        "keys": dict(L=(0.25, 0.03, 0.86), R=(-0.18, -0.42, 1.38)),
    }

    def _ik_setup(self):
        if getattr(self, "_ik", None):
            return
        self._ik = {}
        pb = self.rig.pose.bones
        for side, sx in (("L", 1), ("R", -1)):
            tgt = bpy.data.objects.new(f"ik_{side}", None)
            pole = bpy.data.objects.new(f"pole_{side}", None)
            for o in (tgt, pole):
                bpy.context.scene.collection.objects.link(o)
                o.parent = self.rig
            pole.location = (0.45 * sx, 0.7, 1.1)
            c = pb["lowerarm02." + side].constraints.new("IK")
            c.target, c.pole_target, c.chain_count = tgt, pole, 4
            c.pole_angle = math.radians(-90 if side == "L" else -90)
            self._ik[side] = tgt

    def pose(self, name, head=(0, 0, 0), spine=(0, 0, 0), extra=None):
        """name: key of POSES. head/spine: (x tilt, y roll, z turn) degrees. extra: {bone: (x,y,z) degrees}."""
        self._ik_setup()
        spec = self.POSES[name]
        pb = self.rig.pose.bones
        for b in pb:
            b.rotation_mode = "XYZ"
            b.rotation_euler = (0, 0, 0)
        for side in ("L", "R"):
            self._ik[side].location = spec[side]
        for bone, rot in [("head", head), ("neck02", tuple(a * 0.5 for a in head)), ("spine03", spine)] + \
                list((extra or {}).items()):
            if bone in pb:
                pb[bone].rotation_euler = tuple(math.radians(a) for a in rot)
        bpy.context.view_layer.update()

    def head_world(self):
        bpy.context.view_layer.update()
        b = self.rig.pose.bones["head"]
        return self.rig.matrix_world @ b.tail
