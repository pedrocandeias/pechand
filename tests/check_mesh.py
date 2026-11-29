#!/usr/bin/env python3
# pechand-version: 0.31.1 (2026-11-28)
"""Mesh checks for exported PEC HAND parts (requires trimesh).

Usage: check_mesh.py [--build X Y Z] part.stl [...]
Reports, per file: watertight, winding consistency, positive volume, number of
disconnected bodies, bounding box, and whether the box fits the build volume.
This is mesh validation only; it says nothing about strength, fit or function.
Exit status is non-zero if any file fails.
"""
import sys

import trimesh


def main(argv):
    build = [220.0, 220.0, 250.0]
    if argv and argv[0] == "--build":
        build = [float(v) for v in argv[1:4]]
        argv = argv[4:]
    failed = False
    print(f"{'part':<16}{'watertight':>11}{'winding':>9}{'bodies':>8}{'volume cm3':>12}  bbox mm            fits  minZ")
    for path in argv:
        mesh = trimesh.load(path, force="mesh")
        bodies = len(mesh.split(only_watertight=False))
        size = mesh.extents
        fits = all(s <= b + 1e-6 for s, b in zip(size, build))
        ok = mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0 and bodies == 1 and fits
        failed |= not ok
        name = path.rsplit("/", 1)[-1].removesuffix(".stl")
        print(f"{name:<16}{str(mesh.is_watertight):>11}{str(mesh.is_winding_consistent):>9}{bodies:>8}"
              f"{mesh.volume / 1000:>12.2f}  {size[0]:6.1f}x{size[1]:5.1f}x{size[2]:5.1f}  {str(fits):<5} {mesh.bounds[0][2]:6.2f}"
              f"{'' if ok else '   <-- FAIL'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
