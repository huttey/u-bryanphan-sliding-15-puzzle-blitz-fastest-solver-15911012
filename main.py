import os
import sys
import zlib
import base64

GROUPS = ((1, 2, 5, 6, 3), (4, 7, 8, 11, 12), (9, 10, 13, 14, 15),
          (3, 4, 7, 8, 2), (1, 5, 6, 9, 10), (11, 12, 13, 14, 15))

# neighbours of each cell: (cell, shift)
NB = []
for _p in range(16):
    _r, _c = divmod(_p, 4)
    _ns = []
    if _r > 0:
        _ns.append((_p - 4, (_p - 4) * 4))
    if _r < 3:
        _ns.append((_p + 4, (_p + 4) * 4))
    if _c > 0:
        _ns.append((_p - 1, (_p - 1) * 4))
    if _c < 3:
        _ns.append((_p + 1, (_p + 1) * 4))
    NB.append(tuple(_ns))

# MD[tile*16+pos]
MD = [0] * 256
for _t in range(1, 16):
    _gr, _gc = divmod(_t - 1, 4)
    for _p in range(16):
        MD[_t * 16 + _p] = abs(_gr - _p // 4) + abs(_gc - _p % 4)

# flat Manhattan delta: DLT[tile<<8 | from<<4 | to]
DLT = [0] * 4096
for _t in range(16):
    for _q in range(16):
        for _b in range(16):
            DLT[(_t << 8) | (_q << 4) | _b] = MD[_t * 16 + _b] - MD[_t * 16 + _q]

# tile -> (group index in division A, code shift, group index in division B, code shift)
TG = [None] * 16
for _gi, _g in enumerate(GROUPS):
    for _i, _t in enumerate(_g):
        if _gi < 3:
            TG[_t] = [_gi, _i * 4, 0, 0]
        else:
            TG[_t][2] = _gi
            TG[_t][3] = _i * 4
TG = [tuple(x) if x else (0, 0, 0, 0) for x in TG]

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "table.txt"), "rb") as _f:
    _raw = zlib.decompress(base64.b64decode(_f.read()))
TAB = [_raw[i * 1048576:(i + 1) * 1048576] for i in range(6)]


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
    codes = []
    deltas = []
    for gi, g in enumerate(GROUPS):
        code = 0
        for i, t in enumerate(g):
            code |= pos[t] << (i * 4)
        codes.append(code)
        deltas.append(TAB[gi][code])
    da = deltas[0] + deltas[1] + deltas[2]
    db = deltas[3] + deltas[4] + deltas[5]
    h = manh + 2 * (da if da > db else db)
    # node: g first so a bucket sort puts deepest nodes last (popped first);
    # then packed, blank, prev, manh, h, codes, deltas, da, db
    start = (0, packed, blank, -1, manh, h, tuple(codes), tuple(deltas), da, db)
    buckets = [[] for _ in range(160)]
    buckets[h].append(start)
    best = {packed: 0}
    best_get = best.get
    cur = h
    nb = NB
    tg = TG
    tab = TAB
    dlt = DLT
    while True:
        while cur < len(buckets) and not buckets[cur]:
            cur += 1
            if cur < len(buckets) and buckets[cur]:
                # deepest-g first within this f bucket; children appended
                # later have larger g and pop before the sorted remainder
                buckets[cur] = sorted(buckets[cur])
        bucket = buckets[cur]
        node = bucket.pop()
        g, packed, blank, prev, manh, h, codes, deltas, da, db = node
        if best_get(packed) != g:
            continue
        if manh == 0:
            return g
        ng = g + 1
        bshift = blank * 4
        hmin = h - 1
        for q, qshift in nb[blank]:
            if q == prev:
                continue
            tile = (packed >> qshift) & 15
            npacked = packed ^ (tile << qshift) ^ (tile << bshift)
            old = best_get(npacked)
            if old is not None and old <= ng:
                continue
            best[npacked] = ng
            nmanh = manh + dlt[(tile << 8) | (q << 4) | blank]
            ga, sa, gb, sb = tg[tile]
            step = blank - q
            nca = codes[ga] + (step << sa)
            ncb = codes[gb] + (step << sb)
            nda_val = tab[ga][nca]
            ndb_val = tab[gb][ncb]
            nda = da - deltas[ga] + nda_val
            ndb = db - deltas[gb] + ndb_val
            nh = nmanh + 2 * (nda if nda > ndb else ndb)
            if nh < hmin:
                nh = hmin
            ncodes = list(codes)
            ncodes[ga] = nca
            ncodes[gb] = ncb
            ndeltas = list(deltas)
            ndeltas[ga] = nda_val
            ndeltas[gb] = ndb_val
            f = ng + nh
            if f >= len(buckets):
                buckets.extend([] for _ in range(f - len(buckets) + 32))
            buckets[f].append((ng, npacked, q, blank, nmanh, nh,
                                tuple(ncodes), tuple(ndeltas), nda, ndb))


def main():
    if os.path.isdir("/input"):
        name = os.listdir("/input")[0]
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
