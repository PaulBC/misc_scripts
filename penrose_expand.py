'''
This comment was written by Claude (an AI model made by Anthropic), from
reading the code and running it. The code itself is Paul Callahan's.

penrose_expand.py DEPTH

Builds a patch of the kite-and-dart Penrose tiling by repeated substitution
(deflation), as a pure adjacency graph with no coordinates.
penrose_layout.py and penrose_pts.py read the output and turn it into
geometry.

HALF-TILES AND SIDES

Every tile is split along its line of symmetry into two triangles, and the
triangles are the nodes of the graph:

  half-kite 'k': angles 36-72-72, sides i = 1, l = 1, s = 1/phi
  half-dart 'd': angles 36-36-108, sides l = 1, s = 1/phi, i = 1/phi

where i is the internal edge (the cut between the two halves of one tile),
l is a long edge and s a short edge.  Two triangles that touch always share
a whole side of the same kind on both, so an edge of the graph is just
(triangle, triangle, side).

NAMES

A triangle's name is its address in the substitution tree, and its last
letter is always its type.  The patch starts as the five-kite "sun": ten
half-kites 0+k, 0-k, ... 4-k, where + and - are the two halves of each kite.
The two halves of kite j share their internal edge, and neighbouring kites
share long edges (the ten edges listed below).

Each round replaces every triangle T by its children, named by extending T:

  half-kite T -> T+'k' (half-kite), T+'dk' (half-kite), T+'dd' (half-dart)
  half-dart T -> T+'d' (half-dart), T+'k' (half-kite)

In the code this is written as triangle[:-1] + suffix, so the suffixes in
the tables below start with the parent's own type letter: for a half-kite,
'kk', 'kdk' and 'kdd' are its three children.

THE TWO TABLES

After a round, every edge of the new graph is of one of two kinds.

NEW_EDGE: edges between siblings, inside one parent.  A half-dart's two
children share a short edge.  A half-kite's children T+'k' and T+'dk' share
their internal edge (they are the two halves of one new kite), and T+'dk'
shares a short edge with the half-dart T+'dd'.

SPLIT_EDGE: edges between cousins, across an edge of the previous round.
When two parents share a side, that side is cut into one or two pieces, and
each piece is shared by one child of each parent.  Which children, and which
kind of side each piece is, depends only on the two parents' types and the
kind of side they shared, which is why a small table is enough.  The key
lists the dart first when the types differ; the code always writes mixed
edges dart first (as in ('dd', 'kk', 'l')), so ('k', 'd', ...) never comes
up.  Pairs missing from the table never occur in the tiling: two triangles
never share an internal edge unless they are halves of the same tile, and
two half-darts never share a short edge.

A check that the tables are right: deflation scales every length by phi,
and in each row the pieces add up to phi times the parent's side.  For
example, a half-kite's long edge (1) becomes phi = 1/phi + 1, which is a
dart's internal edge plus a kite's long edge, the row
('k', 'k', 'l') -> [('kdd', 'kdd', 'i'), ('kdk', 'kdk', 'l')].  Likewise a
short edge (1/phi) becomes one long edge (1), and a kite's internal edge (1)
becomes phi = 1 + 1/phi, a dart's long edge plus a kite's short edge.

Since the new graph is built only from the old one, the triangles at the rim
of the patch simply have fewer neighbours; nothing outside the patch is ever
made.  The loop runs DEPTH - 1 times, so DEPTH 1 is the sun itself.  The
triangle count grows by about phi^2 per round: 10, 30, 80, 210, 550, ...

OUTPUT

One shared edge per line, "triangle neighbour side", sorted, e.g.

  0+kddd 0+kddk s

Typical use:

  python penrose_expand.py 6 | python penrose_layout.py > tiling.svg
'''
import sys

NEW_EDGE = {
  'd': [('dd', 'dk', 's')],
  'k': [('kdk', 'kk', 'i'), ('kdd', 'kdk', 's')]}

SPLIT_EDGE = {
  ('k', 'k', 'i'): [('kdd', 'kdd', 'l'), ('kk', 'kk', 's')],
  ('k', 'k', 'l'): [('kdd', 'kdd', 'i'), ('kdk', 'kdk', 'l')],          
  ('k', 'k', 's'): [('kk', 'kk', 'l')],
  ('d', 'd', 'i'): [('dk', 'dk', 'i')],
  ('d', 'd', 'l'): [('dd', 'dd', 'i'), ('dk', 'dk', 'l')],
  ('d', 'k', 's'): [('dd', 'kk', 'l')],
  ('d', 'k', 'l'): [('dd', 'kdd', 'i'), ('dk', 'kdk', 'l')]
}

def new_edge(triangle):
  return [(triangle[:-1] + t1, triangle[:-1] + t2, side)
          for t1, t2, side in NEW_EDGE[triangle[-1]]] 

def split_edge(edge):
  triangle1, triangle2, side = edge
  return [(triangle1[:-1] + t1, triangle2[:-1] + t2, split_side)
           for t1, t2, split_side in SPLIT_EDGE[(triangle1[-1], triangle2[-1], side)]] 

depth = int(sys.argv[1])

edges = [('0+k', '0-k', 'i'),
         ('0-k', '1+k', 'l'),
         ('1+k', '1-k', 'i'),
         ('1-k', '2+k', 'l'),
         ('2+k', '2-k', 'i'),
         ('2-k', '3+k', 'l'),
         ('3+k', '3-k', 'i'),
         ('3-k', '4+k', 'l'),
         ('4+k', '4-k', 'i'),
         ('4-k', '0+k', 'l')] 

triangles = sorted(set(triangle for edge in edges for triangle in edge[:2]))

for i in range(1, depth):
  new_edges = [edge for triangle in triangles for edge in new_edge(triangle)]
  split_edges = [child_edge for edge in edges for child_edge in split_edge(edge)] 
  edges = new_edges + split_edges
  triangles = sorted(set(triangle for edge in edges for triangle in edge[:2]))

for node, neighbor, side in sorted(edges):
  print(node, neighbor, side)
