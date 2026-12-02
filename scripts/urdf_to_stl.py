#!/usr/bin/env python3
"""urdf_to_stl.py - the visual meshes of a URDF subtree, placed as the URDF places them, merged into one STL.

    scripts/urdf_to_stl.py <robot.urdf> <root link> <out.stl> [--package NAME=DIR]... [--joint NAME=VALUE]...
                           [--part LINK]... [--part-prefix PREFIX] [--parts-json parts.json] [--preview out.png]

The STL is in millimetres, in the frame of <root link> (its origin and axes), with every joint of the
subtree at zero unless --joint says otherwise (a prismatic joint in m, a revolute one in rad). Only the
links below <root link> are used. A mesh is found through package://NAME/...: --package NAME=DIR says
where the package's share directory is (DIR/<path after NAME/>), e.g.
    --package realsense2_description=/opt/ros/lyrical/share/realsense2_description

Why a script and not an OpenSCAD file: the parts of one assembly come from several packages (the CAD
parts of this repository, a camera's description, a gripper's description), and the URDF already says where
each one is. The STL made from it cannot differ from the robot that RViz draws.

--part LINK leaves the subtree below LINK (the link and everything under it) out of <out.stl> and writes it to
<PREFIX><LINK>.stl instead (PREFIX defaults to "<out stem>."), in the same frame and at the same joint values: for a
part that a viewer moves by itself (a gripper finger) or colours by itself (a link whose URDF material is not the
body's). A part may contain another (--part of a link below a --part link): the inner one is cut out of the outer.
--parts-json says, per part, the file, the joint that carries the part, its type, the joint's axis and limits in the
frame of <root link> (what the viewer needs to move the part: the translation is `axis * value` for a prismatic
joint), and the colour (RGBA, 0..1) of the URDF material of the part's first visual that has one, as RViz shows it
(RViz uses a link's URDF material over the colours inside its mesh); "body" says the same for <out.stl>.

--preview out.png also draws the parts, one colour per link, from four sides (matplotlib; each mesh is
thinned to about 12,000 faces for the picture, not for the STL).

Needs: numpy, trimesh (and pycollada for .dae meshes; matplotlib and fast-simplification for --preview).
    pip install trimesh numpy pycollada matplotlib fast-simplification
"""
import argparse
import math
import os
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
    ap.add_argument("--part", action="append", default=[], metavar="LINK",
                    help="write the subtree below LINK to its own STL (repeatable)")
    ap.add_argument("--part-prefix", metavar="PREFIX", help="file name prefix of the --part files (default: the out file's stem and a dot)")
    ap.add_argument("--parts-json", metavar="JSON", help="describe the --part files, their joints and colours")
    ap.add_argument("--preview", metavar="PNG", help="also draw the parts from four sides")
    args = ap.parse_args()
    packages = dict(p.split("=", 1) for p in args.package)
    values = {k: float(v) for k, v in (j.split("=", 1) for j in args.joint)}

    robot = ET.parse(args.urdf).getroot()
    named_colors = {m.get("name"): m.find("color").get("rgba") for m in robot.findall("material") if m.find("color") is not None}

    def visual_color(visual):
        """RGBA of the visual's URDF material (inline colour or a named one), or None."""
        m = visual.find("material")
        if m is None:
            return None
        c = m.find("color")
        rgba = c.get("rgba") if c is not None else named_colors.get(m.get("name"))
        return [float(v) for v in rgba.split()] if rgba else None

    links = {l.get("name"): l for l in robot.findall("link")}
    children = {}
    for j in robot.findall("joint"):
        children.setdefault(j.find("parent").get("link"), []).append(j)
    if args.root not in links:
        sys.exit(f"urdf_to_stl: no link {args.root} in {args.urdf}")

    for part in args.part:
        if part not in links:
            sys.exit(f"urdf_to_stl: no link {part} in {args.urdf} (--part)")
    parent_joint = {j.find("child").get("link"): j for j in robot.findall("joint")}
    part_axis = {}                                  # part link -> (joint, axis and origin in the root frame)
    colors = {}                                     # part (None: the body) -> the first URDF material colour
    meshes, todo = [], [(args.root, np.eye(4), None)]
    while todo:
        name, T, part = todo.pop()
        if name in args.part:
            part = name
            j = parent_joint[name]
            Tj = T @ np.linalg.inv(joint_motion(j, values.get(j.get("name"), 0.0)))   # the joint's own frame (root's)
            axis_el = j.find("axis")
            axis = np.array([float(v) for v in axis_el.get("xyz").split()]) if axis_el is not None else np.array([1.0, 0, 0])
            part_axis[name] = (j, Tj[:3, :3] @ axis if j.get("type") != "fixed" else None)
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
            meshes.append((name, path, mesh, part))
            color = visual_color(visual)
            if color is not None:
                colors.setdefault(part, color)
        for j in children.get(name, []):
            todo.append((j.find("child").get("link"),
                         T @ pose(j.find("origin")) @ joint_motion(j, values.get(j.get("name"), 0.0)), part))

    if not meshes:
        sys.exit(f"urdf_to_stl: no visual meshes below {args.root}")
    main_meshes = [m for m in meshes if m[3] is None]
    merged = None
    if main_meshes:                                 # every link may be a --part: then there is no rest to write
        merged = trimesh.util.concatenate([m for _, _, m, _ in main_meshes])
        merged.apply_scale(1000.0)                  # m -> mm
        merged.export(args.out)
    stem = args.out[:-4] if args.out.lower().endswith(".stl") else args.out
    prefix = args.part_prefix if args.part_prefix is not None else f"{stem}."
    if args.part_prefix is not None and "/" not in prefix:
        prefix = f"{os.path.dirname(args.out) or '.'}/{prefix}"
    parts = {}
    for part in args.part:
        sub = [m for _, _, m, g in meshes if g == part]
        if not sub:
            sys.exit(f"urdf_to_stl: no visual meshes below {part} (--part)")
        pm = trimesh.util.concatenate(sub)
        pm.apply_scale(1000.0)
        path = f"{prefix}{part}.stl"
        pm.export(path)
        j, axis = part_axis[part]
        limit = j.find("limit")
        parts[part] = {"file": path.split("/")[-1], "joint": j.get("name"), "type": j.get("type"),
                       "axisInRoot": [round(float(v), 6) for v in axis] if axis is not None else None,
                       "lower": float(limit.get("lower", 0)) if limit is not None else None,
                       "upper": float(limit.get("upper", 0)) if limit is not None else None,
                       "color": colors.get(part), "faces": int(len(pm.faces))}
        print(f"  part {part}: {len(pm.faces)} faces -> {path}; joint {j.get('name')} ({j.get('type')}), "
              f"axis in {args.root} {np.round(axis, 4) if axis is not None else '-'}")
    if args.parts_json:
        import json
        with open(args.parts_json, "w") as f:
            json.dump({"root": args.root, "units": "mm; axisInRoot is a unit vector; joint values in m or rad; colour RGBA 0..1",
                       "body": ({"file": os.path.basename(args.out), "color": colors.get(None), "faces": int(len(merged.faces))}
                                 if merged is not None else None),
                       "parts": parts}, f, indent=2)
    for name, path, mesh, group in meshes:
        b = mesh.bounds * 1000.0
        print(f"  {name:24s} {path.split('/')[-1]:36s} bbox mm {np.round(b[0], 1)} .. {np.round(b[1], 1)}"
              + (f"  (part {group})" if group else ""))
    whole = trimesh.util.concatenate([m for _, _, m, _ in meshes])
    whole.apply_scale(1000.0)
    b = whole.bounds
    print(f"{len(main_meshes)} meshes{', ' + str(len(merged.faces)) + ' faces -> ' + args.out if merged is not None else ' (none: every link is a part)'}\n"
          f"all {len(meshes)} meshes, {len(whole.faces)} faces; bbox (mm, frame of {args.root}): {np.round(b[0], 1)} .. {np.round(b[1], 1)}  size {np.round(b[1] - b[0], 1)}")
    if args.preview:
        preview([(n, p_, m) for n, p_, m, _ in meshes], b, args.root, args.preview)
        print(f"preview -> {args.preview}")


if __name__ == "__main__":
    main()
