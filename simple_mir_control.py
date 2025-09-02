#!/usr/bin/env python3

"""
Simple MiR100 Control for Collaborative Operations

This provides exactly what you need: pause/resume control for your MiR100
to coordinate with UR robot operations.
"""

import requests
import time
from typing import Dict, Optional

class SimpleMiRControl:
    """
    Simple MiR100 control class for collaborative operations
    
    Provides basic pause/resume functionality for coordinating with UR robot
    """
    
    def __init__(self, robot_ip: str = "mir.com", username: str = "Distributor", password: str = "distributor"):
        self.base_url = f"http://{robot_ip}/api/v2.0.0"
        self.session = requests.Session()
        self.session.auth = (username, password)
        
        # Test connection
        self.robot_info = self._get_status()
        if self.robot_info:
            print(f"✓ Connected to MiR: {self.robot_info.get('robot_name', 'Unknown')}")
        else:
            print("❌ Failed to connect to MiR")
    
    def _get_status(self) -> Optional[Dict]:
        """Get robot status"""
        try:
            response = self.session.get(f"{self.base_url}/status")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error getting status: {e}")
            return None
    
    def pause(self) -> bool:
        """Pause the MiR robot"""
        try:
            response = self.session.put(f"{self.base_url}/status", json={"state_id": 4})
            response.raise_for_status()
            print("✓ MiR paused")
            return True
        except Exception as e:
            print(f"❌ Failed to pause: {e}")
            return False
    
    def resume(self) -> bool:
        """Resume the MiR robot"""
        try:
            response = self.session.put(f"{self.base_url}/status", json={"state_id": 3})
            response.raise_for_status()
            print("✓ MiR resumed")
            return True
        except Exception as e:
            print(f"❌ Failed to resume: {e}")
            return False
    
    def get_position(self) -> Dict:
        """Get current position"""
        status = self._get_status()
        if status:
            pos = status.get("position", {})
            return {
                "x": pos.get("x", 0.0),
                "y": pos.get("y", 0.0),
                "orientation": pos.get("orientation", 0.0)
            }
        return {"x": 0.0, "y": 0.0, "orientation": 0.0}
    
    def get_battery(self) -> float:
        """Get battery percentage"""
        status = self._get_status()
        return status.get("battery_percentage", 0.0) if status else 0.0
    
    def is_ready(self) -> bool:
        """Check if robot is ready"""
        status = self._get_status()
        return status.get("state_id") == 3 if status else False
    
    def is_paused(self) -> bool:
        """Check if robot is paused"""
        status = self._get_status()
        return status.get("state_id") == 4 if status else False
    
    def status_summary(self):
        """Print current status summary"""
        status = self._get_status()
        if status:
            pos = self.get_position()
            print(f"Robot: {status.get('robot_name', 'Unknown')}")
            print(f"State: {status.get('state_text', 'Unknown')}")
            print(f"Battery: {self.get_battery():.1f}%")
            print(f"Position: x={pos['x']:.2f}, y={pos['y']:.2f}, θ={pos['orientation']:.1f}°")
        else:
            print("❌ Cannot get robot status")


def collaborative_workflow_example():
    """
    Example of how to use MiR control in your collaborative workflow
    """
    mir = SimpleMiRControl()  # Uses default IP "mir.com"
    
    print("\n=== Collaborative Workflow Example ===")
    
    # Step 1: Check initial status
    print("\n1. Initial Status:")
    mir.status_summary()
    
    # Step 2: Pause MiR for UR operation
    print("\n2. Pausing MiR for UR operation...")
    if mir.pause():
        print("   MiR is now paused - UR can work safely")
        
        # Simulate UR operation
        print("   UR robot performing assembly... (simulated)")
        time.sleep(3)
        print("   UR operation completed")
        
        # Step 3: Resume MiR
        print("\n3. Resuming MiR operation...")
        mir.resume()
        print("   MiR is now active again")
    
    # Step 4: Final status
    print("\n4. Final Status:")
    mir.status_summary()


if __name__ == "__main__":
    # Run the example
    collaborative_workflow_example()
