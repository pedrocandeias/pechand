from pathlib import Path

import Part


def dedupe_points(triangles, precision=6):
    points = []
    faces = []
    index = {}

    def key(p):
        return (round(p[0], precision), round(p[1], precision), round(p[2], precision))

    for tri in triangles:
        face = []
        for p in tri:
            k = key(p)
            if k not in index:
                index[k] = len(points)
                points.append([float(p[0]), float(p[1]), float(p[2])])
            face.append(index[k])
        faces.append(face)
    return points, faces


def write_face_scad(out_path, solids):
    palette = [
        [0.86, 0.33, 0.31],
        [0.25, 0.58, 0.85],
        [0.29, 0.72, 0.47],
        [0.95, 0.69, 0.21],
        [0.57, 0.43, 0.86],
        [0.91, 0.45, 0.67],
        [0.32, 0.76, 0.78],
        [0.71, 0.52, 0.27],
    ]

    with open(out_path, "w", encoding="ascii") as f:
        f.write("// Generated from STEP via FreeCAD CLI\n")
        f.write("// Face-grouped preview SCAD\n\n")
        f.write("module face_poly(points, faces, col) {\n")
        f.write("    color(col)\n")
        f.write("        polyhedron(points = points, faces = faces, convexity = 10);\n")
        f.write("}\n\n")

        for solid_i, face_groups in enumerate(solids):
            f.write(f"module solid_{solid_i}() {{\n")
            for face_i, (points, faces) in enumerate(face_groups):
                col = palette[(solid_i + face_i) % len(palette)]
                f.write(f"    face_poly([\n")
                for i, p in enumerate(points):
                    suffix = "," if i < len(points) - 1 else ""
                    f.write(f"        [{p[0]:.6f}, {p[1]:.6f}, {p[2]:.6f}]{suffix}\n")
                f.write("    ], [\n")
                for i, tri in enumerate(faces):
                    suffix = "," if i < len(faces) - 1 else ""
                    f.write(f"        [{tri[0]}, {tri[1]}, {tri[2]}]{suffix}\n")
                f.write(f"    ], [{col[0]:.3f}, {col[1]:.3f}, {col[2]:.3f}]);\n")
            f.write("}\n\n")

        for solid_i, _ in enumerate(solids):
            f.write(f"solid_{solid_i}();\n")


def main():
    step_path = Path("test/e-NABLE Phoenix Hand v3.step")
    out_path = Path("test/e-NABLE Phoenix Hand v3-faces.scad")

    shape = Part.read(str(step_path))
    solids = list(shape.Solids) if shape.Solids else [shape]
    grouped = []

    for solid in solids:
        face_groups = []
        for face in solid.Faces:
            verts, tri_indices = face.tessellate(0.2)
            triangles = [[verts[i] for i in tri] for tri in tri_indices]
            points, faces = dedupe_points(triangles)
            if faces:
                face_groups.append((points, faces))
        grouped.append(face_groups)

    write_face_scad(out_path, grouped)
    print(f"wrote {out_path}")
    print(f"solids {len(grouped)} faces {sum(len(g) for g in grouped)}")


if __name__ == "__main__":
    main()
