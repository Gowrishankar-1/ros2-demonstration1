"""
my_node.py

A ROS node for the demonstration task.
It:
- republishes /map to /ecte477/slam_map
- starts exploration after 15 seconds
- builds an exploration path from /odom
- detects when exploration is finished
- waits 8 seconds, then sends the robot home
- publishes a home path while the robot returns
"""

import rclpy       # Import the main ROS 2 Python library.Without rclpy, Python cannot communicate with ROS 2.
from rclpy.node import Node # Import the base Node class. Your custom node class must inherit from this.

from nav_msgs.msg import OccupancyGrid, Odometry, Path # Import message type for maps, odometry, paths./map uses OccupancyGrid messages./odom uses Odometry messages.We use Path to publish both exploration and return-home paths
from geometry_msgs.msg import PoseStamped        #Import PoseStamped.A Path is made of many PoseStamped messages.
from visualization_msgs.msg import MarkerArray   # Import MarkerArray.The stack points from the explorer are visual markers.
from std_msgs.msg import String                  # Import String.# We use this to send the "start" command to the explorer.
# Import QoS classes.QoS controls how ROS 2 publishers and subscribers exchange data.
from rclpy.qos import (
    QoSProfile,  # Defines the overall QoS settings.
    QoSDurabilityPolicy,  # Controls whether old messages are kept for new subscribers.
    QoSHistoryPolicy,      # Controls how many previous messages are stored.
    QoSReliabilityPolicy,  # Controls whether messages are sent reliably.
)


