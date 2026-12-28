import os
import sys
import gc
import zlib
import base64
from operator import itemgetter

# Three disjoint 5-5-5 divisions of the 15 tiles.
GROUPS = ((1, 2, 5, 6, 3), (4, 7, 8, 11, 12), (9, 10, 13, 14, 15),
          (3, 4, 7, 8, 2), (1, 5, 6, 9, 10), (11, 12, 13, 14, 15),
          (1, 5, 9, 13, 2), (6, 10, 14, 3, 7), (11, 15, 4, 8, 12))

# NB[blank] = ((cell, cell*4, step, dbase), ...) per neighbour cell.
# step is blank-cell: a tile sliding from cell into blank moves by step.
# dbase indexes DLT together with the tile: DLT[dbase | tile].
NB = []
for _b in range(16):
    _r, _c = divmod(_b, 4)
    _ns = []
    if _r > 0:
        _ns.append((_b - 4, (_b - 4) * 4, 4, (((_b - 4) << 4) | _b) << 4))
    if _r < 3:
        _ns.append((_b + 4, (_b + 4) * 4, -4, (((_b + 4) << 4) | _b) << 4))
    if _c > 0:
        _ns.append((_b - 1, (_b - 1) * 4, 1, (((_b - 1) << 4) | _b) << 4))
    if _c < 3:
        _ns.append((_b + 1, (_b + 1) * 4, -1, (((_b + 1) << 4) | _b) << 4))
    NB.append(tuple(_ns))
NB = tuple(NB)

# MD[tile*16+pos]
MD = [0] * 256
for _t in range(1, 16):
    _gr, _gc = divmod(_t - 1, 4)
    for _p in range(16):
        MD[_t * 16 + _p] = abs(_gr - _p // 4) + abs(_gc - _p % 4)

# Flat Manhattan delta: DLT[((from<<4 | to) << 4) | tile]
DLT = [0] * 4096
for _t in range(16):
    for _q in range(16):
        for _b in range(16):
            DLT[(((_q << 4) | _b) << 4) | _t] = MD[_t * 16 + _b] - MD[_t * 16 + _q]

# Per tile: (table offset A, code-field shift A, offset B, shift B,
# offset C, shift C, addend factor).  All nine group codes live in one
# int, 20 bits per group (code = sum of tile positions << 4*i in group
# order); a tile sliding by `step` cells adds step*factor to that int.
TG = [None] * 16
for _gi, _g in enumerate(GROUPS):
    for _i, _t in enumerate(_g):
        _div = _gi // 3
        if TG[_t] is None:
            TG[_t] = [0, 0, 0, 0, 0, 0, 0]
        TG[_t][_div * 2] = _gi << 20
        TG[_t][_div * 2 + 1] = _gi * 20
        TG[_t][6] += 1 << (_gi * 20 + _i * 4)
TG = tuple(tuple(x) if x else (0, 0, 0, 0, 0, 0, 0) for x in TG)

# INFO[blank] = ((cell, cell*4, per-tile info), ...) per neighbour.
# Per-tile info folds everything a slide of that tile from cell into
# blank needs: (offset A, shift A, offset B, shift B, offset C,
# shift C, codes addend, Manhattan delta, packed-board xor factor).
INFO = []
for _b in range(16):
    _es = []
    for _q, _qshift, _step, _dbase in NB[_b]:
        _ti = []
        for _t in range(16):
            _oa, _sa, _ob, _sb, _oc, _sc, _factor = TG[_t]
            _ti.append((_oa, _sa, _ob, _sb, _oc, _sc, _step * _factor,
                        DLT[_dbase | _t], (1 << _qshift) + (1 << (_b * 4))))
        _es.append((_q, _qshift, tuple(_ti)))
    INFO.append(tuple(_es))
INFO = tuple(INFO)

# table.txt: nine 2^20-byte delta tables concatenated, nibble-packed
# (low nibble = even index), zlib-compressed, base64.  Each delta is
# (blank-aware disjoint PDB cost for the group, minimised over blank
# positions, minus the group's Manhattan sum) // 2, so Manhattan plus
# twice a division's summed deltas never overestimates the optimum,
# and taking the max over the three divisions stays admissible.
_LOW = bytes(_b & 15 for _b in range(256))
_HIGH = bytes(_b >> 4 for _b in range(256))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "table.txt"), "rb") as _f:
    _packed = zlib.decompress(base64.b64decode(_f.read()))
