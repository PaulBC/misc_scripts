import sys
g=[l.rstrip('\n') for l in open(sys.argv[1]) if l.strip() and not l.startswith('min')]
g.append('.'*len(g[0])); W=len(g[0])
L=lambda r,c: 0<=r<len(g) and 0<=c<W and g[r][c] in 'oO'
bad=[(r,c) for r in range(1,len(g)) for c in range(1,W-1) if not ((lambda n:(n in(2,3)) if L(r,c) else n!=3)(sum(L(r+a,c+b) for a in(-1,0,1) for b in(-1,0,1) if (a,b)!=(0,0))))]
print('violations:',bad)
