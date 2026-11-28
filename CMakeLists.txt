cmake_minimum_required(VERSION 3.8)
project(cad_parts_description)

find_package(ament_cmake REQUIRED)

# Installed under the repository's own paths (share/cad_parts_description/robotics/<part>/urdf, .../stl),
# so that a package:// URL reads like the path in the repository. The meshes are the repository's own STL
# files; nothing is copied into the package.
install(DIRECTORY ros/urdf DESTINATION share/${PROJECT_NAME}/ros)
install(DIRECTORY robotics/ur5-camera-mount/urdf
  DESTINATION share/${PROJECT_NAME}/robotics/ur5-camera-mount)
install(FILES robotics/ur5-camera-mount/stl/ur5_camera_mount_assembly.stl
  DESTINATION share/${PROJECT_NAME}/robotics/ur5-camera-mount/stl)
install(DIRECTORY robotics/robotiq-hand-e/urdf
  DESTINATION share/${PROJECT_NAME}/robotics/robotiq-hand-e)
install(FILES robotics/robotiq-hand-e/stl/io_coupling_ur_cb.stl
  DESTINATION share/${PROJECT_NAME}/robotics/robotiq-hand-e/stl)

ament_package()
