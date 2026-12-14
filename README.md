# Algorithms Canova

Type a few words. They turn into binary, the binary chooses a sorting algorithm, and every step of that algorithm is cast as a white form.

**Live:** open `index.html` in a browser (needs internet once, for three.js). Add `?words=calm,ocean,bold` to the address to skip typing.

## How the form is made
1. **Words → binary → numbers.** Each letter is stored as 8 bits (UTF-8), e.g. `c = 01100011 = 99`. Your letters, in the order typed, become a list of numbers.
2. **The numbers choose the algorithm.** There's no dictionary. Like real sorting libraries (Timsort, introsort), the choice comes from measuring the data. The first rule that matches wins:

   | the data | → algorithm | why it suits |
   |---|---|---|
   | already ≥ 70% in alphabetical order | Insertion sort | fastest on nearly-sorted data |
   | ≤ 30% in order (mostly backwards) | Heapsort | guaranteed speed in the worst case |
   | ≥ 30% repeated letters | Merge sort | stable: equal letters keep your order |
   | ≥ 20 letters | Binary radix sort | sorts the bits directly; scales linearly |
   | ≤ 7 letters | Bubble sort | simplest; fine for tiny lists |
   | anything else | Quicksort | the general-purpose default |

3. **The algorithm's steps become geometry.** Every compare, swap or move is recorded (the *trace*):

   | | becomes |
   |---|---|
   | each letter's number | a point on the base ring; bigger = further out |
   | each step | one thin horizontal slice; slices stack upward, so **time = height** |
   | swap | the slices above rotate a little, giving **twist** |
   | compare / bit-read | that letter pushes out for a moment, leaving a **ridge** |
   | move / write | that letter pulls in, carving a **notch** |
   | the end | letters sorted, so the rim rises in one smooth sweep |

## Files
```
index.html                     the interactive piece (also what GitHub Pages serves)
python/trace_algorithms.py     the 6 algorithms; records every step to traces/*.json
python/choose.py               your words -> binary -> algorithm -> trace (same rules as index.html)
blender/build_sculpture.py     a trace -> the sculpture in Blender (+ render, + .blend)
blender/make_series.py         renders one piece per algorithm with captions
blender/MCP_PROMPTS.md         prompts for Claude to use with Blender MCP
traces/  renders/              examples
USER_TEST.md                   test script
```

## Blender: casting a visitor's form
1. On the site, press **download cast file**. A file like `canova_calm-ocean-bold.json` lands in your Downloads. It's the record of every step the algorithm took on those words.
2. In Blender: **Scripting** tab → **Open** → `blender/build_sculpture.py` → **Run Script** (▶). It finds your newest cast file automatically and builds the form with lights and camera.
3. Press **Space** to watch it grow, step by step, as the algorithm sorted. **F12** renders a still; **Ctrl+F12** renders the animation as a video next to your .blend.

To pick a specific file, paste its full path into `TRACE_PATH` at the bottom of the script. `renders/animation_calm-ocean-bold.blend` is a ready-made example: open it and press Space.

## Put it online with GitHub Pages
New repository → upload this folder's contents → Settings → Pages → Branch: `main` / root → Save. The page appears at `https://mariikins.github.io/algorithm_canova/`.
