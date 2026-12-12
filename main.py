import os
from _operator import itemgetter

# Units 0-8 rows, 9-17 columns, 18-26 boxes.
UNITS = [[r * 9 + c for c in range(9)] for r in range(9)] + [[r * 9 + c for r in range(9)] for c in range(9)] + [
    [(b // 3 * 3 + k // 3) * 9 + b % 3 * 3 + k % 3 for k in range(9)] for b in range(9)]
GET = [itemgetter(*u) for u in UNITS]
UR = [i // 9 for i in range(81)]
UC = [9 + i % 9 for i in range(81)]
UB = [18 + i // 27 * 3 + i % 9 // 3 for i in range(81)]
PEERS = []
for i in range(81):
    s = set(UNITS[UR[i]] + UNITS[UC[i]] + UNITS[UB[i]])
    s.discard(i)
    PEERS.append(tuple(s))
POPX = [m.bit_count() or 99 for m in range(512)]
POPGET = POPX.__getitem__
DIG = {1 << k: str(k + 1) for k in range(9)}
BITOF = [0] * 256
for i in range(9):
    BITOF[49 + i] = 1 << i
del i, s


def propagate(cand, val, P, stack):
    # stack holds (cell, bit) assignments; solved cells keep cand 0
    pop = stack.pop
    push = stack.append
    while stack:
        bit = pop()
        i = pop()
        v = val[i]
        if v:
            if v != bit:
                return False
            continue
        if not cand[i] & bit:
            return False
        val[i] = bit
        cand[i] = 0
        P[UR[i]] |= bit
        P[UC[i]] |= bit
        P[UB[i]] |= bit
        for p in PEERS[i]:
            m = cand[p]
            if m & bit:
                m ^= bit
                if not m:
                    return False
                cand[p] = m
                if not m & (m - 1):
                    push(p)
                    push(m)
    return True


def search(cand, val, P):
    stack = []
    while True:
        found = False
        for k in range(27):
            if P[k] == 511:
                continue
            a, b, c, d, e, f, g, h, j = GET[k](cand)
            o = a | b
            t = a & b
            t |= o & c
            o |= c
            t |= o & d
            o |= d
            t |= o & e
            o |= e
            t |= o & f
            o |= f
            t |= o & g
            o |= g
            t |= o & h
            o |= h
            t |= o & j
            o |= j
            if o | P[k] != 511:
                return None
            o &= ~t
            if o:
                for x in UNITS[k]:
                    y = cand[x] & o
                    if y:
                        if y & (y - 1):
                            return None
                        stack.append(x)
                        stack.append(y)
                if not propagate(cand, val, P, stack):
                    return None
                found = True
        if not found:
            break
    counts = list(map(POPGET, cand))
    bc = min(counts)
    if bc == 99:
        return val
    best = counts.index(bc)
    bm = cand[best]
    while bm:
        bit = bm & -bm
        bm ^= bit
        c2 = cand[:]
        v2 = val[:]
        P2 = P[:]
        if propagate(c2, v2, P2, [best, bit]):
            res = search(c2, v2, P2)
            if res is not None:
                return res
    return None


def solve(p):
    val = [BITOF[ch] for ch in p]
    P = []
    for g in GET:
        a, b, c, d, e, f, h, j, k = g(val)
        P.append(a | b | c | d | e | f | h | j | k)
    cand = [0] * 81
    stack = []
    for i in range(81):
        if not val[i]:
            m = 511 & ~(P[UR[i]] | P[UC[i]] | P[UB[i]])
            cand[i] = m
            if not m & (m - 1):
                stack.append(i)
                stack.append(m)
    if stack and not propagate(cand, val, P, stack):
        return None
    res = search(cand, val, P)
    return "".join([DIG[b] for b in res])


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(ind)
    name = ([n for n in names if n.endswith(".in")] or names)[0]
    data = open(os.path.join(ind, name), "rb").read().split()
    t = int(data[0])
    memo = {}
    out = []
    for line in data[1:1 + t]:
        key = line.replace(b".", b"0")
        s = memo.get(key)
        if s is None:
            s = memo[key] = solve(key)
        out.append(s)
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(outd, stem + ".out"), "w") as f:
        f.write("\n".join(out) + "\n")


main()
