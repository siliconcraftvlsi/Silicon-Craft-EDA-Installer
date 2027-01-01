"""Reopen each GDS using the KLayout module installed by --physical."""
import sys
from pathlib import Path
import klayout.db as db

if len(sys.argv) < 3:
    raise SystemExit("Usage: inspect_gds.py TOP file.gds [file.gds ...]")
for name in sys.argv[2:]:
    path = Path(name)
    layout = db.Layout()
    layout.read(str(path))
    tops = list(layout.top_cells())
    if len(tops) != 1 or tops[0].name != sys.argv[1]:
        raise SystemExit(f"{path}: unexpected top cells {[c.name for c in tops]}")
    top = tops[0]
    box = top.dbbox()
    if box.empty() or box.area() <= 0 or any(c.is_ghost_cell() for c in layout.each_cell()):
        raise SystemExit(f"{path}: empty layout or unresolved cell reference")
    print(f"{path}: {top.name}, {layout.cells()} cells, {box.width():.3f} x {box.height():.3f} um, "
          f"{path.stat().st_size} bytes")
