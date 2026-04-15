🤖 ROS2 Autonomous Maze Exploration
🚀 Overview

This project implements an autonomous exploration and return-to-home system using ROS 2 with a TurtleBot3 robot in a Gazebo simulation environment. The system integrates SLAM, navigation (Nav2), and a custom ROS 2 node to coordinate exploration, mapping, and navigation tasks.

🧠 Key Features
⏱️ Delayed Autonomous Start – Exploration begins automatically after a timed trigger
🗺️ SLAM Integration – Real-time map generation and republishing for visualization
📍 Path Tracking – Publishes exploration and return paths using ROS Path messages
🔍 Exploration Completion Detection – Monitors stack-based frontier exploration
🏠 Return-to-Home Navigation – Sends goal to origin using Nav2
📡 Topic-Based Communication – Fully decoupled ROS architecture using publishers/subscribers
🏗️ System Architecture

The system is composed of:

SLAM Module → Generates map (/map)
Navigation (Nav2) → Handles path planning and control
Explorer Node (maze_explorer3) → Performs frontier-based exploration
Custom Node (my_node) → Coordinates system logic
RViz → Visualizes map, robot, and paths
⚙️ Technical Highlights
Implemented using ROS 2 (Jazzy) and Python (rclpy)
Used QoS (TRANSIENT_LOCAL) for reliable map republishing
Converted Odometry → PoseStamped → Path for trajectory visualization
Used ROS Timers for non-blocking delays (15s start, 8s return trigger)
Designed a state-driven node (explore → detect finish → return home)

📂 Project Structure
demonstration1/
├── demonstration1/
│   └── my_node.py
├── launch/
│   └── start_all.launch.xml
├── rviz/
│   └── my_layout.rviz
├── package.xml
├── setup.py


▶️ How to Run
cd ~/ros2_ws
colcon build --packages-select demonstration1 --symlink-install
source install/setup.bash

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch practice_mazes maze_6_world.launch.xml
ros2 launch demonstration1 start_all.launch.xml
```
## 📊 Demo

### 🧭 Overview
<img src="images/overview.png" alt="Overview" width="700"/>

### 🧱 Gazebo Simulation
<img src="images/gazebo.png" alt="Gazebo" width="700"/>

### 📍 RViz Visualization
<img src="images/rviz.png" alt="RViz" width="700"/>

💡 What I Learned
Practical ROS 2 system integration (SLAM + Nav2 + custom nodes)
Debugging using ROS tools (ros2 topic, node, echo)
Designing event-driven robotic systems using timers and callbacks
Managing inter-node communication through topics and QoS

🎯 Why This Project Matters

This project demonstrates the ability to:

Build and integrate full robotic systems
Debug real-world ROS pipelines
Translate theoretical robotics concepts into working implementations