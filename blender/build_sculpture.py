"""
Algorithms Canova — Blender sculpture builder
---------------------------------------------
Turns a trace JSON (from python/trace_algorithms.py) into a marble sculpture.

Mapping (the "grammar" of the piece):
    TIME        -> HEIGHT   every recorded step is one horizontal slice, stacked upward
    VALUES      -> RADIUS   each slice is a ring; bigger value = that point pushed further out
    SWAP        -> TWIST    every swap rotates everything above it a little
    COMPARE     -> SPIKE    the two compared points jut out (tinted hot pink)
    WRITE       -> CUT      merge sort's copy-writes carve a notch inward
So the bottom is jagged (unsorted) and the top resolves into a smooth spiral (sorted).

Run it:
    blender --background --python build_sculpture.py -- ../traces/quick_random24_s7.json --render out.png
    # or with the pip "bpy" module:
    python build_sculpture.py ../traces/quick_random24_s7.json --render out.png
Inside Blender (Scripting tab) or via Blender MCP you can also do:
    exec(open(".../build_sculpture.py").read()); build("…/quick_random24_s7.json")
"""
import json
import math
import os
import sys

import bpy

PINK = (0.12, 0.12, 0.12, 1.0)       # comparison ridges: graphite (black and white piece)
MARBLE = (0.93, 0.92, 0.89, 1.0)

# Tunable "style" knobs — these are what to play with through Blender MCP.
STYLE = {
    "height_k": 0.55,        # height = height_k * sqrt(steps)
    "base_radius": 0.18,
    "value_radius": 1.25,
    "twist_per_swap": 0.10,   # radians
    "spike": 0.70,
    "cut": 0.50,
    "spike_decay": 0.72,      # how quickly a spike fades over the next slices
    "subsurf": 2,
}


# ---------------------------------------------------------------- geometry
def trace_to_rings(trace, style=None):
    # a keyword trace from the live piece / python/vibe.py carries its own spike + decay ("texture")
    style = {**STYLE, **(style or {}), **(trace.get("style") or {})}
    frames = trace["frames"]
    vals = trace["input"]
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1
    n = len(vals)
    steps = len(frames)
    height = style["height_k"] * math.sqrt(steps)
    dz = height / max(steps - 1, 1)

    twist = 0.0
    bump = [0.0] * n            # decaying spike / cut per position
    pink = [0.0] * n
    rings = []                  # list of (z, [(x,y)...], [pinkness...])
    for t, f in enumerate(frames):
        bump = [b * style["spike_decay"] for b in bump]
        pink = [p * style["spike_decay"] for p in pink]
        op = f["op"]
        if op == "swap":
            twist += style["twist_per_swap"]
        elif op == "compare":
            for k in (f["i"], f["j"]):
                if k is not None:
                    bump[k] = style["spike"]
                    pink[k] = 1.0
        elif op == "write":
            bump[f["i"]] = -style["cut"]

        pts = []
        for k, v in enumerate(f["state"]):
            r = style["base_radius"] + style["value_radius"] * (v - lo) / span + bump[k]
            a = 2 * math.pi * k / n + twist
            pts.append((r * math.cos(a), r * math.sin(a)))
        rings.append((t * dz, pts, list(pink)))
    return rings, height


def build_mesh(rings, name="Sculpture"):
    n = len(rings[0][1])
    verts, faces, colors = [], [], []
    for z, pts, pk in rings:
        for (x, y), p in zip(pts, pk):
            verts.append((x, y, z))
            colors.append(p)
    L = len(rings)
    for l in range(L - 1):
        for k in range(n):
            a = l * n + k
            b = l * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    # caps
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range((L - 1) * n, L * n)))

    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    attr = me.color_attributes.new("algo", "FLOAT_COLOR", "POINT")
    for i, p in enumerate(colors):
        c = [MARBLE[j] * (1 - p) + PINK[j] * p for j in range(3)]
        attr.data[i].color = (*c, 1.0)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth = True
    m = ob.modifiers.new("smooth", "SUBSURF")
    m.levels = m.render_levels = STYLE["subsurf"]
    return ob


