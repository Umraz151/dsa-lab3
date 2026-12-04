# Link Prediction - Design and Function Explanation

## Run

```
python link_prediction.py          (type K, press Enter)
python link_prediction.py test     (5 small tests, prints: all tests passed)
```

Works from any folder. The data file `contact-high-school-proj-graph.txt` is read from the folder of the script. Jaccard.txt and Katz.txt are written there too. K can be 0 up to 47483 (number of non-edges). Anything else asks again.

Show sir: `nodes: 327 edges: 5818 non-edges: 47483`, then Jaccard.txt and Katz.txt (each line: `person1 person2 score`).

## Design
- Graph = adjacency lists: dict, node -> set of neighbours (undirected, both directions stored). Weights ignored.
- U - E (non-edges) = every pair (u, v), u < v, not in the adjacency list. 327 nodes, 5818 edges, 47483 non-edges.
- Each non-edge gets a Jaccard score and a Katz score. Sort high to low, write top K (format: u v score).
- Katz: sum over l = 2..6 of 0.1^l * (number of length-l connections between u and v). Counted level by level from each source (BFS style): count[x] at length l gives count[y] at length l+1 for each neighbour y. This counts walks (a node may repeat), the usual Katz definition. The PDF says paths, see question 5 below.

## Functions
- read_graph(filename): reads each "i j w" line, ignores w, adds j to i's set and i to j's set. Sets avoid duplicates; a == b skipped.
- non_edges(adj): two loops over sorted nodes, keeps the pair only if v is not in adj[u].
- jaccard(adj, u, v): len(common neighbours) / len(union of neighbours). `&` is intersection, `|` is union.
- katz_from(adj, source): count = {source: 1}. Repeat MAX_L times: new_count[y] += count[x] for each neighbour y of each x. From l = 2 add BETA**l * count to score.
- rank_jaccard / rank_katz: list of (score, u, v), sort by -score (highest first), ties by node ids.
- write_output(filename, scored, k): writes the first k lines.
- ask_k(limit): asks until K is a whole number from 0 to limit.
- main(): builds graph, asks K, ranks, writes both files.

---

# Likely exam questions (open book: find your question, copy the change)

Each change goes into link_prediction.py. New scores work with the ranker in question 1.

## 1. Add a new score (needs a ranker for any score)
**Question:** "Add one more score and write it to a third file."
**Idea:** A score is just a function f(adj, u, v) that returns a number. Write one generic ranker that takes the function, then write the file.
```python
def rank_by(adj, pairs, func):
    scored = [(func(adj, u, v), u, v) for (u, v) in pairs]
    scored.sort(key=lambda s: (-s[0], s[1], s[2]))
    return scored
# in main():  write_output("Other.txt", rank_by(adj, pairs, common), k)
```

## 2. Common neighbours
**Question:** "Score = number of common friends."
**Idea:** Intersection of the two neighbour sets, count it. Same as Jaccard without the division.
```python
def common(adj, u, v):
    return len(adj[u] & adj[v])
```

## 3. Adamic-Adar
**Question:** "Each common friend w counts 1 / log(number of friends of w)."
**Idea:** Loop over the common friends. Friends with few friends count more. Needs `import math` at the top. A common friend has at least 2 friends, so log is never 0.
```python
import math
def adamic(adj, u, v):
    return sum(1 / math.log(len(adj[w])) for w in adj[u] & adj[v])
```

## 4. Preferential attachment (and Resource Allocation)
**Question:** "Score = degree(u) x degree(v)."
**Idea:** Degree = size of the neighbour set. Resource allocation is the same loop as Adamic-Adar with 1/degree.
```python
def pref(adj, u, v):
    return len(adj[u]) * len(adj[v])

def resource(adj, u, v):
    return sum(1 / len(adj[w]) for w in adj[u] & adj[v])
```

