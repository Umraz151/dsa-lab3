# Link Prediction (Lab Exam 3) - Jaccard and Katz. Pure Python, no libraries.
# Run:  python link_prediction.py        (asks "Enter K", then writes Jaccard.txt and Katz.txt)
# Test: python link_prediction.py test   (runs 5 small checks)
import os
import sys

BETA = 0.1      # Katz decay factor given in the question
MAX_L = 6       # Katz uses path lengths 2..6

# The data file is looked for next to this script, whatever folder the terminal is in.
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(HERE, "contact-high-school-proj-graph.txt")


def read_graph(filename):
    """Read lines 'i j w' and build adjacency lists: dict node -> set of neighbours.
    Weight w is ignored. Self edges and repeated edges are skipped."""
    adj = {}
    f = open(filename)
    for line in f:
        parts = line.split()
        if len(parts) < 2:
            continue
        a, b = int(parts[0]), int(parts[1])
        if a == b:
            continue
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    f.close()
    return adj


def non_edges(adj):
    """All pairs (u, v) with u < v that are NOT edges. This is U - E."""
    nodes = sorted(adj)
    result = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if nodes[j] not in adj[nodes[i]]:
                result.append((nodes[i], nodes[j]))
    return result


def jaccard(adj, u, v):
    """|common neighbours| / |all neighbours of u or v|."""
    union = len(adj[u] | adj[v])
    if union == 0:
        return 0.0
    return len(adj[u] & adj[v]) / union


def katz_from(adj, source):
    """Return dict target -> Katz score, for one source node.
    count[x] = number of walks of the current length l from source to x.
    Each step: new_count[y] += count[x] for every neighbour y of x (BFS-like level by level)."""
    score = {}
    count = {source: 1}                 # length 0
    for l in range(1, MAX_L + 1):
        new_count = {}
        for x in count:
            for y in adj[x]:
                new_count[y] = new_count.get(y, 0) + count[x]
        count = new_count
        if l >= 2:
            for t in count:
                score[t] = score.get(t, 0.0) + (BETA ** l) * count[t]
    return score


def rank_jaccard(adj, pairs):
    scored = [(jaccard(adj, u, v), u, v) for (u, v) in pairs]
    scored.sort(key=lambda s: (-s[0], s[1], s[2]))   # high score first, ties by node ids
    return scored


def rank_katz(adj, pairs):
    table = {}
    for n in adj:
        table[n] = katz_from(adj, n)
    scored = [(table[u].get(v, 0.0), u, v) for (u, v) in pairs]
    scored.sort(key=lambda s: (-s[0], s[1], s[2]))
    return scored


def write_output(filename, scored, k):
    f = open(filename, "w")
    for score, u, v in scored[:k]:
        f.write("%d %d %.6f\n" % (u, v, score))
    f.close()


def ask_k(limit):
    """Ask until the user types a whole number from 0 to limit (limit = number of non-edges)."""
    while True:
        text = input("Enter K (0 to %d): " % limit).strip()
        if text.isdigit() and 0 <= int(text) <= limit:
            return int(text)
        print("Please type a whole number between 0 and", limit)


def run_tests():
    # Small graph: edges 1-2, 1-3, 2-3, 3-4, 4-5
    adj = {1: {2, 3}, 2: {1, 3}, 3: {1, 2, 4}, 4: {3, 5}, 5: {4}}
    assert non_edges(adj) == [(1, 4), (1, 5), (2, 4), (2, 5), (3, 5)]       # U - E
    assert abs(jaccard(adj, 1, 4) - 1 / 3) < 1e-9                           # common 1, union 3
    assert jaccard(adj, 1, 5) == 0.0
    s = katz_from(adj, 1)
    assert abs(s[5] - 0.001157) < 1e-9                                      # hand-computed
    r = rank_jaccard(adj, non_edges(adj))
    assert r[0][0] == 1 / 3 and r[-1][0] == 0.0                             # highest first
    assert abs(katz_from(adj, 1)[4] - katz_from(adj, 4)[1]) < 1e-12         # symmetric
    print("all tests passed")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        run_tests()
        return
    adj = read_graph(DATA_FILE)
    pairs = non_edges(adj)
    print("nodes:", len(adj), "edges:", sum(len(s) for s in adj.values()) // 2,
          "non-edges:", len(pairs))
    k = ask_k(len(pairs))
    write_output(os.path.join(HERE, "Jaccard.txt"), rank_jaccard(adj, pairs), k)
    write_output(os.path.join(HERE, "Katz.txt"), rank_katz(adj, pairs), k)
    print("Wrote Jaccard.txt and Katz.txt (top", k, ") in", HERE)


if __name__ == "__main__":
    main()
