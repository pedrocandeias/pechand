import csv
import os
from collections import defaultdict

import FreeCAD
import Import


ROOT = os.path.abspath("test/isolated-parts")
MANIFEST = os.path.join(ROOT, "manifest.csv")
UNIQUE_MANIFEST = os.path.join(ROOT, "unique-manifest.csv")
DUPLICATES_REPORT = os.path.join(ROOT, "duplicate-groups.csv")


def step_shape_signature(path):
    doc = FreeCAD.newDocument()
    Import.insert(path, doc.Name)
    objs = [
        obj
        for obj in doc.Objects
        if getattr(obj, "TypeId", "") == "Part::Feature" and hasattr(obj, "Shape") and len(obj.Shape.Solids) == 1
    ]
    if not objs:
        FreeCAD.closeDocument(doc.Name)
        raise RuntimeError(f"no single-solid Part::Feature found in {path}")

    shape = objs[0].Shape
    signature = (
        len(shape.Solids),
        len(shape.Shells),
        len(shape.Faces),
        len(shape.Edges),
        len(shape.Vertexes),
        round(shape.Volume, 6),
        round(shape.Area, 6),
        tuple(sorted(round(face.Area, 6) for face in shape.Faces)),
        tuple(sorted(round(edge.Length, 6) for edge in shape.Edges)),
    )
    FreeCAD.closeDocument(doc.Name)
    return repr(signature)


def main():
    rows = list(csv.DictReader(open(MANIFEST, newline="", encoding="utf-8")))
    by_signature = defaultdict(list)

    for row in rows:
        step_path = os.path.join("test", row["step_file"])
        row["geometry_signature"] = step_shape_signature(step_path)
        by_signature[row["geometry_signature"]].append(row)

    unique_rows = []
    duplicate_rows = []

    def canonical_sort_key(row):
        label = row["label"].lower()
        slug = row["slug"]
        generic_penalty = 1 if label.startswith("compound") else 0
        return (generic_penalty, slug)

    for signature, group in sorted(by_signature.items(), key=lambda kv: min(canonical_sort_key(row) for row in kv[1])):
        canonical = sorted(group, key=canonical_sort_key)[0]
        canonical["instance_count"] = str(len(group))
        canonical["instance_slugs"] = " ".join(sorted(row["slug"] for row in group))
        unique_rows.append(canonical)

        if len(group) > 1:
            for row in sorted(group, key=lambda item: item["slug"]):
                duplicate_rows.append(
                    {
                        "canonical_slug": canonical["slug"],
                        "duplicate_slug": row["slug"],
                        "label": row["label"],
                        "instance_count": str(len(group)),
                        "geometry_signature": signature,
                    }
                )

    with open(UNIQUE_MANIFEST, "w", newline="", encoding="utf-8") as handle:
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
                "geometry_signature",
                "instance_count",
                "instance_slugs",
            ],
        )
        writer.writeheader()
        writer.writerows(unique_rows)

    with open(DUPLICATES_REPORT, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "canonical_slug",
                "duplicate_slug",
                "label",
                "instance_count",
                "geometry_signature",
            ],
        )
        writer.writeheader()
        writer.writerows(duplicate_rows)

    unique_count = len(unique_rows)
    duplicate_instance_count = sum(len(group) - 1 for group in by_signature.values())
    print(f"unique parts: {unique_count}")
    print(f"redundant duplicate instances: {duplicate_instance_count}")
    print(UNIQUE_MANIFEST)
    print(DUPLICATES_REPORT)


if __name__ == "__main__":
    main()
