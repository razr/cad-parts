# Intel RealSense D455 Depth Camera

**STL** mesh of the **Intel RealSense D455** stereo depth camera, as shipped with the ROS 2 wrapper
[`realsense-ros`](https://github.com/realsenseai/realsense-ros) (`realsense2_description/meshes/d455.stl`),
used here unchanged so that it is the same mesh the ROS description draws.

---

## Folder Structure

```text
intel-realsense-d455/
├── README.md
└── stl/
    └── intel_realsense_d455.stl     # byte-identical to realsense2_description/meshes/d455.stl
```

---

## Source and License

| | |
|:---|:---|
| **Upstream file** | `realsense2_description/meshes/d455.stl` in [`realsenseai/realsense-ros`](https://github.com/realsenseai/realsense-ros) (`ros2-master`; the repository was `IntelRealSense/realsense-ros`) |
| **Git blob** | `9b30406e532f7c3939e6f52440c8f85bc7e2b934` (the same for `r/4.59.2`, the version built in `rvc-blueprints`) |
| **Last changed upstream** | 2021-11-23, `7142a3627` "add forgotten d455.stl file" |
| **License** | Apache-2.0, the license of `realsense-ros` (`LICENSE` of that repository) |

Check the copy with `git hash-object stl/intel_realsense_d455.stl`.

---

## Mesh

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| **Units** | **mm** | |
| **Size (W × H × D)** | **124.0 × 29.0 × 26.0 mm** | the D455 datasheet size |
| **Frame** | origin at the **centre of the front face** | `x` width (**±62.0 mm**), `y` height (**±14.5 mm**), body from `z = −26.0` (rear face) to `z = 0` (front face); the camera looks along **+z** |
| **Faces** | 51,162 | a simplified shell, not watertight |
| **Mounting holes** | **not found in this mesh** | the rear M4 holes and the 1/4"-20 thread are not in this mesh; the hole pitch for [Part 4 of the UR5 camera mount](../../robotics/ur5-camera-mount/) is that part's own (`±47.5 mm`, `95 mm`) |

In the ROS description (`realsense2_description`, `_d455.urdf.xacro`) the same mesh sits in the camera's
`link` frame, between the infrared cameras, turned by `rpy = (π/2, 0, π/2)`; the camera's optical frames
come from the driver or, in a simulation, from the description with `use_nominal_extrinsics`.

---

## Compatible Mounts in This Repository

* **[UR5 Adjustable Camera Mount (`Part 4`)](../../robotics/ur5-camera-mount/):** the crossbar's RealSense holes (`−47.5 mm` datum hole and `+47.5 mm` slot) carry the camera on the wrist.
* **[UR5 wrist stack](../../robotics/ur5-wrist-stack/):** the camera mount, the coupling, the Hand-E and this camera on a UR tool flange, in one STL.
