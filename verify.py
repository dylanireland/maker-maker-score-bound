"""Checks the finite claims of the paper "The first player's score in scoring Maker-Maker games".

The game. A hypergraph is a finite set of points together with some nonempty sets of points, the edges. Two players, Left and Right,
take turns, and Left begins. A move claims one free point. When all points are claimed, the score is the total weight of the edges
that belong completely to Left minus the total weight of the edges that belong completely to Right. (Without weights every edge
counts 1.) Left wants a large score, Right a small one. The value is the score when both play as well as possible.

The function solve knows the rules and nothing else. It finds values by looking at every position. Only the examples with 19 points
at the end are too large for it. For them the program adds up the values of the copies of G_3, which Left gets when she always answers
in the copy where Right has just moved. This is a lower bound, and the upper bound is that of Theorem 2.

Points are the numbers 0, 1, 2, ... and a set of points is stored as a number whose binary digits say which points are in it.

Run:  python3 verify.py        (Python 3, no other packages, less than a minute)
"""
import itertools
import json
import os
import random
import sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))


def claim(ok, text):
    if not ok:
        print("ERROR: this is not true:", text)
        sys.exit(1)


def mask(points):
    return sum(1 << p for p in points)


def solve(n, edges, left=0, right=0, left_moves=True):
    """The final score with best play. edges is a list of (set of points, weight). left and right are the points claimed already."""
    everything = (1 << n) - 1
    known = {}

    def value(l, r, lefts_turn):
        if (l, r) in known:
            return known[l, r]
        free = everything & ~(l | r)
        if not free:
            result = sum(w for e, w in edges if e & ~l == 0) - sum(w for e, w in edges if e & ~r == 0)
        else:
            options = []
            rest = free
            while rest:
                point = rest & -rest
                rest ^= point
                options.append(value(l | point, r, False) if lefts_turn else value(l, r | point, True))
            result = max(options) if lefts_turn else min(options)
        known[l, r] = result
        return result

    return value(left, right, left_moves)


def degree(edges, p):
    return sum(w for e, w in edges if e >> p & 1)


def double_bound(edges, p):
    """Twice the number c(p) of the paper: the weighted degree of p plus the weight of the edge {p}."""
    return degree(edges, p) + sum(w for e, w in edges if e == 1 << p)


def check_bound(n, edges):
    """Theorem 2: after the first move p the value is at most c(p). Returns the value of the whole game."""
    values = []
    for p in range(n):
        v = solve(n, edges, left=1 << p, left_moves=False)
        claim(2 * v <= double_bound(edges, p), "bound after the first move %d on %s" % (p, edges))
        values.append(v)
    return max(values)


# ---------------------------------------------------------------- the bound (Theorem 2) and the conjecture on small hypergraphs
hypergraphs = 0
equal = 0
for n in (1, 2, 3, 4):
    all_edges = range(1, 1 << n)
    for chosen in range(1 << len(all_edges)):
        edges = [(e, 1) for i, e in enumerate(all_edges) if chosen >> i & 1]
        v = check_bound(n, edges)
        delta = max(degree(edges, p) for p in range(n))
        claim(0 <= v and 2 * v <= delta + 1, "conjecture on %s" % edges)
        if all(e & (e - 1) for e, w in edges):
            claim(2 * v <= delta, "bound without one-point edges on %s" % edges)
        hypergraphs += 1
        equal += 2 * v == delta + 1
claim(hypergraphs == 2 + 8 + 128 + 32768, "number of hypergraphs")
print("The bound holds for all %d hypergraphs without repeated edges on 1 to 4 points; (Delta+1)/2 is reached by %d" % (hypergraphs, equal))

random.seed(2026)
for _ in range(1500):
    n = random.randint(4, 7)
    edges = [(e, random.randint(0, 9)) for e in random.sample(range(1, 1 << n), random.randint(1, 14))]
    check_bound(n, edges)
print("The bound holds for 1500 random hypergraphs with weights on 4 to 7 points")


