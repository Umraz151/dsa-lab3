# Link Prediction - Design and Function Explanation

## Design
- Graph is stored as adjacency lists: a dict, node -> set of neighbours (undirected, so both directions stored). Weights ignored.
- U - E (non-edges) = every pair (u, v), u < v, that is not in the adjacency list. 327 nodes, 5818 edges, 47483 non-edges.
- Each non-edge gets a Jaccard score and a Katz score. Sort high to low, write top K to Jaccard.txt and Katz.txt (format: u v score).
- Katz: sum over l = 2..6 of 0.1^l * (number of length-l connections between u and v). Counted level by level from each source (BFS style): count[x] at length l gives count[y] at length l+1 for each neighbour y. This counts walks (a node may repeat), the usual Katz definition.

## Functions
- read_graph(filename): reads each "i j w" line, ignores w, adds j to i's set and i to j's set. Sets avoid duplicate edges; a == b skipped (no self edges).
- non_edges(adj): two loops over sorted nodes, keeps pair only if v is not in adj[u].
- jaccard(adj, u, v): len(common neighbours) / len(union of neighbours). Python sets: & is intersection, | is union.
- katz_from(adj, source): count = {source: 1}. Repeat 6 times: new_count[y] += count[x] for each neighbour y of each x. From l=2 onward add 0.1^l * count to score.
- rank_jaccard / rank_katz: make (score, u, v) list, sort by -score (highest first), ties by node ids.
- write_output(filename, scored, k): writes the first k lines.
- main(): reads file name and K, builds graph, ranks, writes both files.

## Easy changes in the exam
- Different beta or max length: change BETA / MAX_L at top.
- Other score (common neighbours, Adamic-Adar, preferential attachment): add a function like jaccard() and a rank function like rank_jaccard().
- Different output: edit write_output().

## Run
python3 link_prediction.py contact-high-school-proj-graph.txt 20
python3 test_link_prediction.py
