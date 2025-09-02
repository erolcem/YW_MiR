#!/usr/bin/env python3

import requests
import json
import time
from typing import Dict, List, Optional

class MiRAPIControl:
    """
    MiR100 API Control Class
    
    This class provides programmatic control over MiR100 robot using REST API
    while maintaining compatibility with web interface missions and maps.
    """
    
    def __init__(self, robot_ip: str, username: str = "Distributor", password: str = "distributor"):
        self.base_url = f"http://{robot_ip}/api/v2.0.0"
        self.session = requests.Session()
        self.session.auth = (username, password)
        
        # Test connection
        try:
            self.robot_info = self._get_robot_status()
            if self.robot_info:
                print(f"Connected to MiR100: {self.robot_info.get('robot_name', 'Unknown')}")
            else:
                print("Warning: Could not get robot info, but connection may still work")
                self.robot_info = {}
        except Exception as e:
            print(f"Warning: Initial connection test failed: {e}")
            print("Continuing anyway - some functions may not work")
            self.robot_info = {}
    
    def _get_robot_status(self) -> Optional[Dict]:
        """Get current robot status"""
        try:
            response = self.session.get(f"{self.base_url}/status")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Failed to get robot status: {e}")
            return None
    
    def get_mission_queue(self) -> List[Dict]:
        """Get current mission queue"""
        try:
            response = self.session.get(f"{self.base_url}/mission_queue")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Failed to get mission queue: {e}")
            return []
    
    def get_missions(self) -> List[Dict]:
        """Get all available missions"""
        try:
            response = self.session.get(f"{self.base_url}/missions")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Failed to get missions: {e}")
            return []
    
    def pause_robot(self) -> bool:
        """Pause the robot immediately"""
        try:
            response = self.session.put(f"{self.base_url}/status", 
                                      json={"state_id": 4})  # 4 = Pause
            response.raise_for_status()
            print("Robot paused successfully")
            return True
        except Exception as e:
            print(f"Failed to pause robot: {e}")
            return False
    
    def resume_robot(self) -> bool:
        """Resume robot operation"""
        try:
            response = self.session.put(f"{self.base_url}/status", 
                                      json={"state_id": 3})  # 3 = Ready/Resume
            response.raise_for_status()
            print("Robot resumed successfully")
            return True
        except Exception as e:
            print(f"Failed to resume robot: {e}")
            return False
    
    def stop_robot(self) -> bool:
        """Emergency stop the robot"""
        try:
            response = self.session.put(f"{self.base_url}/status", 
                                      json={"state_id": 5})  # 5 = Emergency stop
            response.raise_for_status()
            print("Robot stopped successfully")
            return True
        except Exception as e:
            print(f"Failed to stop robot: {e}")
            return False
    
    def clear_error(self) -> bool:
        """Clear robot errors"""
        try:
            response = self.session.delete(f"{self.base_url}/status")
            response.raise_for_status()
            print("Robot errors cleared")
            return True
        except Exception as e:
            print(f"Failed to clear errors: {e}")
            return False
    
    def add_mission_to_queue(self, mission_id: str, priority: int = 1) -> bool:
        """Add mission to queue by ID"""
        try:
            mission_data = {
                "mission_id": mission_id,
                "priority": priority
            }
            response = self.session.post(f"{self.base_url}/mission_queue", 
                                       json=mission_data)
            response.raise_for_status()
            print(f"Mission {mission_id} added to queue")
            return True
        except Exception as e:
            print(f"Failed to add mission to queue: {e}")
            return False
    
    def clear_mission_queue(self) -> bool:
        """Clear all missions from queue"""
        try:
            response = self.session.delete(f"{self.base_url}/mission_queue")
            response.raise_for_status()
            print("Mission queue cleared")
            return True
        except Exception as e:
            print(f"Failed to clear mission queue: {e}")
            return False
    
    def get_position(self) -> Dict:
        """Get current robot position"""
        try:
            response = self.session.get(f"{self.base_url}/status")
            response.raise_for_status()
            status = response.json()
            position = status.get("position", {})
            return {
                "x": position.get("x", 0.0),
                "y": position.get("y", 0.0),
                "orientation": position.get("orientation", 0.0)
            }
        except Exception as e:
            print(f"Failed to get position: {e}")
            return {"x": 0.0, "y": 0.0, "orientation": 0.0}
    
    def move_relative(self, x: float, y: float, orientation: float = 0) -> bool:
        """
        Move robot relative to current position
        This creates a temporary mission for relative movement
        """
        try:
            # Create relative move action
            move_action = {
                "action_type": "relative_move",
                "parameters": [
                    {"id": "x", "value": x},
                    {"id": "y", "value": y}, 
                    {"id": "orientation", "value": orientation}
                ]
            }
            
            # Create temporary mission
            mission_data = {
                "name": f"Temp_RelMove_{int(time.time())}",
                "actions": [move_action]
            }
            
            # Create mission
            response = self.session.post(f"{self.base_url}/missions", 
                                       json=mission_data)
            response.raise_for_status()
            mission_id = response.json()["guid"]
            
            # Add to queue
            self.add_mission_to_queue(mission_id)
            return True
            
        except Exception as e:
            print(f"Failed to execute relative move: {e}")
            return False
    
    def wait_for_mission_completion(self, timeout: float = 300) -> bool:
        """Wait for current mission to complete"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                queue = self.get_mission_queue()
                if not queue:  # Queue is empty
                    return True
                time.sleep(1)
            except Exception as e:
                print(f"Error checking mission completion: {e}")
                time.sleep(1)
                continue
        
        print("Mission completion timeout")
        return False
    
    def is_robot_ready(self) -> bool:
        """Check if robot is ready for new commands"""
        try:
            status = self._get_robot_status()
            if status:
                return status.get("state_id") == 3  # 3 = Ready
            return False
        except Exception as e:
            print(f"Failed to check robot ready status: {e}")
            return False
    
    def wait_until_ready(self, timeout: float = 60) -> bool:
        """Wait until robot is ready"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                if self.is_robot_ready():
                    return True
                time.sleep(0.5)
            except Exception as e:
                print(f"Error checking robot ready status: {e}")
                time.sleep(0.5)
                continue
        
        print("Robot ready timeout")
        return False


