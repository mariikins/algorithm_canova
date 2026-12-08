"""
Algorithms Canova: your words choose their own algorithm
--------------------------------------------------------
No dictionary. Like real sorting software (Timsort, introsort), the choice comes
from looking at the data itself. The words become binary, the binary becomes
numbers, and four measurable properties of those numbers decide:

  1. order     how close to alphabetical the letters already are (share of pairs in order)
  2. repeats   how many letters appear more than once
  3. length    how many letters there are
                                                                  -> algorithm
  order >= 0.70        nearly sorted already     -> Insertion sort (fastest on nearly-sorted data)
  order <= 0.30        mostly backwards          -> Heapsort       (guaranteed speed in the worst case)
  repeats >= 0.30      many repeated letters     -> Merge sort     (stable: equal letters keep your order)
  length >= 20         long input                -> Binary radix sort (sorts the bits directly; grows linearly)
  length <= 7          short input               -> Bubble sort    (simplest; fine for tiny lists)
  otherwise                                      -> Quicksort      (the general-purpose default)

    python choose.py calm ocean bold     -> ../traces/words_calm-ocean-bold.json
Mirrors live/index.html exactly.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from trace_algorithms import trace  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def measure(values):
    n = len(values)
    pairs = n * (n - 1) / 2 or 1
    in_order = sum(1 for i in range(n) for j in range(i + 1, n) if values[i] <= values[j])
    return {"length": n, "order": in_order / pairs, "repeats": 1 - len(set(values)) / n if n else 0}


def choose(m):
    if m["order"] >= 0.70:
        return "insertion", f"your letters were already {round(m['order']*100)}% in alphabetical order"
    if m["order"] <= 0.30:
        return "heap", f"your letters were mostly backwards (only {round(m['order']*100)}% in order)"
    if m["repeats"] >= 0.30:
        return "merge", f"{round(m['repeats']*100)}% of your letters are repeats"
    if m["length"] >= 20:
        return "radix", f"{m['length']} letters is a long input"
    if m["length"] <= 7:
        return "bubble", f"{m['length']} letters is a short input"
    return "quick", "your letters were evenly mixed"


def read_words(words):
    letters = [c for w in words for c in w.lower() if not c.isspace()][:40]
    bits = [[format(b, "08b") for b in w.lower().encode("utf-8")] for w in words]
    values = [ord(c) for c in letters]
    m = measure(values)
    algo, why = choose(m)
    return letters, values, bits, m, algo, why


def main():
    words = sys.argv[1:] or ["calm", "ocean", "bold"]
    letters, values, bits, m, algo, why = read_words(words)
    t = trace(values, algo, letters)
    t["words"] = words
    t["measure"] = m
    t["why"] = why
    os.makedirs(os.path.join(HERE, "..", "traces"), exist_ok=True)
    out = os.path.join(HERE, "..", "traces", "words_" + "-".join(words) + ".json")
    json.dump(t, open(out, "w"))
    for w, b in zip(words, bits):
        print(f"{w:<12} {' '.join(b)}")
    print(f"\nnumbers  {values}\nmeasured order={m['order']:.2f} repeats={m['repeats']:.2f} length={m['length']}")
    print(f"-> {t['name']} because {why}; {len(t['frames'])-1} steps\n-> {out}")


if __name__ == "__main__":
    main()
