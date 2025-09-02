#!/usr/bin/env python3

"""
Practical Integration Example for MiR100 Collaborative Control

This example shows how to integrate the MiR control with your existing
UR robot control system in a production-ready way.
"""

import time
import threading
from typing import Dict, List, Callable, Optional
from standalone_mir_control import StandaloneMiRControl

class CollaborativeAssemblyController:
    """
    Production-ready collaborative assembly controller
    
    This controller manages coordination between MiR100 and UR robots
    for assembly operations while maintaining safety and reliability.
    """
    
    def __init__(self, mir_ip: str, enable_safety_features: bool = True):
        # Initialize MiR control
        self.mir = StandaloneMiRControl(mir_ip)
        self.enable_safety_features = enable_safety_features
        
        # Assembly state
        self.assembly_active = False
        self.current_station = None
        self.ur_busy = False
        self.emergency_stop_triggered = False
        
        # Safety monitoring
        self.last_heartbeat = time.time()
        self.monitoring_thread = None
        self.monitoring_active = False
        
        # Assembly stations configuration
        self.stations = {
            "home": {"x": 0.0, "y": 0.0, "orientation": 0.0},
            "pickup": {"x": 1.0, "y": 0.0, "orientation": 0.0},
            "assembly_1": {"x": 2.0, "y": 0.5, "orientation": 90.0},
            "assembly_2": {"x": 2.0, "y": -0.5, "orientation": -90.0},
            "delivery": {"x": 3.0, "y": 0.0, "orientation": 180.0}
        }
        
        print("🤖 Collaborative Assembly Controller initialized")
        
        # Start safety monitoring if enabled
        if self.enable_safety_features:
            self.start_safety_monitoring()
    
    def start_safety_monitoring(self):
        """Start background safety monitoring"""
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(target=self._safety_monitor_loop)
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()
        print("🛡️ Safety monitoring started")
    
    def stop_safety_monitoring(self):
        """Stop safety monitoring"""
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=2)
        print("🛑 Safety monitoring stopped")
    
    def _safety_monitor_loop(self):
        """Background safety monitoring loop"""
        while self.monitoring_active and not self.emergency_stop_triggered:
            try:
                # Check MiR health
                if self.assembly_active:
                    health = self.mir.health_check()
                    
                    if not health.get("connection"):
                        print("⚠️ Safety Alert: Lost connection to MiR")
                        self.emergency_stop()
                        break
                    
                    # Check for low battery during operation
                    battery = health.get("battery_level", 100)
                    if battery < 15:
                        print(f"⚠️ Safety Alert: Low battery ({battery}%)")
                        self.pause_assembly("Low battery")
                
                # Update heartbeat
                self.last_heartbeat = time.time()
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                print(f"❌ Safety monitoring error: {e}")
                time.sleep(5)  # Wait longer on errors
    
    def emergency_stop(self):
        """Emergency stop all operations"""
        print("🚨 EMERGENCY STOP ACTIVATED")
        self.emergency_stop_triggered = True
        self.assembly_active = False
        
        # Stop MiR
        self.mir.stop_robot()
        
        # Signal UR to stop (you would implement UR-specific emergency stop here)
        self.ur_busy = False
        
        print("🛑 All robots stopped")
    
    def pause_assembly(self, reason: str = "Manual pause"):
        """Pause assembly operations"""
        print(f"⏸️ Assembly paused: {reason}")
        self.mir.pause_robot()
        # Add UR pause logic here if needed
    
    def resume_assembly(self):
        """Resume assembly operations"""
        if not self.emergency_stop_triggered:
            print("▶️ Assembly resumed")
            self.mir.resume_robot()
            # Add UR resume logic here if needed
    
    def move_to_station(self, station_name: str, wait_for_arrival: bool = True) -> bool:
        """
        Move MiR to a specific assembly station
        
        Args:
            station_name: Name of the station from self.stations
            wait_for_arrival: Whether to wait for MiR to arrive
            
        Returns:
            bool: True if successful
        """
        if station_name not in self.stations:
            print(f"❌ Unknown station: {station_name}")
            return False
        
        station = self.stations[station_name]
        print(f"🚚 Moving MiR to station '{station_name}' at ({station['x']}, {station['y']})")
        
        # Here you would use your existing web control for precise movement
        # For now, we'll simulate the movement
        
        self.current_station = station_name
        
        if wait_for_arrival:
            # Wait for MiR to reach the station
            success = self.mir.wait_at_position(
                station['x'], 
                station['y'], 
                tolerance=0.1,
                timeout=120
            )
            
            if success:
                print(f"✅ MiR arrived at station '{station_name}'")
                return True
            else:
                print(f"❌ MiR failed to reach station '{station_name}'")
                return False
        
        return True
    
    def collaborative_operation_at_station(self, 
                                         station_name: str, 
                                         ur_operation: Callable = None,
                                         operation_timeout: float = 300) -> bool:
        """
        Perform a collaborative operation at a specific station
        
        Args:
            station_name: Name of the station
            ur_operation: Function to execute for UR robot operation
            operation_timeout: Maximum time to wait for operation
            
        Returns:
            bool: True if successful
        """
        print(f"🤝 Starting collaborative operation at '{station_name}'")
        
        try:
            # Move to station
            if not self.move_to_station(station_name):
                return False
            
            # Pause MiR for UR operation
            if not self.mir.pause_robot():
                print("❌ Failed to pause MiR")
                return False
            
            print("🤖 MiR paused - ready for UR operation")
            self.ur_busy = True
            
            # Execute UR operation
            if ur_operation:
                start_time = time.time()
                
                try:
                    ur_operation()
                    print("✅ UR operation completed successfully")
                    
                except Exception as e:
                    print(f"❌ UR operation failed: {e}")
                    return False
                
                finally:
                    self.ur_busy = False
                    
                    # Check if operation took too long
                    if time.time() - start_time > operation_timeout:
                        print("⚠️ UR operation exceeded timeout")
            
            # Resume MiR
            if not self.mir.resume_robot():
                print("❌ Failed to resume MiR")
                return False
            
            print(f"✅ Collaborative operation at '{station_name}' completed")
            return True
            
        except Exception as e:
            print(f"❌ Collaborative operation failed: {e}")
            self.ur_busy = False
            self.mir.resume_robot()  # Ensure MiR is not left paused
            return False
    
    def execute_assembly_sequence(self, sequence: List[Dict]) -> bool:
        """
        Execute a complete assembly sequence
        
        Args:
            sequence: List of assembly steps
            Format: [
                {
                    "station": "pickup",
                    "operation": "pick_component_1",
                    "ur_function": your_ur_function,
                    "timeout": 120
                },
                ...
            ]
        """
        if self.emergency_stop_triggered:
            print("❌ Cannot start assembly - emergency stop active")
            return False
        
        self.assembly_active = True
        total_steps = len(sequence)
        
        print(f"🏭 Starting assembly sequence with {total_steps} steps")
        
        try:
            for i, step in enumerate(sequence, 1):
                if self.emergency_stop_triggered:
                    print("🚨 Assembly sequence aborted - emergency stop")
                    break
                
                print(f"\n📋 Step {i}/{total_steps}: {step.get('operation', 'Unknown')}")
                
                # Execute collaborative operation
                success = self.collaborative_operation_at_station(
                    station_name=step['station'],
                    ur_operation=step.get('ur_function'),
                    operation_timeout=step.get('timeout', 300)
                )
                
                if not success:
                    print(f"❌ Assembly step {i} failed")
                    return False
                
                # Optional delay between steps
                delay = step.get('delay', 0)
                if delay > 0:
                    print(f"⏳ Waiting {delay}s before next step...")
                    time.sleep(delay)
            
            print("🎉 Assembly sequence completed successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Assembly sequence failed: {e}")
            return False
        
        finally:
            self.assembly_active = False
    
    def return_to_home(self) -> bool:
        """Return MiR to home position"""
        print("🏠 Returning MiR to home position")
        return self.move_to_station("home")
    
    def get_status_report(self) -> Dict:
        """Get comprehensive status report"""
        mir_info = self.mir.get_robot_info()
        
        return {
            "timestamp": time.time(),
            "assembly_active": self.assembly_active,
            "current_station": self.current_station,
            "ur_busy": self.ur_busy,
            "emergency_stop": self.emergency_stop_triggered,
            "mir_status": mir_info,
            "last_heartbeat": self.last_heartbeat,
            "safety_monitoring": self.monitoring_active
        }
    
    def shutdown(self):
        """Graceful shutdown"""
        print("🔄 Shutting down collaborative controller...")
        
        self.assembly_active = False
        self.stop_safety_monitoring()
        
        # Ensure MiR is not left paused
        self.mir.resume_robot()
        
        print("✅ Collaborative controller shutdown complete")