class HybridMiRControl:
    """
    Hybrid control combining API control with web interface missions
    """
    
    def __init__(self, robot_ip: str, web_control_instance=None):
        self.api_control = MiRAPIControl(robot_ip)
        self.web_control = web_control_instance
        self.robot_ip = robot_ip
    
    def pause_for_ur_operation(self) -> bool:
        """Pause MiR for UR robot operation"""
        print("Pausing MiR for UR operation...")
        return self.api_control.pause_robot()
    
    def resume_after_ur_operation(self) -> bool:
        """Resume MiR after UR operation"""
        print("Resuming MiR after UR operation...")
        return self.api_control.resume_robot()
    
    def execute_web_mission_with_control(self, mission_function, *args, **kwargs):
        """
        Execute a web-based mission but with API control for pausing/resuming
        """
        try:
            # Execute the web mission function
            mission_function(*args, **kwargs)
            
            # Wait for mission to start
            time.sleep(2)
            
            # You can add logic here to pause at specific points
            # For example, wait for robot to reach a position
            
            return True
        except Exception as e:
            print(f"Error executing hybrid mission: {e}")
            return False
    
    def collaborative_assembly_sequence(self, 
                                      ur_operation_callback=None,
                                      pause_positions: List[Dict] = None):
        """
        Execute a collaborative assembly sequence
        
        Args:
            ur_operation_callback: Function to call when MiR pauses for UR operation
            pause_positions: List of positions where MiR should pause
        """
        
        if pause_positions is None:
            pause_positions = []
        
        print("Starting collaborative assembly sequence...")
        
        for i, target_pos in enumerate(pause_positions):
            print(f"Moving to position {i+1}: {target_pos}")
            
            # Move to position using web interface precision
            if self.web_control:
                self.web_control.edit_and_run(
                    target_pos.get('x', 0), 
                    target_pos.get('y', 0), 
                    target_pos.get('orientation', 0)
                )
            
            # Wait for movement to complete
            self.api_control.wait_for_mission_completion()
            
            # Pause for UR operation
            self.pause_for_ur_operation()
            
            # Execute UR operation if callback provided
            if ur_operation_callback:
                ur_operation_callback(position_index=i)
            
            # Wait for external signal to continue (you can implement this)
            input(f"Press Enter to continue from position {i+1}...")
            
            # Resume MiR
            self.resume_after_ur_operation()
        
        print("Collaborative assembly sequence completed")


# Example usage
if __name__ == "__main__":
    # Initialize API control
    mir_api = MiRAPIControl("192.168.1.XXX")  # Replace with your MiR IP
    
    # Example: Check robot status
    print("Robot ready:", mir_api.is_robot_ready())
    
    # Example: Pause and resume
    mir_api.pause_robot()
    time.sleep(2)
    mir_api.resume_robot()
    
    # Example: Relative movement
    mir_api.move_relative(0.5, 0, 0)  # Move 0.5m forward
    mir_api.wait_for_mission_completion()
