# MiR100 Collaborative Robot Control - Complete Operation Guide

## 🎯 **WHAT YOU HAVE THAT WORKS:**
- ✅ `test_mir_api.py` - Interactive control (pause/resume/status)
- ✅ `simple_mir_control.py` - Basic collaborative workflow
- ✅ `mir_api_control.py` - Core API functions
- ✅ Your original UR code: `main_for_bridge_april_30March.py`

## 🚀 **HOW TO USE IN YOUR COLLABORATIVE PROJECT:**

### **Method 1: Quick Manual Control**
```bash
# Run interactive control anytime
/home/erolc/Projects/MIR_test1/YW_MiR/.venv/bin/python test_mir_api.py

# Commands you can use:
# pause    - Stop MiR
# resume   - Start MiR  
# position - Get location
# status   - Get full status
```

### **Method 2: Add to Your Existing UR Code**
Add this to the top of your `main_for_bridge_april_30March.py`:

```python
from simple_mir_control import SimpleMiRControl

class MoveItik(object):
    def __init__(self):
        # Your existing code...
        
        # Add this line:
        self.mir = SimpleMiRControl()
        
    # Modify your existing functions like this:
    def CC1(self):
        self.mir.pause()        # Pause MiR
        # Your existing CC1 code here
        self.mir.resume()       # Resume MiR
        
    def MC1(self):
        self.mir.pause()        # Pause MiR  
        # Your existing MC1 code here
        self.mir.resume()       # Resume MiR
```

### **Method 3: Standalone Python Script**
```python
from simple_mir_control import SimpleMiRControl

mir = SimpleMiRControl()

# Basic usage:
mir.pause()           # Stop MiR
# Do your UR work here
mir.resume()          # Start MiR

# Check status anytime:
mir.status_summary()  # Shows position, battery, state
pos = mir.get_position()  # Get x,y,angle
```

### **Complete Workflow Example:**
```python
#!/usr/bin/env python3
from simple_mir_control import SimpleMiRControl

def main():
    mir = SimpleMiRControl()
    
    print("Starting collaborative assembly...")
    
    # Station 1: Component pickup
    mir.pause()
    print("MiR paused - UR picking component")
    # Your UR pickup code here
    mir.resume()
    
    # Station 2: Assembly
    mir.pause() 
    print("MiR paused - UR assembling")
    # Your UR assembly code here
    mir.resume()
    
    print("Assembly complete!")
    mir.status_summary()

if __name__ == "__main__":
    main()
```

## 📁 **FILES YOU NEED TO KEEP:**
- `test_mir_api.py` - Interactive control
- `simple_mir_control.py` - Basic functions
- `mir_api_control.py` - Core API
- `main_for_bridge_april_30March.py` - Your UR code
- `requirements.txt` - Dependencies

## 🗑️ **FILES YOU CAN DELETE:**
All files in `backup_unnecessary_files/` folder

## 🔧 **KEY COMMANDS:**
```python
mir = SimpleMiRControl()
mir.pause()           # Stop MiR
mir.resume()          # Start MiR  
mir.get_position()    # Get x,y,angle
mir.get_battery()     # Get battery %
mir.is_paused()       # Check if paused
mir.status_summary()  # Print everything
```

## ⚠️ **SAFETY NOTES:**
- Always `mir.resume()` after `mir.pause()`
- Check `mir.get_battery()` - don't run if <20%
- Use `mir.status_summary()` to debug issues
- MiR will stay paused until you resume it

## 🏁 **THAT'S IT!** 
You now have simple, reliable pause/resume control that works with your existing UR system. The MiR will pause when you need it to, and resume when you're done. Perfect for collaborative assembly! 🤖✨

---

## Original Implementation Details (For Reference)

### 1. **Hybrid API + Web Control** (Recommended)

**Files**: `mir_api_control.py`, `enhanced_web_mir_control.py`

**Approach**:
- Use **web interface** for mission creation and precise navigation (leverages existing maps)
- Use **REST API** for real-time control (pause/resume/status monitoring)
- Combine both for optimal functionality

**Benefits**:
- ✅ Keeps all web interface mapping and precision
- ✅ Adds real-time pause/resume capability
- ✅ Non-invasive to existing setup
- ✅ Most robust solution

### 2. **Enhanced Web Control with Position Monitoring**

**File**: `enhanced_web_mir_control.py`

**Approach**:
- Enhanced Selenium automation with API monitoring
- Automatic pause detection based on position
- Thread-based monitoring for collaboration points

**Benefits**:
- ✅ Builds on existing web automation
- ✅ Adds position-based pausing
- ✅ Minimal changes to current workflow

### 3. **ROS Integration Layer**

**File**: `collaborative_control.py`

**Approach**:
- Integrates with your existing ROS-based UR control
- Provides ROS topics/services for coordination
- Unified control interface for both robots

**Benefits**:
- ✅ Full ROS integration
- ✅ Standardized robot communication
- ✅ Scalable for complex workflows

## Implementation Strategy

### Phase 1: Basic API Integration

1. **Install MiR API Control**:
   ```python
   from mir_api_control import MiRAPIControl
   
   # Initialize API control
   mir_api = MiRAPIControl("192.168.1.XXX")  # Your MiR IP
   
   # Use alongside existing web control
   # Web control for missions, API for pause/resume
   ```

