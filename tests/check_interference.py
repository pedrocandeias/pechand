#!/usr/bin/env python3
# pechand-version: 0.31.1 (2026-11-28)
"""Report overlap volume in STL files exported from view="interference".

Coplanar contacts export as zero-volume slivers and are ignored (< 0.5 mm3).
This checks modelled rigid-body overlap at fixed poses only; it is not a
tolerance analysis and says nothing about printed parts.
"""
import os
import sys

import trimesh

failed = False
for path in sys.argv[1:]:
    total = 0.0
    if os.path.getsize(path) > 0:
        mesh = trimesh.load(path, force="mesh")
        total = sum(abs(c.volume) for c in mesh.split(only_watertight=False) if abs(c.volume) > 0.5)
    print(f"{os.path.basename(path):<28} overlap {total:8.1f} mm3 {'' if total == 0 else '<-- FAIL'}")
    failed |= total > 0
sys.exit(1 if failed else 0)