## 5. Katz with simple paths (no repeated person) instead of walks
**Question:** "Count only paths where no node repeats."
**Idea:** Depth-first search from u. Keep a visited set, add a neighbour, go deeper, remove it again (backtrack). When we reach v, count the path by its length. Stop when length is above MAX_L. Slower than the BFS version, but fine for one pair. Use it as the score function with rank_by.
```python
def simple_katz(adj, u, v):
    counts = [0] * (MAX_L + 1)
    def dfs(x, visited, length):
        if length > MAX_L:
            return
        if x == v:
            counts[length] += 1
            return
        for y in adj[x]:
            if y not in visited:
                visited.add(y)
                dfs(y, visited, length + 1)
                visited.remove(y)
    dfs(u, {u}, 0)
    return sum((BETA ** l) * counts[l] for l in range(2, MAX_L + 1))
# check on the 5-node test graph: walks 0.001157, simple paths 0.0011
```
For all 47483 pairs this is slow. If asked, run it only on the top pairs or small K.

## 6. Different beta or different max length
**Question:** "Use beta = 0.05" or "paths of length 2 to 4".
**Idea:** Only the two numbers at the top change.
```python
BETA = 0.05
MAX_L = 4
```
To type them at run time, in main() before ranking: `BETA = float(input("beta: "))` and `MAX_L = int(input("max length: "))`. Put `global BETA, MAX_L` as the first line of main().

## 7. Different output format
**Question:** "Write as `u,v,score` with 3 decimals" or "write score first".
**Idea:** Only the write line in write_output() changes.
```python
f.write("%d,%d,%.3f\n" % (u, v, score))      # comma separated, 3 decimals
f.write("%.6f %d %d\n" % (score, u, v))      # score first
f.write("(%d, %d) -> %.6f\n" % (u, v, score))
```

## 8. Top K for each person
**Question:** "For every person, list the K best new friends."
**Idea:** Go through the ranked list (best first). For both people of the pair, add the other one if that person has fewer than K entries.
```python
def top_k_per_node(scored, k):
    best = {}
    for score, u, v in scored:
        for a, b in ((u, v), (v, u)):
            best.setdefault(a, [])
            if len(best[a]) < k:
                best[a].append((b, score))
    return best
# print one person:  print(top_k_per_node(rank_jaccard(adj, pairs), 3)[17])
```

## 9. Score for one given pair, or the neighbours of one person
**Question:** "Give the Jaccard / Katz of persons 17 and 94" or "print friends of 17".
**Idea:** Call the functions directly. Katz for one pair = katz_from(adj, u).get(v, 0).
```python
print(jaccard(adj, 17, 94))
print(katz_from(adj, 17).get(94, 0))
print(sorted(adj[17]), len(adj[17]))
```

## 10. Only pairs with at least one common friend
**Question:** "Ignore pairs with score 0" or "skip pairs with no common neighbour".
**Idea:** Filter the pair list before ranking (or filter the scored list).
```python
pairs = [(u, v) for (u, v) in non_edges(adj) if adj[u] & adj[v]]
# or after ranking:  scored = [s for s in scored if s[0] > 0]
```

## 11. Other counts and checks
- Number of nodes / edges / non-edges: `len(adj)`, `sum(len(s) for s in adj.values()) // 2`, `len(pairs)`.
- Highest degree person: `max(adj, key=lambda n: len(adj[n]))`.
- Is 17-94 an edge: `94 in adj[17]`.
- Sort lowest first: remove the minus in `-s[0]`, or add `reverse=True` and drop the minus.
- Ties: node ids break ties (`s[1], s[2]`). Change the key to change tie rules.
- K bigger than non-edges: `scored[:k]` just gives everything. ask_k already blocks it.

## 12. Say this if sir asks about logic
- Link prediction: score pairs who are not connected, the highest scores are most likely to connect.
- Jaccard: shared friends divided by all friends of both. Between 0 and 1.
- Katz: many short connections beat long ones, each extra step multiplies by 0.1.
- Walks vs paths: "I used the standard Katz walk count, BFS level by level." Simple paths: question 5.
