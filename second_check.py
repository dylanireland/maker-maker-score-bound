"""A second check of the main finite claims of the paper, by other methods and without code of verify.py.

1. The bound for all hypergraphs on at most 4 points. Here a position is seen from the player who has to move: "mine" and "yours".
   The rules treat both players alike, so one table for both is enough. It is filled from the end of the game to its beginning.
2. The hypergraphs G_k for k = 3 to 6. A final result depends only on the set of points that Left has. The program marks the final
   sets that give Left at least t, and goes back round by round: a position is good for Left when she has an answer to every move of Right.
3. The hypergraph with 19 points made of three copies of G_3, solved completely, first move included. Two positions count as the same
   when a symmetry of one copy, or an exchange of the copies, takes one into the other.

Run:  python3 second_check.py        (Python 3, no other packages, less than a minute)
"""
import json
import os
import sys
from itertools import combinations, permutations

folder = os.path.dirname(os.path.abspath(__file__))


def must(condition, what):
    if not condition:
        sys.exit("ERROR: " + what)


# ------------------------------------------------------------------ 1. small hypergraphs, one table for both players
def layers(n):
    """All positions (mine, yours) in which the player to move has as many points as the other or one point less, fullest first."""
    found = []
    for word in range(3 ** n):
        mine = yours = 0
        rest = word
        for point in range(n):
            rest, digit = divmod(rest, 3)
            if digit == 1:
                mine += 1 << point
            elif digit == 2:
                yours += 1 << point
        a, b = bin(mine).count("1"), bin(yours).count("1")
        if a == b or a + 1 == b:
            found.append((a + b, mine, yours))
    found.sort(reverse=True)
    return [(mine, yours, [1 << p for p in range(n) if not (mine | yours) >> p & 1]) for total, mine, yours in found]


tested = reached = 0
for n in range(1, 5):
    order = layers(n)
    sets = list(range(1, 2 ** n))
    for code in range(2 ** len(sets)):
        family = [s for i, s in enumerate(sets) if code >> i & 1]
        inside = [sum(1 for s in family if s & whole == s) for whole in range(2 ** n)]     # edges inside each set of points
        table = {}
        for mine, yours, free in order:
            if free:
                table[mine, yours] = max(-table[yours, mine | point] for point in free)
            else:
                table[mine, yours] = inside[mine] - inside[yours]
        degrees = [sum(1 for s in family if s >> p & 1) for p in range(n)]
        for p in range(n):
            after = -table[0, 1 << p]                    # the first player took p, the other one moves
            must(2 * after <= degrees[p] + (1 << p in family), "bound fails for %s, first point %d" % (family, p))
        must(0 <= 2 * table[0, 0] <= max(degrees) + 1, "conjecture fails for %s" % family)
        tested += 1
        reached += 2 * table[0, 0] == max(degrees) + 1
must(tested == 32906, "number of hypergraphs")
print("the bound holds for %d hypergraphs on at most 4 points, with equality in the conjecture for %d" % (tested, reached))


# ------------------------------------------------------------------ 2. G_k, rounds from the end
def edge_test(k):
    """Points of G_k without x: 'p', 'q' and (side, i) with side 0 for a_i and side 1 for b_i. Tells whether a set of k points is an edge."""
    def is_edge(points):
        hubs = {t for t in points if t in ("p", "q")}
        others = [t for t in points if t not in ("p", "q")]
        numbers = [i for side, i in others]
        if len(hubs) == 2:
            return True
        if not hubs:
            return False
        if len(set(numbers)) < len(numbers):             # some a_i and b_i are both there
            return hubs == {"q"}
        return hubs == {"p"} and len({side for side, i in others}) == 2
    return is_edge


def result_after_x(k):
    points = ["p", "q"] + [(side, i) for side in (0, 1) for i in range(k - 1)]
    bit = {t: 1 << j for j, t in enumerate(points)}
    everything = 4 ** k - 1
    is_edge = edge_test(k)
    edges = {sum(bit[t] for t in c) for c in combinations(points, k) if is_edge(c)}
    links = [sum(bit[side, i] for i in range(k - 1)) for side in (0, 1)]
    gain = {}
    for c in combinations(points, k):
        l = sum(bit[t] for t in c)
        gain[l] = sum(1 for a in links if a & l == a) + (l in edges) - (everything ^ l in edges)

    def left_gets(t):
        good = {(l, everything ^ l) for l in gain if gain[l] >= t}
        for claimed in range(k - 1, -1, -1):             # both players have so many points, Right moves
            before = set()
            for c in combinations(bit.values(), claimed):
                l = sum(c)
                for d in combinations([b for b in bit.values() if not b & l], claimed):
                    r = sum(d)
                    free = [b for b in bit.values() if not b & (l | r)]
                    if all(any(m != b and (l | m, r | b) in good for m in free) for b in free):
                        before.add((l, r))
            good = before
        return (0, 0) in good

    return len(edges) + 2, left_gets(1), left_gets(2)


