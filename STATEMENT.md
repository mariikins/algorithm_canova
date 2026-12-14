# algorithms canova

a computer cannot read a word. it breaks each letter into eight switches, on or off, and then it puts them in order. sorting is how a machine understands: compare, exchange, displace, again, until meaning is flattened into sequence.

this work keeps what the order discards. every step becomes a slice. every exchange, a turn. every comparison, a mark where two letters met and one was made to yield. what rises is not the answer but the body of the labour.

after canova, who drew marble out of plaster by measurement alone.

---

## the work
The piece is in two parts: an encounter in the browser and a casting process in Blender. A visitor offers a few words. These are decomposed into binary, read as numbers, and handed to a sorting algorithm that the data itself selects. As the letters are put in order their sense dissolves, and each operation performed on them is laid down as a stratum of a white form. The record outlives the visit as a cast file, which can be recast at higher fidelity and printed as an object.

## the question
What does an algorithm look like? Sorting is among the most frequent and least visible operations a computer performs. The work asks whether that labour can be given a body, and whether such a body can be read by people who do not write code.

## a grammar of translation
- **words → binary:** each letter resolves into eight switches (UTF-8): c = 01100011 = 99.
- **binary → algorithm:** no lexicon of meanings is consulted. As in production sorting routines (Timsort, introsort), the procedure is chosen by measuring the data: its existing order, its repetition, its length.
- **letters → base:** the letters stand in a ring, in the order given; magnitude becomes distance from the centre.
- **step → height:** each operation is one stratum; time accumulates upward.
- **swap → twist:** each exchange turns the body.
- **compare → ridge:** each comparison leaves a ridge where two letters met.
- **move → notch:** each displacement cuts inward.

## methods
Six sorting algorithms drawn from the NIST Dictionary of Algorithms and Data Structures, instrumented in Python to record every comparison, exchange and displacement. Rendered in the browser with three.js and published through GitHub Pages. Blender's Python API recasts any record as a high-resolution form, a time-based animation and a printable mesh. Claude, working inside Blender through the Model Context Protocol (Blender MCP), served as a studio assistant for studies of material, light and motion.

## live
https://mariikins.github.io/algorithm_canova/
