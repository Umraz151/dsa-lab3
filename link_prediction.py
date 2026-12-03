# Link Prediction (Lab Exam 3) - Jaccard and Katz. Pure Python, no libraries.
import sys

BETA = 0.1      # Katz decay factor given in the question
MAX_L = 6       # Katz uses path lengths 2..6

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

def main():
    data_file = sys.argv[1] if len(sys.argv) > 1 else "contact-high-school-proj-graph.txt"
    k = int(sys.argv[2]) if len(sys.argv) > 2 else int(input("Enter K: "))
    adj = read_graph(data_file)
    pairs = non_edges(adj)
    print("nodes:", len(adj), "edges:", sum(len(s) for s in adj.values()) // 2,
          "non-edges:", len(pairs))
    write_output("Jaccard.txt", rank_jaccard(adj, pairs), k)
    write_output("Katz.txt", rank_katz(adj, pairs), k)
    print("Wrote Jaccard.txt and Katz.txt (top", k, ")")

if __name__ == "__main__":
    main()