for k in (3, 4, 5, 6):
    number, one, two = result_after_x(k)
    must(one and not two, "G_%d" % k)
    print("G_%d has %d edges; when Left has x and Right moves, Left can get 1 and not 2" % (k, number))

with open(os.path.join(folder, "examples.json")) as f:
    examples = json.load(f)
for k in (3, 4):
    is_edge = edge_test(k)
    names = {0: "x", 1: "p", 2: "q"}
    for i in range(k - 1):
        names[3 + i] = (0, i)
        names[3 + k - 1 + i] = (1, i)
    listed = {frozenset(names[v] for v in e) for e in examples["G_%d" % k]["edges"]}
    built = {frozenset(c) for c in combinations([names[v] for v in range(1, 2 * k + 1)], k) if is_edge(c)}
    built |= {frozenset(["x"] + [(side, i) for i in range(k - 1)]) for side in (0, 1)}
    must(listed == built, "the list of edges of G_%d in examples.json" % k)
print("the edges of G_3 and G_4 in examples.json are those of the definition")

# ------------------------------------------------------------------ 3. three copies of G_3 with a common point x, complete search
big = examples["three copies of G_3"]
must(big["points"] == 19 and len(big["edges"]) == len({frozenset(e) for e in big["edges"]}) == 30, "size of the large example")
must(all(len(e) == 3 for e in big["edges"]), "edges of the large example")
must(max(sum(v in e for e in big["edges"]) for v in range(19)) == 6, "degrees of the large example")
copies = []
for part in big["parts"]:
    place = {v: i for i, v in enumerate(part)}
    through_x = sorted(tuple(sorted(place[v] for v in e if v)) for e in big["edges"] if 0 in e and set(e) <= set(part) | {0})
    away = sorted(tuple(sorted(place[v] for v in e)) for e in big["edges"] if set(e) <= set(part))
    copies.append((through_x, away))
must(copies[0] == copies[1] == copies[2] and sum(len(a) + len(b) for a, b in copies) == 30, "the three copies are equal and hold all edges")
through_x, away = copies[0]

moves_of = {}
symmetries = [s for s in permutations(range(6))
              if sorted(tuple(sorted(s[v] for v in e)) for e in through_x) == through_x
              and sorted(tuple(sorted(s[v] for v in e)) for e in away) == away]
representative = {}


def normal(state):                                       # state of one copy: a tuple of six letters, "." free, "L", "R"
    if state not in representative:
        for other in {tuple(state[s[i]] for i in range(6)) for s in symmetries}:
            representative[other] = min(tuple(state[s[i]] for i in range(6)) for s in symmetries)
    return representative[state]


def followers(state, player):
    if (state, player) not in moves_of:
        moves_of[state, player] = {normal(state[:i] + (player,) + state[i + 1:]) for i in range(6) if state[i] == "."}
    return moves_of[state, player]


def count(state, owner_of_x):
    """What a finished copy brings: edges of Left minus edges of Right."""
    total = 0
    for e in away:
        total += all(state[v] == "L" for v in e) - all(state[v] == "R" for v in e)
    for e in through_x:
        if all(state[v] == owner_of_x for v in e):
            total += 1 if owner_of_x == "L" else -1
    return total


sys.setrecursionlimit(5000)
memory = {}


def best(x, parts, player):
    key = (x, parts)
    if key in memory:
        return memory[key]
    results = []
    other = "R" if player == "L" else "L"
    if x == ".":
        results.append(best(player, parts, other))
    for i in range(3):
        if i and parts[i] == parts[i - 1]:
            continue
        for new in followers(parts[i], player):
            results.append(best(x, tuple(sorted(parts[:i] + (new,) + parts[i + 1:])), other))
    if not results:
        memory[key] = sum(count(p, x) for p in parts)
    else:
        memory[key] = max(results) if player == "L" else min(results)
    return memory[key]


start = (("." ,) * 6,) * 3
answer = best(".", start, "L")
must(answer == big["value"] == 3, "value of the large example is %d" % answer)
print("three copies of G_3: value %d, largest degree 6, found by a complete search (%d positions up to symmetry)" % (answer, len(memory)))
print("CONFIRMED")