class MyNode(Node): # Defining custom ROS node class.It inherits from Node, so it becomes a proper ROS 2 node.
    def __init__(self): # Constructor: this runs automatically when the node object is created.
        super().__init__('demo1_node')   # Call the parent Node constructor and give this node a name.This name will appear in ros2 node list.
        #Create a QoS profile for the map topic.This is very important because /map usually uses TRANSIENT_LOCAL.That means new subscribers can still receive the latest map.
        map_qos = QoSProfile(    #I change qos_policy to map_qos to make it sound more specific for the map, for my better understanding
            durability=QoSDurabilityPolicy.TRANSIENT_LOCAL,  # Keep last map for late subscribers
            reliability=QoSReliabilityPolicy.RELIABLE,       # Make sure map messages arrive reliably
            history=QoSHistoryPolicy.KEEP_LAST,              # Keep only the most recent messages
            depth=1,                                         # Only need the latest map
        )
        default_qos = 10  # Default queue size for normal topics.This is fine for odom, paths, and string commands.
            #PUBLISHERS   #QUESTION3
        self.map_pub = self.create_publisher( # Create a publisher for the map we will republish. 
            OccupancyGrid, '/ecte477/slam_map', map_qos # Assignment wants the map on /ecte477/slam_map, not just /map.
        ) #QUESTION6
        self.explorer_path_pub = self.create_publisher(  # Create a publisher for the exploration path.
            Path, '/ecte477/explorer', default_qos       # This will publish where the robot has travelled while exploring.
        ) #QUESTION6
        self.home_path_pub = self.create_publisher(       # Create a publisher for the home/return path.
            Path, '/ecte477/home', default_qos             # This will publish where the robot goes while returning home.
        )   #Publisher Defined QUESTION2
        self.start_pub = self.create_publisher(          # Create a publisher for the start command.                  
            String, '/start_explore', default_qos        # We discovered maze_explorer3 listens on /start_explore.
        ) #QUESTION5
        self.goal_pub = self.create_publisher(         # Create a publisher for the home goal.
            PoseStamped, '/goal_pose', default_qos      # Nav2 listens on /goal_pose for navigation goals.
        )
            #SUBSCRIBERS         #QUESTION3
        self.map_sub = self.create_subscription(        # Subscribe to the original /map topic.
            OccupancyGrid, '/map', self.callback_map, map_qos  # Whenever a new map arrives, callback_map() will run.
        )    #QUESTION6
        self.odom_sub = self.create_subscription(      # Subscribe to the robot odometry topic.
            Odometry, '/odom', self.callback_odom, default_qos   # Whenever odom arrives, callback_odom() will run.
        )     #QUESTION4
        self.stack_sub = self.create_subscription(       # Subscribe to the stack points topic from the explorer.
            MarkerArray, '/stack_points', self.callback_stack_points, default_qos   # This is used to detect when exploration is finished and also to build the home path.
        )

        self.explorer_path = Path()           # Create an empty Path object for the exploration path.
        self.explorer_path.header.frame_id = 'odom'  # Set its frame_id to odom.This tells RViz what coordinate frame the path belongs to.

        self.home_path = Path()                # Create an empty Path object for the home path.
        self.home_path.header.frame_id = 'odom' # Set its frame_id also to odom.

        self.last_x = None    # Store the previous x position.Used to avoid adding too many nearly identical path points.
        self.last_y = None    # Store the previous y position.
        self.min_dist = 0.05   # Minimum distance the robot must move before we add a new point.This keeps the path cleaner and avoids too many duplicate points.

        self.exploration_started = False  #Flag to track whether exploration has started yet.
        self.exploration_finished = False # Flag to track whether exploration has finished.
        self.returning_home = False       # Flag to track whether the robot is currently returning home.
        self.goal_sent = False             # Flag to ensure the home goal is only published once.
           
        self.start_timer = self.create_timer(15.0, self.start_exploration)  #QUESTION 2 Create a one-purpose timer that triggers start_exploration() after 15 seconds.This satisfies the requirement that exploration starts after a delay.

        self.get_logger().info('demo1_node started')  # Print a startup message to the terminal. Useful for debugging and confirming the node started.
      # This function is called by the 15-second timer.
    def start_exploration(self):
        if self.exploration_started: # If exploration already started, do nothing. Prevents repeated start messages.
            return
            
        msg = String() #QUESTION2 Create a String message object   
        msg.data = 'start'   #QUESTION2 Set its text to "start".maze_explorer3 waits for this exact command
        self.start_pub.publish(msg)  # #QUESTION2 Publish the start message to /start_explore.  
        self.exploration_started = True  # Record that exploration has now started.
        self.get_logger().info('Published start command for exploration')  # Print a log message for debugging

        self.destroy_timer(self.start_timer) # Destroy the timer so it does not fire again.
     # Callback for the /map subscription.This runs every time a map message arrives.  #QUESTION3
    def callback_map(self, data): # Republish the incoming map directly to /ecte477/slam_map.This satisfies the assignment requirement for the map topic
        self.map_pub.publish(data)
      # Callback for the /odom subscription.This runs every time an odometry message arrives.
    def callback_odom(self, data):
        pose = PoseStamped()   # QUESTION6 Create a PoseStamped object. Path messages store a list of PoseStamped, not Odometry.
        pose.header = data.header # Copy the header from odometry.The header contains frame and timestamp information.
        pose.pose = data.pose.pose  # QUESTION6 Copy the pose part from odometry. Odometry stores pose inside data.pose.pose.

        x = pose.pose.position.x # Extract current x position.
        y = pose.pose.position.y # Extract current y position.

        if self.last_x is None or self.last_y is None:  # If this is the first point, add it automatically.
            add_point = True
        else:
            dx = x - self.last_x # Calculate x movement since last stored point.
            dy = y - self.last_y # Calculate y movement since last stored point.
            add_point = (dx * dx + dy * dy) ** 0.5 > self.min_dist # Compute Euclidean distance and only add point if robot moved enough.

        if add_point:  # Only add and publish a new path point if the robot moved enough.
            if not self.returning_home: # If the robot is not returning home yet, add this pose to the exploration path.
                self.explorer_path.header = data.header  # Update the path header with current odom header.
                self.explorer_path.poses.append(pose) # QUESTION6 Append the new pose to the exploration path.
                self.explorer_path_pub.publish(self.explorer_path) # QUESTION6 Publish the updated exploration path.
            else:
                self.home_path.header = data.header    # Otherwise, if robot is returning home,add the pose to the home path instead.
                self.home_path.poses.append(pose)      
                self.home_path_pub.publish(self.home_path)
               # Save the current position as the new previous point.
            self.last_x = x
            self.last_y = y
             
    def callback_stack_points(self, stack_points):    # Callback for stack points from the explorer.This helps detect when exploration is finished.
        if not self.exploration_finished and len(stack_points.markers) == 0: #QUESTION4 # If exploration is not already marked finished and the stack becomes empty,then we assume the explorer is done.
            self.exploration_finished = True  # Mark exploration as finished.
            self.get_logger().info('Exploration finished detected') # Log the event.
            self.return_timer = self.create_timer(8.0, self.send_robot_home)   #QUESTION4  # Start a new timer that waits 8 seconds,then calls send_robot_home().
            return # Exit this callback now.

        if self.returning_home: # QUESTION6 If the robot is already returning home,rebuild the home path from the stack marker positions.
            self.home_path = Path()  # Reset the home path so it reflects the latest stack points.
            self.home_path.header.frame_id = 'odom'  # Set the frame for the home path.

            for marker in stack_points.markers: # Loop through every marker in the stack.
                pose = PoseStamped()  # Create a PoseStamped for each marker.
                pose.header = marker.header # Copy the marker header.
                pose.pose = marker.pose  # Copy the marker pose.
                self.home_path.poses.append(pose) #QUESTION6 Add this pose to the home path.

            self.home_path_pub.publish(self.home_path) #QUESTION6 Publish the updated home path.

    def send_robot_home(self):  # This function is called after the 8-second return timer expires.
        if self.goal_sent:  # If the goal has already been sent, do nothing.  Prevents multiple repeated goal messages.
            return

        goal = PoseStamped() #QUESTION5 # Create a PoseStamped goal message for Nav2.
        goal.header.frame_id = 'map'    #QUESTION5 # Set the coordinate frame to map. Goal positions for Nav2 are normally in the global map frame.
        goal.header.stamp = self.get_clock().now().to_msg()    #QUESTION5 # Add the current timestamp.
        goal.pose.position.x = 0.0 # QUESTION5 Set the goal position to the origin. This means “return home” to (0,0,0).
        goal.pose.position.y = 0.0  # QUESTION5
        goal.pose.position.z = 0.0   # QUESTION5
        goal.pose.orientation.x = 0.0 # Set a neutral orientation quaternion.
        goal.pose.orientation.y = 0.0
        goal.pose.orientation.z = 0.0
        goal.pose.orientation.w = 1.0

        self.goal_pub.publish(goal)  #QUESTION5 Publish the goal to Nav2.
        self.returning_home = True # Mark that we are now returning home
        self.goal_sent = True  # Mark that the goal has been sent so it is not sent again.
        self.get_logger().info('Published goal_pose to return home') # Log the event.

        self.destroy_timer(self.return_timer) # Destroy the return timer so it does not repeat.


def main(args=None): # Main function: the standard entry point for a ROS 2 Python node.
    rclpy.init(args=args) # Initialise ROS 2 communications
    node = MyNode() # Create an instance of your node class.
    rclpy.spin(node) # Keep the node alive so it can process callbacks.
    node.destroy_node()  # Cleanly destroy the node when finished.
    rclpy.shutdown() # Shut ROS down cleanly.


if __name__ == '__main__':   #Standard Python check:only run main() if this file is executed directly.
    main()
