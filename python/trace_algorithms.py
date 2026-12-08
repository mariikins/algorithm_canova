"""
Algorithms Canova — algorithm tracer
-----------------------------------
Runs a sorting algorithm and records EVERY step it takes, so Blender (or the
live web/TouchDesigner piece) can turn the steps into geometry.

Each recorded step ("frame") looks like:
    {"op": "compare" | "swap" | "write", "i": 3, "j": 7, "state": [..array after the step..]}

Algorithms (all entries in the NIST Dictionary of Algorithms and Data Structures):
    bubble     – https://xlinux.nist.gov/dads/HTML/bubblesort.html
    insertion  – https://xlinux.nist.gov/dads/HTML/insertionSort.html
    quick      – https://xlinux.nist.gov/dads/HTML/quicksort.html
    merge      – https://xlinux.nist.gov/dads/HTML/mergesort.html
    heap       – https://xlinux.nist.gov/dads/HTML/heapSort.html

Usage:
    python trace_algorithms.py --text "Mari"                 # every algorithm, one JSON each
    python trace_algorithms.py --numbers 5 2 9 1 7 --algo quick
    python trace_algorithms.py --random 24 --seed 7 --out ../traces
"""
import argparse
import json
import os
import random


class Recorder:
    """Wraps a list; every compare/swap/write is logged with a snapshot."""

    def __init__(self, values):
        self.a = list(values)
        self.frames = []

    def _log(self, op, i, j=None):
        self.frames.append({"op": op, "i": i, "j": j, "state": list(self.a)})

    def less(self, i, j):
        self._log("compare", i, j)
        return self.a[i] < self.a[j]

    def less_val(self, v, j, i_from=None):
        # compare a held value against a[j]
        self._log("compare", i_from if i_from is not None else j, j)
        return v < self.a[j]

    def swap(self, i, j):
        self.a[i], self.a[j] = self.a[j], self.a[i]
        self._log("swap", i, j)

    def write(self, i, v, src=None):
        self.a[i] = v
        self._log("write", i, src)


# ---------------------------------------------------------------- algorithms
def bubble(r):
    n = len(r.a)
    for end in range(n - 1, 0, -1):
        swapped = False
        for i in range(end):
            if r.less(i + 1, i):
                r.swap(i, i + 1)
                swapped = True
        if not swapped:
            break


def insertion(r):
    for i in range(1, len(r.a)):
        j = i
        while j > 0 and r.less(j, j - 1):
            r.swap(j, j - 1)
            j -= 1


def quick(r, lo=0, hi=None):
    if hi is None:
        hi = len(r.a) - 1
    if lo >= hi:
        return
    # Lomuto partition, last element as pivot
    p = lo
    for i in range(lo, hi):
        if r.less(i, hi):
            if i != p:
                r.swap(i, p)
            p += 1
    if p != hi:
        r.swap(p, hi)
    quick(r, lo, p - 1)
    quick(r, p + 1, hi)


def merge(r, lo=0, hi=None):
    if hi is None:
        hi = len(r.a)
    if hi - lo < 2:
        return
    mid = (lo + hi) // 2
    merge(r, lo, mid)
    merge(r, mid, hi)
    left, right = r.a[lo:mid], r.a[mid:hi]
    i = j = 0
    k = lo
    while i < len(left) and j < len(right):
        r._log("compare", lo + i, mid + j)
        if right[j] < left[i]:
            r.write(k, right[j], mid + j); j += 1
        else:
            r.write(k, left[i], lo + i); i += 1
        k += 1
    while i < len(left):
        r.write(k, left[i], lo + i); i += 1; k += 1
    while j < len(right):
        r.write(k, right[j], mid + j); j += 1; k += 1


def heap(r):
    n = len(r.a)

    def sift(start, end):
        root = start
        while 2 * root + 1 <= end:
            child = 2 * root + 1
            if child + 1 <= end and r.less(child, child + 1):
                child += 1
            if r.less(root, child):
                r.swap(root, child)
                root = child
            else:
                return

    for start in range((n - 2) // 2, -1, -1):
        sift(start, n - 1)
    for end in range(n - 1, 0, -1):
        r.swap(0, end)
        sift(0, end - 1)


def radix(r):
    """Binary LSD radix sort: sorts by the bits themselves, rightmost bit first.
    Each pass reads one bit of every value (logged as a compare) and rewrites the
    list with all 0s before all 1s (logged as writes)."""
    bits = max(v for v in r.a).bit_length() if r.a else 0
    for b in range(int(bits)):
        zeros, ones = [], []
        for i, v in enumerate(r.a):
            r._log("compare", i, None)
            (ones if (int(v) >> b) & 1 else zeros).append(v)
        for k, v in enumerate(zeros + ones):
            if r.a[k] != v:
                r.write(k, v)


ALGORITHMS = {
    "bubble": ("Bubble sort", bubble),
    "insertion": ("Insertion sort", insertion),
    "quick": ("Quicksort", quick),
    "merge": ("Merge sort", merge),
    "heap": ("Heapsort", heap),
    "radix": ("Binary radix sort", radix),
}


def text_to_values(text):
    """Each character becomes its alphabet/codepoint value — 'Mari' -> [77, 97, 114, 105]."""
    return [ord(c) for c in text if not c.isspace()]


def trace(values, algo, labels=None):
    name, fn = ALGORITHMS[algo]
    r = Recorder(values)
    r.frames.append({"op": "start", "i": None, "j": None, "state": list(values)})
    fn(r)
    assert r.a == sorted(values), f"{algo} failed to sort"
    counts = {op: sum(1 for f in r.frames if f["op"] == op) for op in ("compare", "swap", "write")}
    return {
        "algorithm": algo,
        "name": name,
        "input": list(values),
        "labels": labels,
        "counts": counts,
        "frames": r.frames,
    }


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--text", help="a word or name; letters become values")
    src.add_argument("--numbers", nargs="+", type=float)
    src.add_argument("--random", type=int, default=None, help="N random values")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--algo", choices=list(ALGORITHMS) + ["all"], default="all")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "traces"))
    args = ap.parse_args()

    labels = None
    if args.text:
        values = text_to_values(args.text)
        labels = [c for c in args.text if not c.isspace()]
        tag = "".join(ch for ch in args.text if ch.isalnum())[:24] or "text"
    elif args.numbers:
        values = args.numbers
        tag = "numbers"
    else:
        n = args.random or 20
        rng = random.Random(args.seed)
        values = list(range(1, n + 1))
        rng.shuffle(values)
        tag = f"random{n}_s{args.seed}"

    os.makedirs(args.out, exist_ok=True)
    algos = list(ALGORITHMS) if args.algo == "all" else [args.algo]
    for a in algos:
        t = trace(values, a, labels)
        path = os.path.join(args.out, f"{a}_{tag}.json")
        with open(path, "w") as f:
            json.dump(t, f)
        c = t["counts"]
        print(f"{t['name']:<15} {len(t['frames']):>5} steps  "
              f"compares={c['compare']:<5} swaps={c['swap']:<5} writes={c['write']:<5} -> {path}")


if __name__ == "__main__":
    main()
