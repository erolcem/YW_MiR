#!/usr/bin/env python3

"""
Standalone MiR API Control - No external dependencies required
This version focuses purely on REST API control without web automation
"""

import requests
import json
import time
from typing import Dict, List, Optional, Union

class StandaloneMiRControl:
    """
    Standalone MiR100 API Control Class
    
    This class provides programmatic control over MiR100 robot using REST API only.
    No external dependencies beyond standard library and requests.
    """
    
    def __init__(self, robot_ip: str, username: str = "Distributor", password: str = "distributor"):
        self.base_url = f"http://{robot_ip}/api/v2.0.0"
        self.robot_ip = robot_ip
        self.session = requests.Session()
        self.session.auth = (username, password)
        
        # Set timeouts for all requests
        self.session.timeout = (5, 30)  # (connection_timeout, read_timeout)
        
        # Test connection and get robot info
        try:
            self.robot_info = self._get_robot_status()
            if self.robot_info:
                print(f"✓ Connected to MiR100: {self.robot_info.get('robot_name', 'Unknown')}")
                print(f"✓ Robot state: {self.robot_info.get('state_text', 'Unknown')}")
            else:
                print("⚠ Warning: Could not get robot info, but connection may still work")
                self.robot_info = {}
        except Exception as e:
            print(f"⚠ Warning: Initial connection test failed: {e}")
            print("Continuing anyway - some functions may not work")
            self.robot_info = {}
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Optional[Union[Dict, List]]:
        """Make a safe HTTP request with error handling"""
        try:
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            
            # Return JSON if response has content
            if response.content:
                return response.json()
            return {}
            
        except requests.exceptions.ConnectionError:
            print(f"❌ Connection error: Could not connect to MiR at {self.robot_ip}")
            return None
        except requests.exceptions.Timeout:
            print(f"❌ Timeout error: MiR at {self.robot_ip} did not respond in time")
            return None
        except requests.exceptions.HTTPError as e:
            print(f"❌ HTTP error: {e}")
            return None
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return None
    
    def _get_robot_status(self) -> Optional[Dict]:
        """Get current robot status"""
        return self._make_request("GET", "/status")
    
    def get_robot_info(self) -> Dict:
        """Get comprehensive robot information"""
        status = self._get_robot_status()
        if not status:
            return {"error": "Could not get robot status"}
        
        position = status.get("position", {})
        
        return {
            "robot_name": status.get("robot_name", "Unknown"),
            "state": status.get("state_text", "Unknown"),
            "state_id": status.get("state_id", 0),
            "battery_percentage": status.get("battery_percentage", 0),
            "position": {
                "x": position.get("x", 0.0),
                "y": position.get("y", 0.0),
                "orientation": position.get("orientation", 0.0)
            },
            "mission_text": status.get("mission_text", ""),
            "velocity": status.get("velocity", {}),
            "uptime": status.get("uptime", 0)
        }
    
    def get_missions(self) -> List[Dict]:
        """Get all available missions"""
        missions = self._make_request("GET", "/missions")
        return missions if missions is not None else []
    
    def get_mission_queue(self) -> List[Dict]:
        """Get current mission queue"""
        queue = self._make_request("GET", "/mission_queue")
        return queue if queue is not None else []
    
    def pause_robot(self) -> bool:
        """Pause the robot immediately"""
        result = self._make_request("PUT", "/status", json={"state_id": 4})
        if result is not None:
            print("✓ Robot paused successfully")
            return True
        print("❌ Failed to pause robot")
        return False
    
    def resume_robot(self) -> bool:
        """Resume robot operation"""
        result = self._make_request("PUT", "/status", json={"state_id": 3})
        if result is not None:
            print("✓ Robot resumed successfully")
            return True
        print("❌ Failed to resume robot")
        return False
    
    def stop_robot(self) -> bool:
        """Emergency stop the robot"""
        result = self._make_request("PUT", "/status", json={"state_id": 5})
        if result is not None:
            print("✓ Robot stopped successfully")
            return True
        print("❌ Failed to stop robot")
        return False
    
    def clear_error(self) -> bool:
        """Clear robot errors"""
        result = self._make_request("DELETE", "/status")
        if result is not None:
            print("✓ Robot errors cleared")
            return True
        print("❌ Failed to clear errors")
        return False
    
    def is_robot_ready(self) -> bool:
        """Check if robot is ready for new commands"""
        status = self._get_robot_status()
        if status:
            state_id = status.get("state_id", 0)
            return state_id == 3  # 3 = Ready
        return False
    
    def is_robot_paused(self) -> bool:
        """Check if robot is currently paused"""
        status = self._get_robot_status()
        if status:
            state_id = status.get("state_id", 0)
            return state_id == 4  # 4 = Paused
        return False
    
    def get_position(self) -> Dict:
        """Get current robot position"""
        status = self._get_robot_status()
        if status:
            position = status.get("position", {})
            return {
                "x": position.get("x", 0.0),
                "y": position.get("y", 0.0),
                "orientation": position.get("orientation", 0.0)
            }
        return {"x": 0.0, "y": 0.0, "orientation": 0.0}
    
    def add_mission_to_queue(self, mission_id: str, priority: int = 1) -> bool:
        """Add mission to queue by ID"""
        mission_data = {
            "mission_id": mission_id,
            "priority": priority
        }
        result = self._make_request("POST", "/mission_queue", json=mission_data)
        if result is not None:
            print(f"✓ Mission {mission_id} added to queue")
            return True
        print(f"❌ Failed to add mission {mission_id} to queue")
        return False
    
    def clear_mission_queue(self) -> bool:
        """Clear all missions from queue"""
        result = self._make_request("DELETE", "/mission_queue")
        if result is not None:
            print("✓ Mission queue cleared")
            return True
        print("❌ Failed to clear mission queue")
        return False
    
    def wait_for_mission_completion(self, timeout: float = 300) -> bool:
        """Wait for current mission to complete"""
        start_time = time.time()
        print("⏳ Waiting for mission completion...")
        
        while time.time() - start_time < timeout:
            queue = self.get_mission_queue()
            if not queue:  # Queue is empty
                print("✓ Mission completed")
                return True
            time.sleep(1)
        
        print("❌ Mission completion timeout")
        return False
    
    def wait_until_ready(self, timeout: float = 60) -> bool:
        """Wait until robot is ready"""
        start_time = time.time()
        print("⏳ Waiting for robot to be ready...")
        
        while time.time() - start_time < timeout:
            if self.is_robot_ready():
                print("✓ Robot is ready")
                return True
            time.sleep(0.5)
        
        print("❌ Robot ready timeout")
        return False
    
    def wait_at_position(self, target_x: float, target_y: float, tolerance: float = 0.1, timeout: float = 120) -> bool:
        """Wait until robot reaches a specific position"""
        start_time = time.time()
        print(f"⏳ Waiting for robot to reach position ({target_x}, {target_y})")
        
        while time.time() - start_time < timeout:
            position = self.get_position()
            current_x = position.get("x", 0.0)
            current_y = position.get("y", 0.0)
            
            distance = ((current_x - target_x) ** 2 + (current_y - target_y) ** 2) ** 0.5
            
            if distance <= tolerance:
                print(f"✓ Robot reached target position (distance: {distance:.3f}m)")
                return True
            
            time.sleep(0.5)
        
        print("❌ Position timeout")
        return False
    
    def collaborative_pause_at_position(self, target_x: float, target_y: float, tolerance: float = 0.1, ur_callback=None):
        """
        Wait for robot to reach position, then pause for UR operation
        
        Args:
            target_x, target_y: Target position coordinates
            tolerance: Position tolerance in meters
            ur_callback: Function to call when paused (for UR operations)
        """
        print(f"🤝 Starting collaborative operation at position ({target_x}, {target_y})")
        
        # Wait for robot to reach position
        if self.wait_at_position(target_x, target_y, tolerance):
            # Pause robot for UR operation
            if self.pause_robot():
                print("🤖 MiR paused - ready for UR operation")
                
                # Execute UR callback if provided
                if ur_callback:
                    try:
                        ur_callback()
                    except Exception as e:
                        print(f"❌ UR operation failed: {e}")
                
                # Wait for manual resume signal
                input("Press Enter to resume MiR operation...")
                self.resume_robot()
                
                return True
        
        return False
    
    def get_system_info(self) -> Dict:
        """Get comprehensive system information"""
        # Get various system endpoints
        info = {}
        
        # Basic status
        status = self._get_robot_status()
        if status:
            info["status"] = status
        
        # Missions
        missions = self.get_missions()
        info["missions_count"] = len(missions)
        info["missions"] = missions[:5]  # First 5 missions
        
        # Queue
        queue = self.get_mission_queue()
        info["queue_count"] = len(queue)
        info["queue"] = queue
        
        return info
    
    def health_check(self) -> Dict:
        """Perform a comprehensive health check"""
        print("🔍 Performing MiR health check...")
        
        health = {
            "timestamp": time.time(),
            "connection": False,
            "robot_ready": False,
            "battery_ok": False,
            "api_responsive": False,
            "errors": []
        }
        
        try:
            # Test connection
            status = self._get_robot_status()
            if status:
                health["connection"] = True
                health["api_responsive"] = True
                
                # Check robot state
                health["robot_ready"] = self.is_robot_ready()
                
                # Check battery
                battery = status.get("battery_percentage", 0)
                health["battery_level"] = battery
                health["battery_ok"] = battery > 20  # Consider >20% as OK
                
                # Overall health
                health["overall_healthy"] = (
                    health["connection"] and 
                    health["api_responsive"] and
                    health["battery_ok"]
                )
                
                print(f"✓ Health check completed")
                print(f"  Connection: {'✓' if health['connection'] else '❌'}")
                print(f"  Robot Ready: {'✓' if health['robot_ready'] else '❌'}")
                print(f"  Battery: {battery}% {'✓' if health['battery_ok'] else '❌'}")
                
            else:
                health["errors"].append("Could not get robot status")
                
        except Exception as e:
            health["errors"].append(str(e))
            print(f"❌ Health check failed: {e}")
        
        return health


# Example usage and testing
if __name__ == "__main__":
    def example_ur_operation():
        """Example UR robot operation"""
        print("🔧 UR robot performing assembly operation...")
        time.sleep(3)  # Simulate UR work
        print("✓ UR assembly operation completed")
    
    # Test the standalone control
    try:
        robot_ip = "192.168.1.100"  # Replace with your MiR IP
        mir = StandaloneMiRControl(robot_ip)
        
        # Health check
        health = mir.health_check()
        
        if health.get("connection"):
            # Get robot info
            info = mir.get_robot_info()
            print(f"\n📊 Robot Info:")
            for key, value in info.items():
                print(f"  {key}: {value}")
            
            # Example collaborative operation
            print(f"\n🤝 Testing collaborative operation...")
            
            # Wait at current position and pause for UR (for testing)
            current_pos = mir.get_position()
            mir.collaborative_pause_at_position(
                current_pos["x"], 
                current_pos["y"], 
                tolerance=0.5,
                ur_callback=example_ur_operation
            )
        
        else:
            print("❌ Could not connect to MiR robot")
    
    except KeyboardInterrupt:
        print("\n👋 Interrupted by user")
    except Exception as e:
        print(f"❌ Error: {e}")
