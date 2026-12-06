from zigstab import band, rle, verify
W = 42
bands = [
 ("long runs: T12 B9 T12 B9 (T runs of 8+ reset the phase)", 'T'*12 + 'B'*9 + 'T'*12 + 'B'*9),
 ("greedy trap: B13 TTT B8 T18 (TTT forbids phase 1 on both sides)", 'B'*13 + 'TTT' + 'B'*8 + 'T'*18),
 ("TT BBBB repeated: period 6, phase-compatible", 'TTBBBB'*7),
 ("TT BBBBB repeated: period 7, phase advances, stabilizer period 21", 'TTBBBBB'*6),
 ("short B runs without singles: ...BB TTT BB...", 'T'*6 + 'BBTTTBB' + 'T'*6 + 'B'*5 + 'T'*13 + 'B'*5),
 ("period 2: TB repeated", 'TB'*21),
 ("mixed runs of 2-5", 'TTBBBTTTTBBTTBBBBBTTTBBTTTTTBBBBTTBBBTTTBB'),
]
rows = []; comments = []
for i, (desc, w) in enumerate(bands):
    assert len(w) == W, (desc, len(w))
    b = band(w, True)
    assert b is not None, desc
    rows += b
    comments.append(f"#C band {i+1} (rows {8*i+1}-{8*i+8}): {desc}")
bad = verify(rows, True)
print("violations:", bad)
txt = rle(rows, True)
head, body = txt.split("\n", 1)
out = "#N Zigzag stabilization samples\n#C Each band of 8 rows: 2 stabilizer rows, the zigzag (2 rows), 2 stabilizer rows, 2 empty rows.\n#C Torus 42 wide, so every zigzag is periodic with no ends.\n" + "\n".join(comments) + "\n#C Made with zigstab.py (Claude).\n" + head + "\n" + body + "\n"
open("zig_samples.rle", "w").write(out)
print(out[:600])