# ---------------------------------------------------------------- look
def marble_material():
    mat = bpy.data.materials.get("CanovaMarble")
    if mat:
        return mat
    mat = bpy.data.materials.new("CanovaMarble")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes["Principled BSDF"]
    attr = nodes.new("ShaderNodeAttribute"); attr.attribute_name = "algo"
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 12.0
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0.70, 0.69, 0.68, 1)
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    mix = nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(attr.outputs["Color"], mix.inputs["A"])
    links.new(ramp.outputs["Color"], mix.inputs["B"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.32
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.15
        bsdf.inputs["Subsurface Radius"].default_value = (0.4, 0.3, 0.3)
    return mat


def setup_stage(height, fit=False):
    scene = bpy.context.scene
    # plinth
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.6, depth=0.35, location=(0, 0, -0.175))
    plinth = bpy.context.active_object
    pm = bpy.data.materials.new("Plinth"); pm.use_nodes = True
    pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1)
    pm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
    plinth.data.materials.append(pm)
    # floor
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.35))
    bpy.context.active_object.is_shadow_catcher = True   # floor only shows shadows
    scene.render.film_transparent = not fit              # series: background added in make_series.py
    # lights: soft key, pink rim
    bpy.ops.object.light_add(type="AREA", location=(4, -4, 7))
    key = bpy.context.active_object; key.data.energy = 1400; key.data.size = 4
    key.rotation_euler = (math.radians(45), 0, math.radians(45))
    bpy.ops.object.light_add(type="AREA", location=(-4, 3, 4))
    rim = bpy.context.active_object; rim.data.energy = 900; rim.data.size = 3
    rim.data.color = (1.0, 1.0, 1.0)
    rim.rotation_euler = (math.radians(-60), 0, math.radians(-130))
    # world
    world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.02, 0.025, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    # fixed camera so every piece in the series is at the same scale
    if fit:   # a single piece: frame it close
        d = max(height * 2.6, 12.0)
        bpy.ops.object.camera_add(location=(0, -d, height * 0.55 + 1.2))
    else:     # the series: one fixed camera so every piece is at the same scale
        bpy.ops.object.camera_add(location=(0, -34, 7.4))
    cam = bpy.context.active_object
    cam.rotation_euler = (math.radians(87.5), 0, 0)
    cam.data.lens = 58
    scene.camera = cam


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for block in list(coll):
            coll.remove(block)


def build(trace_path, render=None, samples=48, res=(1080, 1350), stage=True, animate=False, fit=False):
    with open(trace_path) as f:
        trace = json.load(f)
    if stage:
        clear_scene()
    rings, height = trace_to_rings(trace)
    ob = build_mesh(rings, f"Canova_{trace['algorithm']}")
    ob.data.materials.append(marble_material())
    if stage:
        setup_stage(height, fit=fit)
    if animate:
        add_animation(ob, len(trace["frames"]))
    if render:
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.filepath = os.path.abspath(render)
        sc.view_settings.look = "AgX - Medium High Contrast" if "AgX" in sc.view_settings.view_transform else "None"
        bpy.ops.render.render(write_still=True)
        print("rendered", render)
    return ob


def add_animation(ob, steps, fps=30):
    """The form grows slice by slice in the order the algorithm took its steps, while turning slowly.
    Uses Blender's Build modifier: faces appear in the order they were made, bottom (step 1) to top (last step)."""
    scene = bpy.context.scene
    grow = max(120, min(360, steps))          # 4-12 seconds of growth
    hold = 90                                 # 3 seconds to look at the finished form
    b = ob.modifiers.new("grow", "BUILD")
    b.frame_start, b.frame_duration = 1, grow
    ob.modifiers.move(ob.modifiers.find("grow"), 0)   # growth happens before smoothing
    scene.render.fps = fps
    scene.frame_start, scene.frame_end = 1, grow + hold
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    ob.rotation_euler = (0, 0, 0); ob.keyframe_insert("rotation_euler", index=2, frame=1)
    ob.rotation_euler = (0, 0, math.radians(120)); ob.keyframe_insert("rotation_euler", index=2, frame=grow + hold)
    prefs.keyframe_new_interpolation_type = old
    scene.frame_set(1)
    # Render > Render Animation (Ctrl+F12) writes a video next to your .blend
    try:
        if hasattr(scene.render.image_settings, "media_type"):
            scene.render.image_settings.media_type = "VIDEO"
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.filepath = "//canova_animation_"
    except Exception as e:
        print("video output not set:", e)


def newest_cast_file():
    """Find the most recent cast file: a canova_*.json in Downloads, or any .json in this project's traces/ folder."""
    import glob
    home = os.path.expanduser("~")
    found = glob.glob(os.path.join(home, "Downloads", "canova_*.json"))
    for base in (os.path.join(home, "Desktop", "algorithm_canova"), os.path.join(home, "Desktop", "algorithms_canova")):
        found += glob.glob(os.path.join(base, "traces", "*.json"))
    return max(found, key=os.path.getmtime) if found else None


# ---- Running from Blender's Scripting tab: just press Run Script.
# Leave TRACE_PATH empty to use your newest downloaded cast file, or paste a full path to choose one.
TRACE_PATH = ""
ANIMATE = True      # the form grows when you press Space

if __name__ == "__main__" and not bpy.app.background and "--" not in sys.argv:
    path = TRACE_PATH or newest_cast_file()
    if path:
        print("Casting", path)
        build(path, animate=ANIMATE, fit=True)
        print("Done. Press Space to play, Ctrl+F12 to render the animation, F12 for a still.")
    else:
        print("No cast file found. Download one from the site (it lands in Downloads), or set TRACE_PATH.")
elif __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("trace")
    ap.add_argument("--render")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--blend", help="also save a .blend file")
    ap.add_argument("--animate", action="store_true", help="the form grows over the timeline")
    ap.add_argument("--fit", action="store_true", help="frame this one piece closely (instead of the series camera)")
    a = ap.parse_args(argv)
    build(a.trace, a.render, a.samples, animate=a.animate, fit=a.fit)
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