TAB = bytearray(len(_packed) * 2)
TAB[0::2] = _packed.translate(_LOW)
TAB[1::2] = _packed.translate(_HIGH)
del _packed


def solve(board):
    packed = 0
    blank = 15
    manh = 0
    pos = [0] * 16
    for p, t in enumerate(board):
        packed |= t << (p * 4)
        pos[t] = p
        if t == 0:
            blank = p
        else:
            manh += MD[t * 16 + p]
    if manh == 0:
        return 0
    codes = 0
    da = db = dc = 0
    for gi, g in enumerate(GROUPS):
        code = 0
        for i, t in enumerate(g):
            code |= pos[t] << (i * 4)
        codes |= code << (gi * 20)
        if gi < 3:
            da += TAB[(gi << 20) + code]
        elif gi < 6:
            db += TAB[(gi << 20) + code]
        else:
            dc += TAB[(gi << 20) + code]
    m = da if da > db else db
    if dc > m:
        m = dc
    h = manh + 2 * m
    # Node: g, packed board, blank, prev blank cell, manh, h, codes,
    # da, db, dc.  Old group deltas are recomputed from codes on use,
    # so no per-group delta tuple is carried.  A* over f buckets:
    # pathmax (child h at least parent h - 1) makes f non-decreasing
    # along every path, so each bucket is entered once; nodes are
    # reopened when reached with a smaller g, and the goal is accepted
    # only when popped from the smallest f bucket, so g is optimal.
    buckets = [[] for _ in range(160)]
    buckets[h].append((0, packed, blank, -1, manh, h, codes, da, db, dc))
    best = {packed: 0}
    best_get = best.get
    cur = h
    nb = INFO
    tab = TAB
    by_g = itemgetter(0)
    blen = 160
    while True:
        bucket = buckets[cur]
        while bucket:
            g, packed, blank, prev, manh, h, codes, da, db, dc = bucket.pop()
            if best_get(packed) != g:
                continue
            if not manh:
                return g
            ng = g + 1
            hmin = h - 1
            for q, qshift, tinfo in nb[blank]:
                if q == prev:
                    continue
                tile = (packed >> qshift) & 15
                oa, sa, ob, sb, oc, sc, cadd, mdelta, pfactor = tinfo[tile]
                npacked = packed ^ tile * pfactor
                old = best_get(npacked)
                if old is not None and old <= ng:
                    continue
                best[npacked] = ng
                nmanh = manh + mdelta
                ncodes = codes + cadd
                nda = da - tab[oa + ((codes >> sa) & 1048575)] \
                    + tab[oa + ((ncodes >> sa) & 1048575)]
                ndb = db - tab[ob + ((codes >> sb) & 1048575)] \
                    + tab[ob + ((ncodes >> sb) & 1048575)]
                ndc = dc - tab[oc + ((codes >> sc) & 1048575)] \
                    + tab[oc + ((ncodes >> sc) & 1048575)]
                m = nda if nda > ndb else ndb
                if ndc > m:
                    m = ndc
                nh = nmanh + 2 * m
                if nh < hmin:
                    nh = hmin
                f = ng + nh
                if f >= blen:
                    buckets.extend([] for _ in range(f - blen + 32))
                    blen = f + 32
                buckets[f].append((ng, npacked, q, blank, nmanh, nh,
                                    ncodes, nda, ndb, ndc))
        cur += 1
        if cur >= blen:
            buckets.extend([] for _ in range(64))
            blen += 64
        if buckets[cur]:
            # First entry into this f bucket: sort by g only so the
            # deepest nodes pop first.  Children appended later have
            # larger g and pop before the sorted remainder.
            buckets[cur].sort(key=by_g)


def main():
    # Search allocates only acyclic tuples/dicts; refcounting frees
    # them, so cyclic GC is pure overhead here.
    gc.disable()
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if in_dir and out_dir:
        name = sorted(os.listdir(in_dir))[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        out_path = os.path.join(out_dir, os.path.splitext(name)[0] + ".out")
    elif os.path.isdir("/input"):
        name = sorted(os.listdir("/input"))[0]
        with open(os.path.join("/input", name), "rb") as f:
            data = f.read()
        out_path = os.path.join("/output", os.path.splitext(name)[0] + ".out")
    else:
        data = sys.stdin.buffer.read()
        out_path = None
    nums = list(map(int, data.split()))
    ans = []
    for i in range(0, len(nums) - 15, 16):
        ans.append(str(solve(nums[i:i + 16])))
    text = "\n".join(ans) + ("\n" if ans else "")
    if out_path is not None:
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