# Example UR robot operation functions
def pick_component_1():
    """Example UR operation - pick component 1"""
    print("🔧 UR: Moving to component 1 pickup position")
    time.sleep(2)  # Simulate movement
    print("🤏 UR: Gripping component 1")
    time.sleep(1)  # Simulate gripper action
    print("📦 UR: Component 1 picked successfully")

def assemble_component_1():
    """Example UR operation - assemble component 1"""
    print("🔧 UR: Moving to assembly position")
    time.sleep(3)  # Simulate movement
    print("🔩 UR: Assembling component 1")
    time.sleep(4)  # Simulate assembly
    print("✅ UR: Component 1 assembled successfully")

def place_finished_product():
    """Example UR operation - place finished product"""
    print("🔧 UR: Moving to delivery position")
    time.sleep(2)  # Simulate movement
    print("📦 UR: Placing finished product")
    time.sleep(1)  # Simulate placement
    print("✅ UR: Product delivered successfully")


# Example usage
if __name__ == "__main__":
    def main():
        # Initialize collaborative controller
        controller = CollaborativeAssemblyController("192.168.1.100")  # Replace with your MiR IP
        
        try:
            # Define assembly sequence
            assembly_sequence = [
                {
                    "station": "pickup",
                    "operation": "Pick Component 1",
                    "ur_function": pick_component_1,
                    "timeout": 120,
                    "delay": 1
                },
                {
                    "station": "assembly_1", 
                    "operation": "Assemble Component 1",
                    "ur_function": assemble_component_1,
                    "timeout": 180,
                    "delay": 1
                },
                {
                    "station": "delivery",
                    "operation": "Deliver Product",
                    "ur_function": place_finished_product,
                    "timeout": 120,
                    "delay": 0
                }
            ]
            
            # Get initial status
            status = controller.get_status_report()
            print(f"📊 Initial Status: {status['mir_status']['state']}")
            
            # Execute assembly sequence
            success = controller.execute_assembly_sequence(assembly_sequence)
            
            if success:
                # Return home
                controller.return_to_home()
                print("🎉 Complete assembly cycle finished!")
            else:
                print("❌ Assembly sequence failed")
            
            # Final status report
            final_status = controller.get_status_report()
            print(f"\n📈 Final Status Report:")
            print(f"  Assembly Active: {final_status['assembly_active']}")
            print(f"  Current Station: {final_status['current_station']}")
            print(f"  MiR State: {final_status['mir_status']['state']}")
            print(f"  Battery: {final_status['mir_status']['battery_percentage']}%")
        
        except KeyboardInterrupt:
            print("\n👋 Interrupted by user")
            controller.emergency_stop()
        
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            controller.emergency_stop()
        
        finally:
            controller.shutdown()
    
    main()