# Equation (2) of the paper, the heart of the proof, for every first point p and every way to divide the other points among the players.
# Everything is doubled, so that all numbers are integers.
def inside(edges, s):
    return sum(w for e, w in edges if e & ~s == 0)


divisions = 0
for _ in range(400):
    n = random.randint(1, 6)
    edges = [(e, random.randint(0, 9)) for e in random.sample(range(1, 1 << n), random.randint(1, min(14, (1 << n) - 1)))]
    for p in range(n):
        x = 1 << p
        others = (1 << n) - 1 - x
        through = [(e ^ x, w) for e, w in edges if e & x and e != x]        # the edges through p, without p, count half
        smaller = through + [(e, 2 * w) for e, w in edges if not e & x]
        for s in range(1 << n):
            if s & x:
                continue
            r = others & ~s
            split = sum(w for e, w in through if e & s and e & r)
            claim(2 * (inside(edges, s | x) - inside(edges, r)) == double_bound(edges, p) + inside(smaller, s) - inside(smaller, r) - split,
                  "equation (2) on %s" % edges)
            divisions += 1
print("Equation (2) holds for 400 random hypergraphs with weights, in all %d ways to divide the points" % divisions)

# The remark after the proof: other ways to count points. A set e of points brings g(j) points when Left has j points of e, where g does
# not decrease and changes its sign when j becomes |e| - j. The bound is half of the largest change when one point changes its owner.
for _ in range(300):
    n = random.randint(3, 6)
    rules = []
    for e in random.sample(range(1, 1 << n), random.randint(1, 6)):
        size = bin(e).count("1")
        steps = [random.randint(0, 3) for _ in range(size)]
        steps = [steps[i] + steps[size - 1 - i] for i in range(size)]
        rules.append((e, [2 * sum(steps[:j]) - sum(steps) for j in range(size + 1)]))
    score = [sum(g[bin(e & s).count("1")] for e, g in rules) for s in range(1 << n)]
    claim(all(score[s] == -score[(1 << n) - 1 - s] for s in range(1 << n)), "the score changes its sign")

    def value(l, r):
        free = [1 << p for p in range(n) if not (l | r) >> p & 1]
        if not free:
            return score[l]
        if bin(l).count("1") == bin(r).count("1"):
            return max(value(l | p, r) for p in free)
        return min(value(l, r | p) for p in free)

    for p in range(n):
        change = max(score[s | 1 << p] - score[s] for s in range(1 << n) if not s >> p & 1)
        claim(2 * value(1 << p, 0) <= change, "bound for another way to count points")
print("The general form of the bound holds for 300 random games with other ways to count points")

# ---------------------------------------------------------------- Proposition 5: edges with one or two points
def alternating(n, edges):
    c = sorted((double_bound(edges, p) for p in range(n)), reverse=True)
    return sum(c[0::2]) - sum(c[1::2]), c


count = 0
for n in (1, 2, 3, 4):
    small = [e for e in range(1, 1 << n) if bin(e).count("1") <= 2]
    for chosen in range(1 << len(small)):
        edges = [(e, 1) for i, e in enumerate(small) if chosen >> i & 1]
        claim(2 * solve(n, edges) == alternating(n, edges)[0], "Proposition 5 on %s" % edges)
        count += 1
for _ in range(500):
    n = random.randint(5, 7)
    small = [e for e in range(1, 1 << n) if bin(e).count("1") <= 2]
    edges = [(e, random.randint(1, 9)) for e in random.sample(small, random.randint(1, len(small)))]
    v = solve(n, edges)
    total, c = alternating(n, edges)
    c.append(0)
    claim(2 * v == total, "Proposition 5 on %s" % edges)
    claim((2 * v == c[0]) == all(c[i] == c[i + 1] for i in range(1, n, 2)), "case of equality on %s" % edges)
    count += 1
print("Proposition 5 holds for %d hypergraphs whose edges have one or two points" % count)

