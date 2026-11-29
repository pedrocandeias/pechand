# pechand-version: 0.48.0 (2026-11-29)
"""Convert the exported PEC HAND parts (STL) to solids in one FreeCAD document, and optionally STEP.

Run with FreeCAD's command-line interpreter, after tests/export_parts.sh:

    PECHAND_IN=exports PECHAND_OUT=exports/freecad [PECHAND_STEP=1] freecadcmd tools/freecad/stl_to_fcstd.py

(`freecad.cmd` in the snap package; a snap cannot read /tmp, so keep both folders under the
home directory.) Every part becomes one Part::Feature named after its part ID, in print
orientation, laid out in rows. The solids are the triangle meshes sewn into shells with
coplanar triangles merged: they are faceted, not true curved surfaces, and carry no
parameters. The parametric source stays openscad/pechand.scad.
"""
import os
import FreeCAD
import Mesh
import Part

src = os.path.abspath(os.environ.get("PECHAND_IN", "exports"))
out = os.path.abspath(os.environ.get("PECHAND_OUT", os.path.join(src, "freecad")))
os.makedirs(out, exist_ok=True)
doc = FreeCAD.newDocument("pechand")
vfile = os.path.join(src, "VERSION.txt")       # written by tests/export_parts.sh
doc.Comment = "PEC HAND " + (open(vfile).read().replace("\n", "; ").strip("; ") if os.path.exists(vfile) else "version unknown")
x = y = row = 0.0
bad = []
for f in sorted(os.listdir(src)):
    if not f.endswith(".stl") or f.startswith("_"):
        continue
    name = f[:-4]
    mesh = Mesh.Mesh(os.path.join(src, f))
    shape = Part.Shape()
    shape.makeShapeFromMesh(mesh.Topology, 0.05)
    solid = Part.Solid(Part.Shell(shape.Faces)).removeSplitter()
    if solid.Volume < 0:
        solid.reverse()
    ok = solid.isValid() and abs(solid.Volume - mesh.Volume) <= 1e-3 * mesh.Volume
    if not ok:
        bad.append(name)
    b = solid.BoundBox
    if x + b.XLength > 600:
        x, y, row = 0.0, y + row + 10, 0.0
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = solid
    obj.Placement.Base = FreeCAD.Vector(x - b.XMin, y - b.YMin, 0)
    x, row = x + b.XLength + 10, max(row, b.YLength)
    if os.environ.get("PECHAND_STEP"):
        solid.exportStep(os.path.join(out, name + ".step"))
    print("PART %-18s faces %6d  volume %8.2f cm3 (mesh %8.2f)  %s" % (name, len(solid.Faces), solid.Volume / 1000, mesh.Volume / 1000, "ok" if ok else "FAIL"))
doc.recompute()
doc.saveAs(os.path.join(out, "pechand.FCStd"))
print("RESULT %d parts, %d failed %s" % (len(doc.Objects), len(bad), bad))
