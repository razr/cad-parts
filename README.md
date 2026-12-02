# CAD Parts

A collection of parametric **OpenSCAD** models, ready-to-print **STL** meshes, and vendor **STEP** files for robotics mounts, grippers, depth sensors, workshop accessories, and workcell demonstrators.

## Repository Structure

```text
cad-parts/
├── README.md
├── scripts/
│   ├── render_stl.sh                        # Batch-compiles .scad and .step/.stp files into .stl meshes
│   ├── stl_to_scad.py                       # Generates OpenSCAD wrappers or polyhedrons from .stl files
│   ├── stl_to_step.sh                       # Converts watertight .stl meshes into .step solids via FreeCAD
│   └── urdf_to_stl.py                       # Merges the visual meshes of a URDF subtree into one .stl, placed as the URDF places them (`--part LINK` leaves a moving part out into its own file)
├── robotics/
│   ├── ur5-camera-mount/                    # Indexed eye-in-hand camera mount for UR5 (RealSense & Orbbec)
│   ├── vention-iso50-to-iso80-adaptor/      # Vention ISO 50 to ISO 80 tool flange adaptor (MO-GR-015-0080)
│   ├── ur5-wrist-stack/                     # The whole UR5 wrist in one STL per camera: camera mount, coupling, Hand-E and a RealSense D455 (Orbbec to follow)
│   ├── robotiq-hand-e/                      # Robotiq Hand-E adaptive gripper & UR coupling models
│   └── ur-accessories/                      # Threaded M8 wrist connector dust cap & UR control box key
├── sensors/
│   ├── intel-realsense-d455/                # Intel RealSense D455 mesh (from realsense-ros, Apache-2.0)
│   └── orbbec-gemini-335Lg/                # Orbbec Gemini 335Lg stereo RGB-D camera STEP & STL models
└── workcells/
    ├── vap-demonstrator/                    # VAP demonstrator acrylic base plate & calibration blocks
    └── ur-steel-pedestal/                   # JUGARD+KÜNSTNER 780x780x815 mm steel pedestal & GD-60F casters
```

## ROS Package `cad_parts_description`

The repository is also a ROS 2 package (`package.xml` and `CMakeLists.txt` in the root). Each part that sits on a
robot keeps its ROS description in a `urdf/` folder next to its `step/`, `scad/` and `stl/` folders; the package
installs them under the same paths. `ros/urdf/ur-wrist-stack.xacro` puts them in order on a UR tool flange:
UR flange → [camera mount](robotics/ur5-camera-mount/) (+ RealSense D455) → [UR CB coupling](robotics/robotiq-hand-e/) → Robotiq Hand-E.

## Helper Scripts

* **Compile `.scad` & `.step` → `.stl`:** `./scripts/render_stl.sh <target-folder>`
* **Convert `.stl` → `.scad`:** `~/.venv-cad/bin/python3 scripts/stl_to_scad.py <target-folder> --mode wrapper`
* **Convert `.stl` → `.step`:** `./scripts/stl_to_step.sh <target-folder>`
* **Merge a URDF into one `.stl`:** `./scripts/urdf_to_stl.py <robot.urdf> <root link> <out.stl> --package NAME=DIR ...`

## Projects

### Robotics
* **[UR5 Adjustable Camera Mount](robotics/ur5-camera-mount/):** Indexed 22.5°-step wrist mount for Universal Robots (`ISO 9409-1-50-4-M6`), compatible with Intel RealSense D455 and Orbbec Gemini cameras.
* **[Vention ISO 50 to ISO 80 Tool Flange Adaptor](robotics/vention-iso50-to-iso80-adaptor/):** Three-tier robot tool flange adaptor (`P/N: MO-GR-015-0080`) converting between `ISO 9409-1-50-4-M6` and `ISO 9409-1-80-6-M8` tool interfaces.
* **[Robotiq Hand-E Adaptive Gripper](robotics/robotiq-hand-e/):** Vendor STEP models and STL meshes for the Robotiq Hand-E parallel gripper (`50 mm` stroke), symmetrical fingertips, and UR tool flange coupling.
* **[Universal Robots Accessories](robotics/ur-accessories/):** Threaded **M8 × 1.0** wrist connector dust cap and **3 mm / 5 mm double-bit** Rittal cabinet key for UR control boxes.

* **[UR5 Wrist Stack](robotics/ur5-wrist-stack/):** One STL per camera of everything on the UR5 tool flange: the camera mount, the Robotiq UR coupling, the Hand-E with its fingers and a depth camera (RealSense D455 done, Orbbec Gemini 335Lg to follow), generated from the ROS description (`urdf_to_stl.py`).

### Sensors
* **[Intel RealSense D455](sensors/intel-realsense-d455/):** The mesh of the D455 depth camera as shipped with `realsense-ros` (`124 × 29 × 26 mm`, Apache-2.0).
* **[Orbbec Gemini 335Lg Stereo Depth Camera](sensors/orbbec-gemini-335Lg/):** Official vendor STEP model and STL mesh for the Orbbec Gemini 335Lg active stereo RGB-D camera (`60.5 mm` asymmetric rear M4 mounting pattern).

### Workcells
* **[VAP Demonstrator Workcell](workcells/vap-demonstrator/):** Machined `14" × 36" × 0.5"` (`355.6 mm × 914.4 mm × 12.7 mm`) acrylic base plate with counterbored M4 mounting patterns, plus the VAP calibration sphere pedestal and slider grip block.
* **[JUGARD+KÜNSTNER Steel Robot Pedestal](workcells/ur-steel-pedestal/):** Heavy-duty **780 × 780 × 815 mm** welded steel pedestal (`Dwg 16342-0-00-00-0`) with **6 × M10 + 2 × Ø 8 mm** UR20/UR30 mounting pattern, **16 × 12 kg** counterweight plates, and **4 × Xigner / GD-60F** (`1000 kg`) leveling casters.
