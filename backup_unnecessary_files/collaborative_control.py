#!/usr/bin/env python3

import rospy
import time
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String, Bool
from threading import Thread, Event
import requests
import json

# Import your existing components
from webclick_initialize import fwebdriver
from mir_api_control import MiRAPIControl

class CollaborativeRobotController:
    """
    Integrated controller for MiR100 and UR robot collaboration
    
    This class integrates with your existing ROS system and provides
    synchronized control between MiR and UR robots.
    """
    
    def __init__(self, mir_ip="192.168.1.XXX"):
        # Initialize ROS node
        rospy.init_node('collaborative_robot_controller', anonymous=True)
        
        # Initialize MiR controls
        self.web_driver = fwebdriver()
        self.mir_api = MiRAPIControl(mir_ip)
        
        # ROS Publishers and Subscribers
        self.mir_status_pub = rospy.Publisher('/mir/status', String, queue_size=10)
        self.mir_pause_pub = rospy.Publisher('/mir/pause', Bool, queue_size=10)
        self.ur_status_sub = rospy.Subscriber('/ur/status', String, self.ur_status_callback)
        self.collaboration_sub = rospy.Subscriber('/collaboration/command', String, self.collaboration_callback)
        
        # Collaboration state
        self.mir_paused = False
        self.ur_busy = False
        self.collaboration_active = False
        self.pause_event = Event()
        self.resume_event = Event()
        
        # Position tracking
        self.current_mir_position = {"x": 0, "y": 0, "orientation": 0}
        self.target_positions = []
        self.current_target_index = 0
        
        # Start monitoring thread
        self.monitoring_active = True
        self.monitor_thread = Thread(target=self._monitor_robots)
        self.monitor_thread.start()
        
        rospy.loginfo("Collaborative Robot Controller initialized")
    
    def ur_status_callback(self, msg):
        """Handle UR robot status updates"""
        status = msg.data
        if status == "busy":
            self.ur_busy = True
        elif status == "ready":
            self.ur_busy = False
            if self.mir_paused and self.collaboration_active:
                rospy.loginfo("UR finished, resuming MiR")
                self.resume_mir()
    
    def collaboration_callback(self, msg):
        """Handle collaboration commands"""
        command = msg.data
        
        if command == "start_collaboration":
            self.start_collaboration_mode()
        elif command == "stop_collaboration":
            self.stop_collaboration_mode()
        elif command == "pause_mir":
            self.pause_mir()
        elif command == "resume_mir":
            self.resume_mir()
        elif command.startswith("ur_operation_complete"):
            self.resume_mir()
    
    def start_collaboration_mode(self):
        """Start collaborative mode"""
        self.collaboration_active = True
        rospy.loginfo("Collaboration mode activated")
    
    def stop_collaboration_mode(self):
        """Stop collaborative mode"""
        self.collaboration_active = False
        self.resume_mir()  # Ensure MiR is not left paused
        rospy.loginfo("Collaboration mode deactivated")
    
    def pause_mir(self):
        """Pause MiR robot"""
        if not self.mir_paused:
            success = self.mir_api.pause_robot()
            if success:
                self.mir_paused = True
                self.pause_event.set()
                self.mir_status_pub.publish("paused")
                self.mir_pause_pub.publish(True)
                rospy.loginfo("MiR paused successfully")
                return True
        return False
    
    def resume_mir(self):
        """Resume MiR robot"""
        if self.mir_paused:
            success = self.mir_api.resume_robot()
            if success:
                self.mir_paused = False
                self.resume_event.set()
                self.pause_event.clear()
                self.mir_status_pub.publish("active")
                self.mir_pause_pub.publish(False)
                rospy.loginfo("MiR resumed successfully")
                return True
        return False
    
    def execute_collaborative_mission(self, mission_sequence):
        """
        Execute a mission sequence with collaboration points
        
        Args:
            mission_sequence: List of mission steps with collaboration points
            Format: [
                {
                    "type": "move",
                    "params": {"x": 1.0, "y": 0.0, "orientation": 0},
                    "collaborate_at_end": True
                },
                {
                    "type": "wait", 
                    "params": {"minutes": 0, "seconds": 5}
                }
            ]
        """
        
        self.start_collaboration_mode()
        
        for i, step in enumerate(mission_sequence):
            rospy.loginfo(f"Executing mission step {i+1}: {step['type']}")
            
            if step["type"] == "move":
                params = step["params"]
                
                # Execute movement using web driver for precision
                self.web_driver.edit_and_run(
                    params.get("x", 0),
                    params.get("y", 0), 
                    params.get("orientation", 0)
                )
                
                # Wait for movement to complete
                self._wait_for_movement_completion()
                
                # Check if collaboration is needed at this point
                if step.get("collaborate_at_end", False):
                    self._handle_collaboration_point(i)
            
            elif step["type"] == "wait":
                params = step["params"]
                wait_time = params.get("minutes", 0) * 60 + params.get("seconds", 0)
                rospy.loginfo(f"Waiting for {wait_time} seconds")
                time.sleep(wait_time)
        
        self.stop_collaboration_mode()
        rospy.loginfo("Collaborative mission completed")
    
    def _handle_collaboration_point(self, step_index):
        """Handle collaboration at a specific point"""
        rospy.loginfo(f"Collaboration point reached at step {step_index}")
        
        # Pause MiR
        self.pause_mir()
        
        # Notify that MiR is ready for UR operation
        rospy.loginfo("MiR paused, ready for UR operation")
        
        # Publish collaboration status
        collab_msg = String()
        collab_msg.data = f"mir_ready_for_ur_step_{step_index}"
        self.mir_status_pub.publish(collab_msg.data)
        
        # Wait for UR to signal completion or timeout
        timeout = 300  # 5 minutes timeout
        start_time = time.time()
        
        while (time.time() - start_time < timeout and 
               self.mir_paused and 
               self.collaboration_active):
            
            # Check if UR has signaled completion
            if not self.ur_busy and self.resume_event.wait(1):
                break
                
            rospy.sleep(0.1)
        
        if time.time() - start_time >= timeout:
            rospy.logwarn("Collaboration timeout - resuming MiR")
            self.resume_mir()
    
    def _wait_for_movement_completion(self, timeout=120):
        """Wait for MiR movement to complete"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            # Check if mission queue is empty (movement complete)
            queue = self.mir_api.get_mission_queue()
            if not queue:
                rospy.loginfo("Movement completed")
                return True
                
            rospy.sleep(0.5)
        
        rospy.logwarn("Movement completion timeout")
        return False
    
    def _monitor_robots(self):
        """Monitor robot states and positions"""
        rate = rospy.Rate(2)  # 2 Hz monitoring
        
        while self.monitoring_active and not rospy.is_shutdown():
            try:
                # Get MiR status
                mir_status = self.mir_api._get_robot_status()
                if mir_status:
                    position = mir_status.get("position", {})
                    self.current_mir_position = {
                        "x": position.get("x", 0),
                        "y": position.get("y", 0),
                        "orientation": position.get("orientation", 0)
                    }
                    
                    # Check if we're at a collaboration point
                    if self.collaboration_active:
                        self._check_collaboration_positions()
                
                # Publish status
                status_msg = "paused" if self.mir_paused else "active"
                self.mir_status_pub.publish(status_msg)
                
            except Exception as e:
                rospy.logwarn(f"Monitoring error: {e}")
            
            rate.sleep()
    
    def _check_collaboration_positions(self):
        """Check if MiR has reached any collaboration positions"""
        # This can be enhanced to automatically pause at specific positions
        pass
    
    def emergency_stop(self):
        """Emergency stop both robots"""
        rospy.logwarn("EMERGENCY STOP ACTIVATED")
        
        # Stop MiR
        self.mir_api.stop_robot()
        
        # Publish emergency stop
        emergency_msg = String()
        emergency_msg.data = "emergency_stop"
        self.mir_status_pub.publish(emergency_msg.data)
        
        # Stop collaboration
        self.stop_collaboration_mode()
    
    def shutdown(self):
        """Graceful shutdown"""
        rospy.loginfo("Shutting down collaborative controller")
        
        self.monitoring_active = False
        if self.monitor_thread.is_alive():
            self.monitor_thread.join()
        
        # Ensure robots are not left in paused state
        self.resume_mir()
        
        # Close web driver
        if hasattr(self.web_driver, 'driver'):
            self.web_driver.driver.quit()


class CollaborativeAssemblyNode:
    """
    ROS node for collaborative assembly operations
    
    Integrates with your existing UR robot control and MiR navigation
    """
    
    def __init__(self):
        self.controller = CollaborativeRobotController()
        
        # Service for executing collaborative missions
        rospy.Service('/collaborative_assembly/execute_mission', 
                     String, self.execute_mission_service)
        
        rospy.loginfo("Collaborative Assembly Node ready")
    
    def execute_mission_service(self, req):
        """Service to execute collaborative missions"""
        try:
            # Parse mission from request
            mission_data = json.loads(req.data)
            self.controller.execute_collaborative_mission(mission_data)
            return "Mission completed successfully"
        except Exception as e:
            rospy.logerr(f"Mission execution failed: {e}")
            return f"Mission failed: {str(e)}"
    
    def run(self):
        """Run the node"""
        try:
            rospy.spin()
        except KeyboardInterrupt:
            rospy.loginfo("Shutting down")
        finally:
            self.controller.shutdown()


# Example mission configuration
EXAMPLE_COLLABORATIVE_MISSION = [
    {
        "type": "move",
        "params": {"x": 1.0, "y": 0.0, "orientation": 0},
        "collaborate_at_end": True,
        "description": "Move to assembly station 1"
    },
    {
        "type": "move", 
        "params": {"x": 0.5, "y": 0.5, "orientation": 90},
        "collaborate_at_end": True,
        "description": "Move to assembly station 2"
    },
    {
        "type": "move",
        "params": {"x": 0.0, "y": 0.0, "orientation": 0},
        "collaborate_at_end": False,
        "description": "Return to home position"
    }
]


if __name__ == "__main__":
    try:
        # For testing the controller directly
        controller = CollaborativeRobotController()
        
        # Example: Execute a collaborative mission
        controller.execute_collaborative_mission(EXAMPLE_COLLABORATIVE_MISSION)
        
        # Keep running
        rospy.spin()
        
    except rospy.ROSInterruptException:
        pass
    finally:
        if 'controller' in locals():
            controller.shutdown()