2. **Modify Existing Code**:
   ```python
   # In your existing main file, add:
   from mir_api_control import MiRAPIControl
   
   class MoveItik(object):
       def __init__(self):
           # ... existing initialization ...
           self.mir_api = MiRAPIControl("192.168.1.XXX")
       
       def collaborative_operation(self):
           # Move MiR using existing web control
           self.webdriver.edit_and_run(1.0, 0.0, 0)
           
           # Wait for arrival, then pause for UR
           time.sleep(5)  # Or wait for position
           self.mir_api.pause_robot()
           
           # Execute UR operation
           self.CC1()  # Your existing UR function
           
           # Resume MiR
           self.mir_api.resume_robot()
   ```

### Phase 2: Enhanced Control

1. **Replace Web Control Class**:
   ```python
   # Instead of: from webclick_initialize import fwebdriver
   from enhanced_web_mir_control import EnhancedWebMiRControl
   
   # Initialize with enhanced features
   self.webdriver = EnhancedWebMiRControl("192.168.1.XXX")
   ```

2. **Use Position-Based Pausing**:
   ```python
   # Define collaboration points
   collaboration_points = [
       {"x": 1.0, "y": 0.0},  # Assembly station 1
       {"x": 2.0, "y": 1.0}   # Assembly station 2
   ]
   
   # Execute with automatic pausing
   self.webdriver.edit_and_run_with_pauses(
       distance_x=1.0, 
       distance_y=0.0, 
       rotation_o=0,
       pause_positions=collaboration_points
   )
   ```

### Phase 3: Full ROS Integration

1. **Add ROS Collaboration Node**:
   ```bash
   # Run the collaborative control node
   rosrun your_package collaborative_control.py
   ```

2. **Integrate with Existing UR Control**:
   ```python
   # In your UR control code, add:
   mir_status_sub = rospy.Subscriber('/mir/status', String, self.mir_status_callback)
   ur_status_pub = rospy.Publisher('/ur/status', String, queue_size=10)
   
   def execute_assembly_task(self):
       # Signal UR is busy
       ur_status_pub.publish("busy")
       
       # Execute UR task
       self.CC1()
       
       # Signal UR is ready
       ur_status_pub.publish("ready")
   ```

## Configuration

### MiR Robot Setup

1. **Network Configuration**:
   - Ensure MiR100 is accessible via network
   - Note the IP address (replace `192.168.1.XXX` in code)
   - Verify API access is enabled

2. **Web Interface Setup**:
   - Create basic missions in web interface (relative move, wait)
   - Note mission structure for automation
   - Test manual operations

3. **API Credentials**:
   - Default: username="Distributor", password="distributor"
   - Modify in code if different

### Dependencies

```bash
# Python packages
pip install requests selenium
pip install rospy geometry_msgs std_msgs  # For ROS integration

# System packages
# Chrome/Firefox webdriver for Selenium
```

## Usage Examples

### Basic Pause/Resume

```python
from mir_api_control import MiRAPIControl

mir = MiRAPIControl("192.168.1.100")

# Pause robot
mir.pause_robot()

# Check status
print("Robot ready:", mir.is_robot_ready())

# Resume robot
mir.resume_robot()
```

### Collaborative Assembly Sequence

```python
from enhanced_web_mir_control import EnhancedWebMiRControl

def ur_operation(movement_index, pause_position):
    print(f"UR operating at {pause_position}")
    # Your UR robot code here
    time.sleep(5)  # Simulate operation

mir = EnhancedWebMiRControl("192.168.1.100")

# Define mission sequence
sequence = [
    {
        "x": 1.0, "y": 0.0, "orientation": 0,
        "pause_at": [{"x": 1.0, "y": 0.0}]
    },
    {
        "x": 0.0, "y": 0.0, "orientation": 0
    }
]

# Execute with UR collaboration
mir.collaborative_mission_sequence(sequence, ur_operation)
```

### ROS-Based Coordination

```python
# Terminal 1: Start MiR control
rosrun your_package collaborative_control.py

# Terminal 2: Send collaboration commands
rostopic pub /collaboration/command std_msgs/String "start_collaboration"
rostopic pub /collaboration/command std_msgs/String "pause_mir"
rostopic pub /collaboration/command std_msgs/String "resume_mir"
```

## Advantages of This Approach

1. **Non-Destructive**: Keeps all existing web interface functionality
2. **Incremental**: Can be implemented gradually
3. **Flexible**: Multiple control methods available
4. **Robust**: API provides reliable programmatic control
5. **Scalable**: ROS integration allows complex workflows

## Troubleshooting

### Common Issues

1. **API Connection Failed**:
   - Check MiR IP address
   - Verify network connectivity
   - Ensure API is enabled on MiR

2. **Web Driver Issues**:
   - Update Chrome/Firefox drivers
   - Check element XPaths (may change with MiR software updates)
   - Increase timeout values if needed

3. **Mission Not Executing**:
   - Verify mission exists in web interface
   - Check robot state (must be in Ready state)
   - Clear any existing missions in queue

### Testing Approach

1. **Without MiR Hardware**:
   - Test API control classes with mock responses
   - Validate web automation logic
   - Test ROS message passing

2. **With MiR Hardware**:
   - Start with simple pause/resume tests
   - Test web mission execution
   - Validate position monitoring
   - Test full collaborative sequences

## Next Steps

1. **Immediate**: Implement basic API control alongside existing web automation
2. **Short-term**: Add position-based pausing for key collaboration points
3. **Long-term**: Full ROS integration with sophisticated workflow management

This solution gives you the precision of the web interface mapping while adding the real-time control needed for collaborative operations with your UR robot.