for delta in range(1, 9):
    star = [(1, 1)] + [(1 | 1 << i, 1) for i in range(1, delta)]
    claim(solve(delta, star) == (delta + 1) // 2, "star with Delta = %d" % delta)
    star = [(1 | 1 << i, 1) for i in range(1, delta + 1)]
    claim(solve(delta + 1, star) == delta // 2, "star with %d edges with two points" % delta)
for n in (3, 5, 7):
    odd = [(1 << p, 1) for p in range(n)] + [(1 << p | 1 << (p + 1) % n, 1) for p in range(n)]
    claim(solve(n, odd) == 2 and degree(odd, 0) == 3, "cycle with one-point edges, n = %d" % n)
print("Stars with Delta = 1 to 8: value floor((Delta+1)/2) with the edge {x}, floor(Delta/2) without it")
print("Cycles of length 3, 5, 7 with all one-point edges: Delta = 3, value 2")

# ---------------------------------------------------------------- all edges have three points and contain point 0
count = 0
for n in (3, 4, 5, 6):
    pairs = list(itertools.combinations(range(1, n), 2))
    for chosen in range(1 << len(pairs)):
        edges = [(1 | mask(q), 1) for i, q in enumerate(pairs) if chosen >> i & 1]
        claim(4 * solve(n, edges) <= len(edges), "a quarter of the degree on %s" % edges)
        count += 1
print("When all edges have 3 points and share one of them, the value is at most Delta/4: %d hypergraphs on 3 to 6 points" % count)

# ---------------------------------------------------------------- Theorem 6: all edges have k points
def gadget(k):
    """The hypergraph G_k of the paper. Point 0 is x, 1 is p, 2 is q, then a_1, ..., a_s, then b_1, ..., b_s, with s = k - 1."""
    s = k - 1
    a = [3 + i for i in range(s)]
    b = [3 + s + i for i in range(s)]
    z = a + b
    result = [[0] + a, [0] + b]                                            # the two edges through x
    result += [[1, 2] + list(y) for y in itertools.combinations(z, s - 1)]  # p and q with s - 1 further points
    for y in itertools.combinations(z, s):
        one_of_each_pair = all((a[i] in y) != (b[i] in y) for i in range(s))
        if list(y) in (a, b):
            continue
        result.append(([1] if one_of_each_pair else [2]) + list(y))
    return 2 * k + 1, result


for k in range(3, 7):
    n, sets = gadget(k)
    edges = [(mask(e), 1) for e in sets]
    claim(all(len(set(e)) == k for e in sets) and len({e for e, w in edges}) == len(edges), "G_%d has different edges with %d points" % (k, k))
    claim(degree(edges, 0) == 2, "degree of x in G_%d" % k)
    s = k - 1
    claim(len(edges) == comb(2 * k - 1, k - 1), "number of edges of G_%d" % k)
    claim(degree(edges, 1) == comb(2 * s, s - 1) + 2 ** s - 2, "degree of p in G_%d" % k)
    claim(degree(edges, 2) == comb(2 * s, s - 1) + comb(2 * s, s) - 2 ** s, "degree of q in G_%d" % k)
    claim(all(degree(edges, p) == comb(2 * s, s - 1) for p in range(3, n)), "degree of the other points of G_%d" % k)
    claim(max(degree(edges, p) for p in range(1, n)) < comb(2 * k - 1, k - 1), "degrees in G_%d are small" % k)
    claim(solve(n, edges, left=1, left_moves=False) == 1, "G_%d: Left has x, Right moves, the value is 1" % k)
    print("G_%d: %d points, %d edges with %d points each, x has degree 2, the others at most %d; when Left has x and Right is to move, the value is 1"
          % (k, n, len(edges), k, max(degree(edges, p) for p in range(1, n))))


def left_strategy(k):
    """Plays Left's strategy from the proof on G_k without x against every play of Right. Returns the number of games."""
    n, sets = gadget(k)
    edges = [mask(e) for e in sets]
    s = k - 1
    partner = {**{3 + i: 3 + s + i for i in range(s)}, **{3 + s + i: 3 + i for i in range(s)}}
    row = {z: z >= 3 + s for z in partner}          # False: one of the a's, True: one of the b's
    games = 0

    def answer(left, right, last):
        """Left's answer. left and right are lists of points in the order in which they were claimed, last is Right's last point."""
        free = [z for z in range(1, n) if z not in left and z not in right]
        hubs_left = [h for h in (1, 2) if h in left]
        if len(hubs_left) == 2:
            return free[0]
        if last in (1, 2):
            other = 3 - last
            if other in free:
                return other                          # Right took one of p, q: take the other one
            return partner[[z for z in right if z > 2][0]]  # Left had answered Right's first point with p: now take its partner
        if not hubs_left:
            return 1                                  # Right began with a point of Z: take p
        if 3 - hubs_left[0] in free:
            return 3 - hubs_left[0]                   # Right did not take q: take it
        if hubs_left[0] == 1:
            return partner[last]                      # Left has p: always take the partner
        # Left has q. She wants a full pair in one hand, or all a's in one hand and all b's in the other.
        mine = [z for z in left if z > 2]
        his = [z for z in right if z > 2]
        if any(partner[z] in his for z in his) or any(partner[z] in mine for z in mine):
            return free[0]
        if len(his) > 1:
            waiting = partner[mine[-1]]               # the partner of her last point
            if waiting in free:
                return waiting                        # Right took something else: complete the pair
        first = his[0]
        untouched = [z for z in free if partner[z] in free and row[z] != row[first]]
        return untouched[0] if untouched else partner[first]

    def play(left, right):
        nonlocal games
        free = [z for z in range(1, n) if z not in left and z not in right]
        if not free:
            l, r = mask(left) | 1, mask(right)
            t = sum(e & ~l == 0 for e in edges) - sum(e & ~r == 0 for e in edges)
            claim(t >= 1, "the strategy gives Left at least 1 on G_%d" % k)
            games += 1
            return
        for z in free:
            m = answer(left, right + [z], z)
            claim(m != z and m in free, "the strategy gives a legal move")
            play(left + [m], right + [z])

    play([], [])
    return games


for k in (3, 4, 5):
    print("G_%d: Left's strategy from the proof gets at least 1 in all %d games" % (k, left_strategy(k)))


# The end positions in the proof of Lemma 7: Left has x and k other points of G_k, Right has the other k points.
for k in range(3, 7):
    n, sets = gadget(k)
    edges = [mask(e) for e in sets]
    s = k - 1
    row_a, row_b = set(range(3, 3 + s)), set(range(3 + s, 3 + 2 * s))
    ends = wins = 0
    for mine in itertools.combinations(range(1, n), k):
        y = set(mine) - {1, 2}
        one_of_each_pair = all((3 + i in y) != (3 + s + i in y) for i in range(s))
        case_a = 1 in mine and 2 in mine
        case_b = 1 in mine and 2 not in mine and one_of_each_pair
        case_c = 2 in mine and 1 not in mine and (y in (row_a, row_b) or not one_of_each_pair)
        l = mask(mine) | 1
        r = (1 << n) - 1 - l
        ends += 1
        if case_a or case_b or case_c:
            claim(sum(e & ~l == 0 for e in edges) - sum(e & ~r == 0 for e in edges) >= 1, "end position of G_%d with %s" % (k, mine))
            wins += 1
    print("G_%d: in cases (a), (b), (c) of the proof, which are %d of the %d end positions, the score is at least 1" % (k, wins, ends))


def glued(k, copies):
    """Copies of G_k that share the point x."""
    n, sets = gadget(k)
    return 1 + copies * (n - 1), [[0 if p == 0 else p + j * (n - 1) for p in e] for j in range(copies) for e in sets]


n, sets = glued(3, 2)
edges = [(mask(e), 1) for e in sets]
claim(solve(n, edges, left=1, left_moves=False) == 2, "two copies of G_3")
print("Two copies of G_3 that share x: when Left has x and Right is to move, the value is 2")

# ---------------------------------------------------------------- the question at the end: small degree and pairs
pairs = list(itertools.combinations(range(5), 2))      # the ten points are the pairs of 0..4, an edge consists of the four pairs that contain i
edges = [(mask(j for j, pair in enumerate(pairs) if i in pair), 1) for i in range(5)]
claim(all(bin(e).count("1") == 4 for e, w in edges) and all(degree(edges, p) == 2 for p in range(10)), "example with k = 4 and degree 2")
claim(solve(10, edges) == 0, "example with k = 4 and degree 2 has value 0")
print("An example with k = 4 and all degrees 2 has value 0, as the pairing argument says")

# ---------------------------------------------------------------- the examples written out in the data file
with open(os.path.join(HERE, "examples.json")) as f:
    data = json.load(f)

lines = [set(e) for e in data["Fano plane"]["edges"]]
for four in itertools.combinations(range(7), 4):
    full = sum(line <= set(four) for line in lines)
    rest = set(range(7)) - set(four)
    claim(full == 1 and rest not in lines or full == 0 and rest in lines, "four points of the Fano plane")
print("Fano plane: each of the 35 sets of four points contains exactly one line, or none, and then the other three points are a line")


def sum_of_parts(n, sets, parts):
    """What Left gets at least when she takes point 0 first. The other points form parts of even size, and every edge lies in one part,
    apart from point 0. Left always answers in the part where Right has just moved. So she gets the sum of the values of the parts."""
    claim(sorted(p for part in parts for p in part) == list(range(1, n)), "the parts contain every point other than 0 once")
    total = placed = sum(e == (0,) for e in sets)                    # the edge {x}, if it is there, belongs to Left
    for part in parts:
        claim(len(part) % 2 == 0, "every part is even")
        number = {0: 0, **{p: i + 1 for i, p in enumerate(part)}}
        there = [e for e in sets if e != (0,) and set(e) <= set(number)]
        placed += len(there)
        total += solve(len(part) + 1, [(mask(number[p] for p in e), 1) for e in there], left=1, left_moves=False)
    claim(placed == len(sets), "every edge lies in a part")
    return total


for name, item in data.items():
    sets = [tuple(sorted(e)) for e in item["edges"]]
    edges = [(mask(e), 1) for e in sets]
    n = item["points"]
    claim(len(set(sets)) == len(sets) and all(0 <= p < n for e in sets for p in e), name + ": edges")
    claim(max(degree(edges, p) for p in range(n)) == item["largest degree"], name + ": largest degree")
    if n <= 13:
        claim(solve(n, edges) == item["value"], name + ": value")
        print("%s: %d points, %d edges, largest degree %d, value %d" % (name, n, len(edges), item["largest degree"], item["value"]))
        continue
    # Too large for a search in Python. Left's strategy gives a lower bound, and Theorem 2 gives an upper bound. The same is done after
    # adding the edge {x}, the edge {x, p, q} of one copy, or both.
    claim(item["value"] == item["largest degree"] // 2 == sum_of_parts(n, sets, item["parts"]), name + ": value")
    for more, d in (([], 6), ([(0, 1, 2)], 7)):
        for alone in ([], [(0,)]):
            larger = sets + more + alone
            edges = [(mask(e), 1) for e in larger]
            claim(len(set(larger)) == len(larger), name + ": no edge is repeated")
            claim(max(degree(edges, p) for p in range(n)) == d + len(alone), name + ": largest degree with more edges")
            low = sum_of_parts(n, larger, item["parts"])
            high = max(double_bound(edges, p) for p in range(n)) // 2
            claim(low == high == (d + 2 * len(alone)) // 2, name + ": value with more edges")
            print("%s%s%s: %d points, %d edges, largest degree %d, Left gets at least %d, and the bound gives at most %d"
                  % (name, " and {x,p,q}" if more else "", " and {x}" if alone else "", n, len(edges), d + len(alone), low, high))

print("CONFIRMED")
