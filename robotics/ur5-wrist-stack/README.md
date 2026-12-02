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
| Hand-E | **32.8 … 136.9 mm** (fingers to **183.9 mm**) | base frame **37.9 mm** from the flange, its shoulder on the coupling's rim; `ee_link`, the middle of the finger pads, **170.4 mm** |
| RealSense D455 | **72.5 … 98.5 mm**, `x = 96.5 … 125.5 mm` | on the bracket's crossbar face, looking along `+z` |
| **Whole stack** | **163.0 × 124.0 × 189.9 mm** | `x −37.5 … 125.5`, `y −62.0 … 62.0`, `z −6.0 … 183.9` |

The mount is the assembly made with the arm at **45°** and the bracket at **0°** (its default).

**Seating is measured from the files, not from a robot.** The mount's boss is taken to bottom on the floor of the coupling's recess (the boss is 8 mm long and the recess 3 mm
deep, so a gap stays between their shoulders). The Hand-E sits with its shoulder on the coupling's rim, with no gap:
measured between the two meshes, the rim and the raised features inside it touch the Hand-E's shoulder at one distance
(within 0.3 mm). The Hand-E's Ø 63 mm centring ring, 5.1 mm long, is then 2.2 mm deeper than the coupling's 2.9 mm
pocket, so the two vendor meshes overlap there: one of them is not exact. The rotation about the tool axis is fixed by
the Ø 6 mm dowel pin: the lug of the mount is `+x`, the coupling is turned by −90° so its pin hole lies on the same
line, the Hand-E is turned by **+90°** (see below), so its fingers close along `y`, and the D455 is rolled with its top toward the tool axis. Check these
against the real stack before relying on the numbers.

**The Hand-E is turned 90° on the coupling.** Robotiq's STEP lists four mounting screws for the Hand-E. At 90° (or 270°) all four meet the coupling's four Ø4.2 mm holes; at 0° or 180° only one does (measured between the two meshes: the six screw bosses of the Hand-E at r = 30 mm, 60° apart, against the coupling's holes). 90° and 270° fit alike, because the screw pattern is symmetric under a half turn; I took +90°. With that, the fingers close along `y`, across the long side of the camera bracket. Check the direction (90° or 270°) against the real parts.

**The 10-pin connectors do not coincide in these meshes.** The coupling has a block of 10 contacts, 2 columns × 5 rows at 2.54 mm, within 18 mm of the axis. The Hand-E's mating face has two strips of 5 contacts at 4.5 mm, 19 to 34 mm from the axis, 28.5 mm apart; its STEP names no connector and the mesh has no socket at 2.54 mm pitch at any depth. No rotation makes them meet, so the Hand-E's connector is not drawn in the file as the coupling's counterpart.

### Split for a viewer that moves the fingers

`stl/ur5_wrist_stack_realsense_d455_without_fingers.stl` is the same assembly without the Hand-E's two fingers (271,762 faces), and
`ur5_wrist_stack_realsense_d455_without_fingers.hande_left_finger.stl` (2,756 faces) and `….hande_right_finger.stl` (5,590) are the
fingers, each in the same frame (`tool0`, mm) at joint zero (open), so that body plus fingers is the whole stack
(271,762 + 2,756 + 5,590 = 280,108 faces). `ur5_wrist_stack_realsense_d455_parts.json` names the joint that carries each finger and its
axis in that frame: the left finger moves along `+y`, the right along `-y`, 0 to 0.025 m each (the right joint mimics the left). A viewer
moves a finger by `axis * travel`. Made by the same script:

```bash
scripts/urdf_to_stl.py robot.urdf tool0 robotics/ur5-wrist-stack/stl/ur5_wrist_stack_realsense_d455_without_fingers.stl \
    --part hande_left_finger --part hande_right_finger \
    --parts-json robotics/ur5-wrist-stack/stl/ur5_wrist_stack_realsense_d455_parts.json \
    --package cad_parts_description=... --package realsense2_description=... --package robotiq_description=...
```

The URSimX 3D view uses these (ur-ai-sdk, `urcapsx/wrist-stack-3d`).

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
