import csv
import os
import re

import FreeCAD
import Import
import Mesh
import Part


SOURCE_STEP = os.path.abspath("test/e-NABLE Phoenix Hand v3.step")
OUTPUT_ROOT = os.path.abspath("test/isolated-parts")


def slugify(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "part"


def export_shape(shape, step_path, stl_path):
    doc = FreeCAD.newDocument()
    obj = doc.addObject("Part::Feature", "ExportPart")
    obj.Shape = shape.copy()
    doc.recompute()
    Import.export([obj], step_path)
    Mesh.export([obj], stl_path)
    FreeCAD.closeDocument(doc.Name)


def main():
    os.makedirs(OUTPUT_ROOT, exist_ok=True)

    doc = FreeCAD.newDocument()
    Import.insert(SOURCE_STEP, doc.Name)

    rows = []
    seen = {}

    for obj in doc.Objects:
        if obj.TypeId != "Part::Feature" or not hasattr(obj, "Shape"):
            continue
        if len(obj.Shape.Solids) != 1:
            continue

        label = obj.Label
        base_slug = slugify(label)
        seen[base_slug] = seen.get(base_slug, 0) + 1
        unique_slug = base_slug if seen[base_slug] == 1 else f"{base_slug}-{seen[base_slug]:02d}"

        part_dir = os.path.join(OUTPUT_ROOT, unique_slug)
        os.makedirs(part_dir, exist_ok=True)

        step_path = os.path.join(part_dir, f"{unique_slug}.step")
        stl_path = os.path.join(part_dir, f"{unique_slug}.stl")
        export_shape(obj.Shape, step_path, stl_path)

        bbox = obj.Shape.BoundBox
        rows.append(
            {
                "slug": unique_slug,
                "label": label,
                "source_object": obj.Name,
                "x_mm": f"{bbox.XLength:.3f}",
                "y_mm": f"{bbox.YLength:.3f}",
                "z_mm": f"{bbox.ZLength:.3f}",
                "volume_mm3": f"{obj.Shape.Volume:.3f}",
                "step_file": os.path.relpath(step_path, os.path.dirname(OUTPUT_ROOT)),
                "stl_file": os.path.relpath(stl_path, os.path.dirname(OUTPUT_ROOT)),
            }
        )

    manifest_path = os.path.join(OUTPUT_ROOT, "manifest.csv")
    with open(manifest_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "slug",
                "label",
                "source_object",
                "x_mm",
                "y_mm",
                "z_mm",
                "volume_mm3",
                "step_file",
                "stl_file",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"exported {len(rows)} parts to {OUTPUT_ROOT}")
    print(manifest_path)


if __name__ == "__main__":
    main()
