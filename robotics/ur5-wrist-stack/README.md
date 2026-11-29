# UR5 Wrist Stack: Camera Mount, UR Coupling, Hand-E and a Depth Camera

One **STL** per camera of everything that sits on the **Universal Robots UR5** tool flange (`ISO 9409-1-50-4-M6`),
in the order it is stacked, male part into female part:

1. **UR tool flange** (the UR wrist, **Ø 63 mm** male)
2. **[UR5 Adjustable Camera Mount](../ur5-camera-mount/)** with its arm and bracket (`ur5_camera_mount_assembly.stl`)
3. **[Robotiq UR CB I/O Coupling](../robotiq-hand-e/)** (`io_coupling_ur_cb.stl`)
4. **Robotiq Hand-E** gripper with its two fingers, open
5. **A depth camera** on the bracket, one of the two the mount takes:

| Camera | Assembly | State |
| :--- | :--- | :--- |
| **[Intel RealSense D455](../../sensors/intel-realsense-d455/)** | `stl/ur5_wrist_stack_realsense_d455_assembly.stl` | done (below) |
| **[Orbbec Gemini 335Lg](../../sensors/orbbec-gemini-335Lg/)** | `stl/ur5_wrist_stack_orbbec_gemini_335Lg_assembly.stl` | not made yet: its holes on the bracket (`−37.5 mm` datum hole, `+23.0 mm` slot, `60.5 mm`) are asymmetric, so its place on the crossbar has to be worked out from its mesh first |

Everything below is the RealSense D455 variant.

---

## Folder Structure

```text
ur5-wrist-stack/
├── README.md
└── stl/
    └── ur5_wrist_stack_realsense_d455_assembly.stl    # all six meshes, merged (280,108 faces, 14 MB)
```

---

## Frame and Size

Units are **mm**. The frame is the UR tool flange (`tool0`): the origin is the centre of the flange face, `+z` along
the tool axis away from the robot, `+x` toward the lug of the camera mount (the pin line of the Ø 6 mm dowel).

| Part | Extent along the tool axis (`z`) | Notes |
| :--- | :--- | :--- |
| Camera mount | **−6.0 … 72.5 mm** | its Ø 63.5 × 6 mm skirt slides over the wrist, so it starts 6 mm below the flange face |
| UR CB coupling | **21.0 … 38.0 mm** | its Ø 63 mm recess sits on the Ø 63 × 8 mm boss of the mount (boss end at `z = 24`) |
| Hand-E | **35.0 … 139.1 mm** (fingers to **186.1 mm**) | base frame **40.1 mm** from the flange; `ee_link`, the middle of the finger pads, **172.6 mm** |
| RealSense D455 | **72.5 … 98.5 mm**, `x = 96.5 … 125.5 mm` | on the bracket's crossbar face, looking along `+z` |
| **Whole stack** | **163.0 × 124.0 × 192.1 mm** | `x −37.5 … 125.5`, `y −62.0 … 62.0`, `z −6.0 … 186.1` |

The mount is the assembly made with the arm at **45°** and the bracket at **0°** (its default).

**Seating is measured from the files, not from a robot.** Each male part is taken to bottom on the floor of the
female one (the mount's boss is 8 mm long and the coupling's recess 3 mm deep, so a gap stays between their
shoulders); the Hand-E's spigot on the floor of the coupling's pocket. The rotation about the tool axis is fixed by
the Ø 6 mm dowel pin: the lug of the mount is `+x`, the coupling is turned by −90° so its pin hole lies on the same
line, the Hand-E's fingers close along `x`, and the D455 is rolled with its top toward the tool axis. Check these
against the real stack before relying on the numbers.

---

## How It Is Made

The STL is generated from the robot description, not drawn: `scripts/urdf_to_stl.py` places every visual mesh of
the URDF subtree below `tool0` as the URDF places it, with every joint at zero, and merges them. It cannot differ
from what RViz draws.

```bash
# 1. the description (ROS 2 lyrical; packages cad_parts_description, robotiq_description, realsense2_description)
xacro ros/urdf/ur-wrist-stack-realsense-d455-with-hande.xacro > robot.urdf

# 2. the STL (pip install numpy trimesh pycollada)
scripts/urdf_to_stl.py robot.urdf tool0 robotics/ur5-wrist-stack/stl/ur5_wrist_stack_realsense_d455_assembly.stl \
    --package cad_parts_description=/opt/ros/lyrical/share/cad_parts_description \
    --package realsense2_description=/opt/ros/lyrical/share/realsense2_description \
    --package robotiq_description=/opt/ros/lyrical/share/robotiq_description
```

The placements are in the URDF: [`ros/urdf/ur-wrist-stack.xacro`](../../ros/urdf/ur-wrist-stack.xacro) (the stack),
[`robotics/ur5-camera-mount/urdf/`](../ur5-camera-mount/urdf/) and [`robotics/robotiq-hand-e/urdf/`](../robotiq-hand-e/urdf/)
(one part each).

---

## What Is In the STL, and Under Which License

| Mesh | From | License |
| :--- | :--- | :--- |
| UR5 camera mount assembly | this repository, `robotics/ur5-camera-mount/stl/` | this repository |
| UR CB I/O coupling | this repository, `robotics/robotiq-hand-e/stl/` | vendor model, see that folder |
| RealSense D455 | `realsense2_description/meshes/d455.stl` of [`realsense-ros`](https://github.com/realsenseai/realsense-ros) (also `sensors/intel-realsense-d455/`) | Apache-2.0 |
| Hand-E body and two fingers | `robotiq_description/meshes/visual/hand_e/*.dae` of [`robotiq-ros`](https://github.com/robotiq/robotiq-ros) `v1.4.1`, converted | BSD-3-Clause |

The Hand-E here is Robotiq's own description, because it has the fingers as separate, moving parts; the Hand-E
files in `robotics/robotiq-hand-e/` (body without fingertips, one fingertip) are not used.
