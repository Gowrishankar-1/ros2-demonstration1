# ROS2 Demonstration 1

Autonomous maze exploration and return-to-home system using ROS 2, Nav2, SLAM, Gazebo, and RViz.

## Features
- Launches SLAM, navigation, maze explorer, RViz, and custom node
- Starts exploration automatically after a delay
- Republishes map to `/ecte477/slam_map`
- Tracks exploration and return-home paths
- Detects exploration completion
- Sends robot back to origin using `/goal_pose`

## Technologies
- ROS 2 Jazzy
- TurtleBot3
- Nav2
- SLAM Toolbox
- Gazebo
- RViz
- Python (`rclpy`)

## Package Structure
- `demonstration1/my_node.py` — custom ROS 2 node
- `launch/start_all.launch.xml` — launch file
- `rviz/my_layout.rviz` — RViz configuration

## Usage
Place this package inside `ros2_ws/src` and build with:

```bash
colcon build --packages-select demonstration1 --symlink-install
source install/setup.bash
