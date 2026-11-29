#!/usr/bin/env python3
"""urdf_to_stl.py - the visual meshes of a URDF subtree, placed as the URDF places them, merged into one STL.

    scripts/urdf_to_stl.py <robot.urdf> <root link> <out.stl> [--package NAME=DIR]... [--joint NAME=VALUE]...
                           [--preview out.png]

The STL is in millimetres, in the frame of <root link> (its origin and axes), with every joint of the
subtree at zero unless --joint says otherwise (a prismatic joint in m, a revolute one in rad). Only the
links below <root link> are used. A mesh is found through package://NAME/...: --package NAME=DIR says
where the package's share directory is (DIR/<path after NAME/>), e.g.
    --package realsense2_description=/opt/ros/lyrical/share/realsense2_description

Why a script and not an OpenSCAD file: the parts of one assembly come from several packages (the CAD
parts of this repository, a camera's description, a gripper's description), and the URDF already says where
each one is. The STL made from it cannot differ from the robot that RViz draws.

--preview out.png also draws the parts, one colour per link, from four sides (matplotlib; each mesh is
thinned to about 12,000 faces for the picture, not for the STL).

Needs: numpy, trimesh (and pycollada for .dae meshes; matplotlib and fast-simplification for --preview).
    pip install trimesh numpy pycollada matplotlib fast-simplification
"""
import argparse
import math
import sys
import xml.etree.ElementTree as ET

import numpy as np
import trimesh


def rpy_matrix(rpy):
    r, p, y = rpy
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def pose(origin):
    """4x4 matrix of a URDF <origin xyz rpy>."""
    m = np.eye(4)
    if origin is not None:
        m[:3, 3] = [float(v) for v in origin.get("xyz", "0 0 0").split()]
        m[:3, :3] = rpy_matrix([float(v) for v in origin.get("rpy", "0 0 0").split()])
    return m


def joint_motion(joint, value):
    """4x4 motion of a joint at `value` (m or rad) along or about its axis."""
    kind = joint.get("type")
    axis_el = joint.find("axis")
    axis = np.array([float(v) for v in axis_el.get("xyz").split()]) if axis_el is not None else np.array([1.0, 0, 0])
    m = np.eye(4)
    if kind in ("prismatic",):
        m[:3, 3] = axis * value
    elif kind in ("revolute", "continuous"):
        m = trimesh.transformations.rotation_matrix(value, axis)
    return m


def resolve(filename, packages):
    if filename.startswith("package://"):
        name, _, rest = filename[len("package://"):].partition("/")
        if name not in packages:
            sys.exit(f"urdf_to_stl: no --package {name}=DIR for {filename}")
        return f"{packages[name]}/{rest}"
    return filename


def load_mesh(path):
    loaded = trimesh.load(path, force="scene" if path.lower().endswith(".dae") else "mesh")
    if isinstance(loaded, trimesh.Scene):          # a collada file: its scene graph, in metres or its own unit
        loaded = loaded.to_mesh() if hasattr(loaded, "to_mesh") else loaded.dump(concatenate=True)
    return loaded


def preview(meshes, bounds, root, out):
    """Four views of the parts, one colour per link: out is a PNG. meshes are (link, path, mesh in m); bounds in mm."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    colors = {}
    fig = plt.figure(figsize=(16, 12))
    views = [("isometric", 24, -58), ("side (along y)", 0, -90), ("front (along x)", 0, 0), ("top (along the tool axis)", 90, -90)]
    drawn = []
    for link, _, mesh in meshes:
        m = mesh.copy()
        m.apply_scale(1000.0)
        if len(m.faces) > 12000:
            m = m.simplify_quadric_decimation(face_count=12000)
        drawn.append((link, m))
        colors.setdefault(link, plt.cm.tab10(len(colors) % 10))
    size = bounds[1] - bounds[0]
    for i, (title, elev, azim) in enumerate(views):
        ax = fig.add_subplot(2, 2, i + 1, projection="3d")
        for link, m in drawn:
            pc = Poly3DCollection(m.vertices[m.faces], facecolor=colors[link], edgecolor="none", alpha=1.0)
            ax.add_collection3d(pc)
        ax.set_xlim(bounds[0][0], bounds[1][0]); ax.set_ylim(bounds[0][1], bounds[1][1]); ax.set_zlim(bounds[0][2], bounds[1][2])
        ax.set_box_aspect(size)
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title)
        ax.set_xlabel("x mm"); ax.set_ylabel("y mm"); ax.set_zlabel("z mm")
    handles = [plt.Line2D([0], [0], marker="s", linestyle="", color=c, label=n) for n, c in colors.items()]
    fig.legend(handles=handles, loc="lower center", ncol=len(handles))
    fig.suptitle(f"frame of {root}: z along the tool axis, mm")
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    fig.savefig(out, dpi=110)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urdf")
    ap.add_argument("root")
    ap.add_argument("out")
    ap.add_argument("--package", action="append", default=[], metavar="NAME=DIR")
    ap.add_argument("--joint", action="append", default=[], metavar="NAME=VALUE")
    ap.add_argument("--preview", metavar="PNG", help="also draw the parts from four sides")
    args = ap.parse_args()
    packages = dict(p.split("=", 1) for p in args.package)
    values = {k: float(v) for k, v in (j.split("=", 1) for j in args.joint)}

    robot = ET.parse(args.urdf).getroot()
    links = {l.get("name"): l for l in robot.findall("link")}
    children = {}
    for j in robot.findall("joint"):
        children.setdefault(j.find("parent").get("link"), []).append(j)
    if args.root not in links:
        sys.exit(f"urdf_to_stl: no link {args.root} in {args.urdf}")

    meshes, todo = [], [(args.root, np.eye(4))]
    while todo:
        name, T = todo.pop()
        for visual in links[name].findall("visual"):
            mesh_el = visual.find("geometry/mesh")
            if mesh_el is None:
                continue
            path = resolve(mesh_el.get("filename"), packages)
            mesh = load_mesh(path)
            scale = [float(v) for v in mesh_el.get("scale", "1 1 1").split()]
            mesh = mesh.copy()
            mesh.apply_transform(np.diag(scale + [1.0]))
            mesh.apply_transform(T @ pose(visual.find("origin")))
            meshes.append((name, path, mesh))
        for j in children.get(name, []):
            todo.append((j.find("child").get("link"),
                         T @ pose(j.find("origin")) @ joint_motion(j, values.get(j.get("name"), 0.0))))

    if not meshes:
        sys.exit(f"urdf_to_stl: no visual meshes below {args.root}")
    merged = trimesh.util.concatenate([m for _, _, m in meshes])
    merged.apply_scale(1000.0)                      # m -> mm
    merged.export(args.out)
    for name, path, mesh in meshes:
        b = mesh.bounds * 1000.0
        print(f"  {name:24s} {path.split('/')[-1]:36s} bbox mm {np.round(b[0], 1)} .. {np.round(b[1], 1)}")
    b = merged.bounds
    print(f"{len(meshes)} meshes, {len(merged.faces)} faces -> {args.out}\n"
          f"bbox (mm, frame of {args.root}): {np.round(b[0], 1)} .. {np.round(b[1], 1)}  size {np.round(b[1] - b[0], 1)}")
    if args.preview:
        preview(meshes, b, args.root, args.preview)
        print(f"preview -> {args.preview}")


if __name__ == "__main__":
    main()
