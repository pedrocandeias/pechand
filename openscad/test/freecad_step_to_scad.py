import sys
from pathlib import Path

import Mesh
import Part


def dedupe_points(facets, precision=6):
    points = []
    faces = []
    index = {}

    def key(p):
        return (round(p[0], precision), round(p[1], precision), round(p[2], precision))

    for tri in facets:
        face = []
        for p in tri:
            k = key(p)
            if k not in index:
                index[k] = len(points)
                points.append([float(p[0]), float(p[1]), float(p[2])])
            face.append(index[k])
        faces.append(face)
    return points, faces


def write_scad(path, points, faces, module_name):
    with open(path, "w", encoding="ascii") as f:
        f.write("// Generated from STEP via FreeCAD CLI\n")
        f.write(f"module {module_name}() {{\n")
        f.write("    points = [\n")
        for i, p in enumerate(points):
            suffix = "," if i < len(points) - 1 else ""
            f.write(f"        [{p[0]:.6f}, {p[1]:.6f}, {p[2]:.6f}]{suffix}\n")
        f.write("    ];\n")
        f.write("    faces = [\n")
        for i, tri in enumerate(faces):
            suffix = "," if i < len(faces) - 1 else ""
            f.write(f"        [{tri[0]}, {tri[1]}, {tri[2]}]{suffix}\n")
        f.write("    ];\n")
        f.write("    polyhedron(points = points, faces = faces, convexity = 10);\n")
        f.write("}\n\n")
        f.write(f"{module_name}();\n")


def main():
    if len(sys.argv) == 4:
        step_path = Path(sys.argv[1])
        scad_path = Path(sys.argv[2])
        stl_path = Path(sys.argv[3])
    else:
        step_path = Path("test/e-NABLE Phoenix Hand v3.step")
        scad_path = Path("test/e-NABLE Phoenix Hand v3.scad")
        stl_path = Path("test/e-NABLE Phoenix Hand v3.stl")

    shape = Part.read(str(step_path))
    facets = shape.tessellate(0.2)[1]
    vertices = shape.tessellate(0.2)[0]
    triangles = [[vertices[i] for i in tri] for tri in facets]
    points, faces = dedupe_points(triangles)

    mesh = Mesh.Mesh()
    mesh.addFacets(triangles)
    mesh.write(str(stl_path))

    module_name = step_path.stem.lower().replace("-", "_").replace(" ", "_")
    write_scad(scad_path, points, faces, module_name)

    print(f"wrote {scad_path}")
    print(f"wrote {stl_path}")
    print(f"points {len(points)} faces {len(faces)}")


if __name__ == "__main__":
    main()
