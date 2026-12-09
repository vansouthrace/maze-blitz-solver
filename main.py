"""Maze Blitz solver: fewest steps from S to E per maze, or -1.

Strategy: bitset bidirectional BFS, in two phases. Each maze row is one
Python big int (bit = open cell, bit C-1-j = column j), so one BFS layer
expands whole rows at C speed with shifts and ORs instead of a Python step
per cell. Two searches grow from S and E in strict alternation (depths stay
within 1 of each other); the first time a fresh frontier touches the other
side's visited set, the sum of the two depths is the shortest path length.

Phase 1 works row by row and costs O(active rows) per layer, which is
cheapest while a frontier spans only a few rows (corridors, serpentines,
braided mazes). Once either frontier spans more than 8 rows, phase 2 takes
over: the whole grid becomes a single big int (one guard bit per row, always
0 in the open mask, so a horizontal shift can never leak a cell into the
neighbouring row) and one layer is a handful of big-int ops over the entire
grid at once, no matter how wide the frontier has grown.
"""

import os
import sys

# '#' -> '0', 'S'/'E'/'.' -> '1', so a row translates to a binary string
# that int(..., 2) turns into the open-cell bitmask of that row.
_TAB = bytes.maketrans(b"#SE.", b"0111")


def _bfs(rows, nrows, ncols):
    open_rows = [0] * (nrows + 2)
    sr = sc = er = ec = -1
    for i, row in enumerate(rows, 1):
        j = row.find(b"S")
        if j >= 0:
            sr, sc = i, j
        j = row.find(b"E")
        if j >= 0:
            er, ec = i, j
        open_rows[i] = int(row.translate(_TAB), 2)

    sbit = 1 << (ncols - 1 - sc)
    ebit = 1 << (ncols - 1 - ec)
    fa = [0] * (nrows + 2)
    fb = [0] * (nrows + 2)
    va = [0] * (nrows + 2)
    vb = [0] * (nrows + 2)
    fa[sr] = sbit
    va[sr] = sbit
    fb[er] = ebit
    vb[er] = ebit
    alo = ahi = sr
    blo = bhi = er
    da = db = 0
    op = open_rows
    rng = range
    width = ncols + 1

    # Phase 1: per-row bitset BFS. Cheapest while a frontier spans only a
    # few rows (corridors, serpentines, braided mazes): each layer costs
    # O(active rows) small-int ops. Once either frontier spans many rows,
    # switch to the whole-grid form, whose cost per layer is flat in the
    # grid size instead of growing with the frontier.
    while True:
        # --- expand from S one layer ---
        da += 1
        nf = [0] * (nrows + 2)
        nlo = nrows + 1
        nhi = 0
        lo = alo - 1
        if lo < 1:
            lo = 1
        hi = ahi + 1
        if hi > nrows:
            hi = nrows
        for r in rng(lo, hi + 1):
            f = fa[r]
            if f | fa[r - 1] | fa[r + 1]:
                v = ((f >> 1) | (f << 1) | fa[r - 1] | fa[r + 1]) & op[r] & ~va[r]
                if v:
                    if v & vb[r]:
                        return da + db
                    nf[r] = v
                    va[r] |= v
                    if r < nlo:
                        nlo = r
                    if r > nhi:
                        nhi = r
        if nhi == 0:
            return -1
        fa = nf
        alo, ahi = nlo, nhi

        # --- expand from E one layer ---
        db += 1
        nf = [0] * (nrows + 2)
        nlo = nrows + 1
        nhi = 0
        lo = blo - 1
        if lo < 1:
            lo = 1
        hi = bhi + 1
        if hi > nrows:
            hi = nrows
        for r in rng(lo, hi + 1):
            f = fb[r]
            if f | fb[r - 1] | fb[r + 1]:
                v = ((f >> 1) | (f << 1) | fb[r - 1] | fb[r + 1]) & op[r] & ~vb[r]
                if v:
                    if v & va[r]:
                        return da + db
                    nf[r] = v
                    vb[r] |= v
                    if r < nlo:
                        nlo = r
                    if r > nhi:
                        nhi = r
        if nhi == 0:
            return -1
        fb = nf
        blo, bhi = nlo, nhi
        if ahi - alo > 8 or bhi - blo > 8:
            break

    # Convert the per-row frontiers/visited sets to whole-grid ints.
    # Row i (1-based) occupies bits [(i-1)*width, (i-1)*width + C) with one
    # guard bit above it, always 0 in the open mask, so a horizontal shift
    # can never leak a cell into the neighbouring row.
    bits = b"".join(b"0" + row.translate(_TAB) for row in reversed(rows))
    open_mask = int(bits, 2)
    f = v = g = w = 0
    for i in rng(1, nrows + 1):
        sh = (i - 1) * width
        if fa[i]:
            f |= fa[i] << sh
        if va[i]:
            v |= va[i] << sh
        if fb[i]:
            g |= fb[i] << sh
        if vb[i]:
            w |= vb[i] << sh

    # Phase 2: whole-grid bitset BFS. One layer is a handful of big-int
    # shifts/ANDs/ORs, all in C, over the entire grid at once.
    while True:
        # --- expand from S one layer ---
        da += 1
        nf = ((f >> 1) | (f << 1) | (f >> width) | (f << width)) & open_mask & ~v
        if not nf:
            return -1
        if nf & w:
            return da + db
        v |= nf
        f = nf

        # --- expand from E one layer ---
        db += 1
        ng = ((g >> 1) | (g << 1) | (g >> width) | (g << width)) & open_mask & ~w
        if not ng:
            return -1
        if ng & v:
            return da + db
        w |= ng
        g = ng


def solve(data):
    toks = data.split()
    t = int(toks[0])
    idx = 1
    out = []
    append = out.append
    for _ in range(t):
        r = int(toks[idx])
        c = int(toks[idx + 1])
        idx += 2
        append(str(_bfs(toks[idx:idx + r], r, c)))
        idx += r
    return ("\n".join(out) + "\n").encode()


def main():
    names = []
    try:
        names = os.listdir("/input")
    except OSError:
        pass
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        result = solve(data)
        try:
            os.makedirs("/output", exist_ok=True)
        except OSError:
            pass
        base = name[:-3] if name.endswith(".in") else os.path.splitext(name)[0]
        with open("/output/" + base + ".out", "wb") as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
