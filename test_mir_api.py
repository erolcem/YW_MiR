#!/usr/bin/env python3

"""
Test script for MiR100 API connectivity and basic functions
Run this to verify your MiR100 is accessible and API is working
"""

import sys
import time
from mir_api_control import MiRAPIControl

def test_mir_connection(robot_ip):
    """Test basic MiR API connectivity"""
    print(f"Testing MiR100 connection to {robot_ip}...")
    
    try:
        # Initialize API control
        mir = MiRAPIControl(robot_ip)
        print("✓ Successfully connected to MiR100")
        
        # Test getting robot status
        status = mir._get_robot_status()
        if status:
            print(f"✓ Robot name: {status.get('robot_name', 'Unknown')}")
            print(f"✓ Robot state: {status.get('state_text', 'Unknown')}")
            print(f"✓ Battery level: {status.get('battery_percentage', 'Unknown')}%")
            
            position = status.get('position', {})
            print(f"✓ Position: x={position.get('x', 0):.2f}, y={position.get('y', 0):.2f}, θ={position.get('orientation', 0):.1f}°")
        else:
            print("✗ Failed to get robot status")
            return False
        
        # Test getting missions
        missions = mir.get_missions()
        print(f"✓ Found {len(missions)} missions available")
        
        # Test getting mission queue
        queue = mir.get_mission_queue()
        print(f"✓ Mission queue has {len(queue)} items")
        
        return True
        
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False

def test_pause_resume(robot_ip):
    """Test pause and resume functionality"""
    print("\nTesting pause/resume functionality...")
    
    try:
        mir = MiRAPIControl(robot_ip)
        
        # Get initial state
        initial_status = mir._get_robot_status()
        if initial_status:
            initial_state = initial_status.get('state_text', 'Unknown')
            print(f"Initial state: {initial_state}")
        else:
            print("Warning: Could not get initial robot state")
            return False
        
        # Test pause
        print("Testing pause...")
        if mir.pause_robot():
            print("✓ Pause command sent successfully")
            time.sleep(2)
            
            # Check if paused
            status = mir._get_robot_status()
            if status:
                current_state = status.get('state_text', 'Unknown')
                print(f"State after pause: {current_state}")
            else:
                print("Warning: Could not verify pause state")
        else:
            print("✗ Failed to pause robot")
            return False
        
        # Test resume
        print("Testing resume...")
        if mir.resume_robot():
            print("✓ Resume command sent successfully")
            time.sleep(2)
            
            # Check if resumed
            status = mir._get_robot_status()
            if status:
                current_state = status.get('state_text', 'Unknown')
                print(f"State after resume: {current_state}")
            else:
                print("Warning: Could not verify resume state")
        else:
            print("✗ Failed to resume robot")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Pause/resume test failed: {e}")
        return False

def test_mission_operations(robot_ip):
    """Test mission-related operations"""
    print("\nTesting mission operations...")
    
    try:
        mir = MiRAPIControl(robot_ip)
        
        # List available missions
        missions = mir.get_missions()
        if missions:
            print(f"✓ Available missions:")
            for i, mission in enumerate(missions[:5]):  # Show first 5
                print(f"  {i+1}. {mission.get('name', 'Unnamed')} (ID: {mission.get('guid', 'Unknown')})")
        
        # Check mission queue
        queue = mir.get_mission_queue()
        print(f"✓ Current queue size: {len(queue)}")
        
        # Test clearing queue (safe operation)
        if mir.clear_mission_queue():
            print("✓ Successfully cleared mission queue")
        else:
            print("✗ Failed to clear mission queue")
        
        return True
        
    except Exception as e:
        print(f"✗ Mission operations test failed: {e}")
        return False

def interactive_test(robot_ip):
    """Interactive test for manual control"""
    print("\n=== Interactive Test Mode ===")
    print("This allows you to manually test MiR control commands")
    print("Type 'help' for available commands, 'quit' to exit")
    
    try:
        mir = MiRAPIControl(robot_ip)
        
        while True:
            command = input("\nMiR> ").strip().lower()
            
            if command == 'quit' or command == 'exit':
                break
            elif command == 'help':
                print("""
Available commands:
  status     - Show robot status
  pause      - Pause the robot
  resume     - Resume the robot
  position   - Show current position
  missions   - List available missions
  queue      - Show mission queue
  clear      - Clear mission queue
  help       - Show this help
  quit       - Exit interactive mode
                """)
            elif command == 'status':
                status = mir._get_robot_status()
                print(f"State: {status.get('state_text', 'Unknown')}")
                print(f"Battery: {status.get('battery_percentage', 'Unknown')}%")
            elif command == 'pause':
                if mir.pause_robot():
                    print("Robot paused")
                else:
                    print("Failed to pause robot")
            elif command == 'resume':
                if mir.resume_robot():
                    print("Robot resumed")
                else:
                    print("Failed to resume robot")
            elif command == 'position':
                pos = mir.get_position()
                print(f"Position: x={pos['x']:.2f}, y={pos['y']:.2f}, θ={pos['orientation']:.1f}°")
            elif command == 'missions':
                missions = mir.get_missions()
                print(f"Found {len(missions)} missions:")
                for i, mission in enumerate(missions[:10]):
                    print(f"  {i+1}. {mission.get('name', 'Unnamed')}")
            elif command == 'queue':
                queue = mir.get_mission_queue()
                print(f"Queue has {len(queue)} items")
            elif command == 'clear':
                if mir.clear_mission_queue():
                    print("Queue cleared")
                else:
                    print("Failed to clear queue")
            else:
                print(f"Unknown command: {command}")
                print("Type 'help' for available commands")
    
    except KeyboardInterrupt:
        print("\nExiting interactive mode...")
    except Exception as e:
        print(f"Interactive test error: {e}")

def main():
    """Main test function"""
    print("MiR100 API Control Test Suite")
    print("=" * 40)
    
    # Get robot IP
    if len(sys.argv) > 1:
        robot_ip = sys.argv[1]
    else:
        robot_ip = input("Enter MiR100 IP address (or press Enter for 'mir.com'): ").strip()
        if not robot_ip:
            robot_ip = "mir.com"
    
    print(f"Using MiR100 IP: {robot_ip}")
    
    # Run tests
    tests_passed = 0
    total_tests = 3
    
    print("\n1. Testing basic connection...")
    if test_mir_connection(robot_ip):
        tests_passed += 1
    
    print("\n2. Testing pause/resume...")
    if test_pause_resume(robot_ip):
        tests_passed += 1
    
    print("\n3. Testing mission operations...")
    if test_mission_operations(robot_ip):
        tests_passed += 1
    
    # Summary
    print(f"\n=== Test Summary ===")
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("✓ All tests passed! MiR100 API control is working correctly.")
        
        # Offer interactive mode
        if input("\nWould you like to enter interactive test mode? (y/n): ").lower().startswith('y'):
            interactive_test(robot_ip)
    else:
        print("✗ Some tests failed. Check your MiR100 network connection and API settings.")

if __name__ == "__main__":
    main()
