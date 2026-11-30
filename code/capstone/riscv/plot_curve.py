# plot_curve.py -- draw curve.csv (written by test_random_programs) as closure_curve.svg.
# One small panel per cross, so the lines never overlap. No plotting library needed.
# Run from code/capstone/riscv/ after `make`:   python plot_curve.py
import csv

PANELS = [  # (column, title, what closed it after the random test)
    ("kind_x_dest", "rv.kind_x_dest (20 bins)", None),
    ("beq_taken_x_dir", "rv.beq_taken_x_dir (4 bins)", "100% after test_loop_backward"),
    ("imm_kind_x_band", "rv.imm_kind_x_band (20 bins)", "100% after test_immediate_corners"),
    ("mem_op_x_wrap", "rv.mem_op_x_wrap (4 bins)", None),
    ("beq_taken_x_regs", "rv.beq_taken_x_regs (3 bins, 1 ignored)", None),
    ("overall", "overall (84 bins)", "100% after the directed tests"),
]
INK, MUTED, GRID, LINE = "#1f1f1f", "#6b6b6b", "#e4e4e4", "#257de0"
W, H, PAD_L, PAD_T, PW, PH, GAP_X, GAP_Y = 900, 560, 46, 58, 250, 150, 50, 92

rows = list(csv.DictReader(open("curve.csv")))
xs = [int(r["instructions"]) for r in rows]
xmax = max(xs)
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="Helvetica, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
       f'<text x="{PAD_L - 30}" y="26" font-size="16" fill="{INK}" font-weight="600">'
       f'Coverage convergence, constrained-random test only (seed 0xC0FFEE, 30 programs)</text>']
for k, (col, title, note) in enumerate(PANELS):
    ox = PAD_L + (k % 3) * (PW + GAP_X)
    oy = PAD_T + (k // 3) * (PH + GAP_Y)
    out.append(f'<text x="{ox}" y="{oy - 10}" font-size="12" fill="{INK}">{title}</text>')
    for v in (0, 50, 100):                       # recessive grid, labels in text ink
        y = oy + PH - PH * v / 100
        out.append(f'<line x1="{ox}" y1="{y}" x2="{ox + PW}" y2="{y}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{ox - 6}" y="{y + 4}" font-size="10" fill="{MUTED}" text-anchor="end">{v}%</text>')
    for v in (0, 800, 1600):
        x = ox + PW * v / xmax
        out.append(f'<text x="{x}" y="{oy + PH + 14}" font-size="10" fill="{MUTED}" text-anchor="middle">{v}</text>')
    pts = " ".join(f"{ox + PW * x / xmax:.1f},{oy + PH - PH * float(r[col]) / 100:.1f}"
                   for x, r in zip(xs, rows))
    out.append(f'<polyline points="{pts}" fill="none" stroke="{LINE}" stroke-width="2" '
               f'stroke-linejoin="round" stroke-linecap="round"/>')
    last = float(rows[-1][col])
    lx, ly = ox + PW, oy + PH - PH * last / 100
    out.append(f'<circle cx="{lx}" cy="{ly}" r="4" fill="{LINE}" stroke="#ffffff" stroke-width="2"/>')
    out.append(f'<text x="{lx - 6}" y="{ly + (16 if last > 90 else -8)}" font-size="11" fill="{INK}" '
               f'text-anchor="end">{last:.0f}%</text>')
    if note:
        out.append(f'<text x="{ox}" y="{oy + PH + 30}" font-size="11" fill="{MUTED}">{note}</text>')
out.append(f'<text x="{W / 2}" y="{H - 8}" font-size="11" fill="{MUTED}" text-anchor="middle">'
           f'instructions checked against the ISS</text>')
out.append("</svg>")
open("closure_curve.svg", "w").write("\n".join(out))
print("wrote closure_curve.svg")
