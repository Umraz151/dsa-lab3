# Test cases on a small graph: edges 1-2, 1-3, 2-3, 3-4, 4-5
from link_prediction import *

adj = {1: {2, 3}, 2: {1, 3}, 3: {1, 2, 4}, 4: {3, 5}, 5: {4}}

# Test 1: non-edges (U - E) must be exactly these 5 pairs
assert non_edges(adj) == [(1, 4), (1, 5), (2, 4), (2, 5), (3, 5)]

# Test 2: Jaccard(1,4): N(1)={2,3}, N(4)={3,5} -> common 1, union 3
assert abs(jaccard(adj, 1, 4) - 1 / 3) < 1e-9
assert jaccard(adj, 1, 5) == 0.0

# Test 3: Katz(1,5): 1-3-4-5 is length 3 (1 walk); length 4 walks: 1-2-3-4-5 and 1-3-3? no,
# so 2 via (1-2-3-4-5) and (1-3-... ) -> check against the hand-computed value
s = katz_from(adj, 1)
assert abs(s[5] - 0.001157) < 1e-9

# Test 4: ranking puts highest score first
r = rank_jaccard(adj, non_edges(adj))
assert r[0][0] == 1 / 3 and r[-1][0] == 0.0

# Test 5: Katz is symmetric
assert abs(katz_from(adj, 1)[4] - katz_from(adj, 4)[1]) < 1e-12
print("all tests passed")
