#!/usr/bin/env python3
"""Draw docs/headline.svg from the saved results: failed runs of 'workflood @prio 30' per defence. Missing runs count as failures."""
import json, os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
cells = [("No hardening", "docs/results/full-none.json"), ("Pipeline priority\nabove neighbours", "docs/results/full-prio.json"),
         ("Own CPU", "docs/results/full-isolate.json"), ("CPU budget", "docs/results/full-budget.json"),
         ("Security policy denies\nthe connection", "examples/secpol/results/secpol-connect.json")]
def count(path):
    for s in json.load(open(os.path.join(root, path))):
        if "workflood" in (s.get("scenario") or "") and "30" in s["scenario"]:
            runs = s["runs"]
            return sum(1 for r in runs if r is None or r.get("fail")), len(runs)
    raise SystemExit("scenario not found in " + path)
rows = [(label, *count(p)) for label, p in cells]
W, H, bx, bw = 760, 330, 40, 120
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Failed runs of a priority-30 message flood under five defences">',
       '<style>text{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#1f2933}.t{font-size:18px;font-weight:600}.s{font-size:12px;fill:#52606d}.n{font-size:20px;font-weight:700}.l{font-size:12px}</style>',
       f'<rect width="{W}" height="{H}" fill="#fff"/>',
       f'<text x="{bx}" y="30" class="t">One small neighbour broke the pipeline. Only two defences stopped it.</text>',
       f'<text x="{bx}" y="50" class="s">Failed runs of a priority-30 message flood (about 0.4% CPU in a one-second trace). QNX 8.0 in QEMU, 20 ms deadline.</text>']
for i, (label, bad, n) in enumerate(rows):
    x = bx + i * (bw + 20); h = int(170 * bad / n); y = 245 - h
    fixed = bad / n < 0.2
    col = "#2f9e44" if fixed else "#d6336c"
    out.append(f'<rect x="{x}" y="75" width="{bw}" height="170" fill="#f1f3f5" rx="4"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{max(h,2)}" fill="{col}" rx="4"/>')
    out.append(f'<text x="{x+bw/2}" y="{68}" text-anchor="middle" class="n">{bad}/{n}</text>')
    for j, line in enumerate(label.split("\n")):
        out.append(f'<text x="{x+bw/2}" y="{268+j*15}" text-anchor="middle" class="l">{line}</text>')
out.append(f'<text x="{bx}" y="318" class="s">Red: most runs failed. Green: the defence worked. CPU isolation and CPU budgets fix CPU contention, not a shared server.</text></svg>')
open(os.path.join(root, "docs", "headline.svg"), "w").write("\n".join(out))
print(rows)
