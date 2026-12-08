# Blender MCP + Claude: prompts for exploring the series

Setup: Blender open, Blender MCP add-on running and connected to Claude. Point Claude at this folder.

## 1. Load a sculpture
> Run `exec(open("<path>/blender/build_sculpture.py").read())` in Blender, then call `build("<path>/traces/heap_random24_s7.json", stage=True)`. Don't render yet. Tell me the object name and how many vertices it has.

## 2. Material studies (keep the geometry, change the skin)
> Duplicate the material "CanovaMarble" three times and make: (a) Carrara marble with grey veins, (b) polished black obsidian where the hot pink compare-spikes glow (emission 3), (c) frosted glass. Put three copies of the sculpture side by side, one per material, and take a viewport screenshot.

## 3. Lighting studies
> Give me three lighting setups for the sculpture as separate scenes: museum (single soft key from above), dramatic (hard side light + hot pink rim), and daylight gallery (HDRI-like soft world). Screenshot each from the camera.

## 4. Form studies (change the grammar, not the data)
> In `STYLE`, try twist_per_swap 0.08, spike 0.5, spike_decay 0.8. Rebuild the heapsort and bubble sort pieces and screenshot them next to the defaults. Which version makes the two algorithms easier to tell apart?

## 5. Animation (one sculpture forming)
> Using build_sculpture.trace_to_rings, animate the heapsort piece growing: keyframe a Boolean or a Geometry Nodes "Delete Geometry" by Z height from 0 to full height over 240 frames, slow camera orbit, hot pink rim light. Render frames 1–240 at 1080x1350 to renders/anim/.

## 6. Print prep
> Take Canova_quick, apply modifiers, add a solid top and bottom cap, scale it so it is 120 mm tall, check it is manifold with the 3D-Print Toolbox, and export STL to renders/quick_print.stl.

Log what you keep: copy the prompt and a screenshot into `process_log.md` after each study. That log is a deliverable.
