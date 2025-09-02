#!/usr/bin/env python3

import time
import requests
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException
    SELENIUM_AVAILABLE = True
except ImportError:
    print("Warning: Selenium not installed. Web control features will not work.")
    print("Install with: pip install selenium")
    SELENIUM_AVAILABLE = False
import threading
import queue

class EnhancedWebMiRControl:
    """
    Enhanced Web MiR Control with pause/resume capabilities
    
    Combines web interface automation with API monitoring for better control
    """
    
    def __init__(self, robot_ip: str = "mir.com", username: str = "Distributor", password: str = "distributor"):
        if not SELENIUM_AVAILABLE:
            raise ImportError("Selenium is required for web control. Install with: pip install selenium")
            
        self.robot_ip = robot_ip
        self.username = username
        self.password = password
        self.driver = None
        self.wait = None
        self.api_base_url = f"http://{robot_ip}/api/v2.0.0"
        self.session = requests.Session()
        self.session.auth = (username, password)
        
        # Control state
        self.pause_requested = False
        self.pause_event = threading.Event()
        self.monitoring_thread = None
        self.is_monitoring = False
        
        self._initialize_web_driver()
        
    def _initialize_web_driver(self):
        """Initialize the web driver and login"""
        self.driver = webdriver.Chrome()
        self.wait = WebDriverWait(self.driver, 10)
        
        # Login sequence
        url = f"http://{self.robot_ip}"
        self.driver.get(url)
        
        # Login
        username_field = self.driver.find_element(By.ID, 'login_username')
        username_field.send_keys(self.username)
        
        password_field = self.driver.find_element(By.ID, 'login_password')
        password_field.send_keys(self.password)
        
        login_button = self.driver.find_element(By.ID, 'submit')
        login_button.click()
        
        time.sleep(2)
        self.driver.maximize_window()
        
        # Navigate to missions
        setup_button = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[1]/div[1]/ul/li[2]")
        setup_button.click()
        time.sleep(1)
        
        missions_button = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[1]/div[2]/div[2]/ul/li[1]/a/span")
        missions_button.click()
        time.sleep(2)
        
        print("Enhanced MiR Web Control Initialized")
    
    def _api_get_status(self):
        """Get robot status via API"""
        try:
            response = self.session.get(f"{self.api_base_url}/status")
            if response.status_code == 200:
                return response.json()
        except:
            pass
        return None
    
    def _api_pause_robot(self):
        """Pause robot via API"""
        try:
            response = self.session.put(f"{self.api_base_url}/status", 
                                      json={"state_id": 4})
            return response.status_code == 200
        except:
            return False
    
    def _api_resume_robot(self):
        """Resume robot via API"""
        try:
            response = self.session.put(f"{self.api_base_url}/status", 
                                      json={"state_id": 3})
            return response.status_code == 200
        except:
            return False
    
    def _monitor_robot_position(self, target_positions, tolerance=0.1):
        """Monitor robot position and pause when reaching targets"""
        while self.is_monitoring:
            status = self._api_get_status()
            if status:
                current_pos = status.get("position", {})
                current_x = current_pos.get("x", 0)
                current_y = current_pos.get("y", 0)
                
                # Check if robot is near any target position
                for i, target in enumerate(target_positions):
                    if (abs(current_x - target.get("x", 0)) < tolerance and 
                        abs(current_y - target.get("y", 0)) < tolerance):
                        
                        print(f"Robot reached target position {i+1}: ({current_x:.2f}, {current_y:.2f})")
                        
                        # Pause robot
                        if self._api_pause_robot():
                            print("Robot paused for UR operation")
                            self.pause_event.set()  # Signal that pause occurred
                            
                            # Remove this target from list to avoid repeated pausing
                            target_positions.remove(target)
                            break
            
            time.sleep(0.5)  # Check every 500ms
    
    def pause_robot(self):
        """Immediately pause the robot"""
        return self._api_pause_robot()
    
    def resume_robot(self):
        """Resume robot operation"""
        self.pause_event.clear()
        return self._api_resume_robot()
    
    def wait_for_pause(self, timeout=None):
        """Wait for robot to be paused (useful for synchronization)"""
        return self.pause_event.wait(timeout)
    
    def edit_and_run_with_pauses(self, distance_x, distance_y, rotation_o, pause_positions=None):
        """
        Execute movement with automatic pausing at specified positions
        
        Args:
            distance_x, distance_y, rotation_o: Movement parameters
            pause_positions: List of positions where robot should pause
                           e.g., [{"x": 1.0, "y": 0.5}, {"x": 2.0, "y": 1.0}]
        """
        
        # Start position monitoring if pause positions specified
        if pause_positions:
            self.is_monitoring = True
            self.monitoring_thread = threading.Thread(
                target=self._monitor_robot_position, 
                args=(pause_positions.copy(),)
            )
            self.monitoring_thread.start()
        
        # Execute the standard movement
        self.edit_and_run(distance_x, distance_y, rotation_o)
        
        return True
    
    def edit_and_run(self, distance_x, distance_y, rotation_o):
        """Standard movement execution (original functionality)"""
        
        # Click Edit Button of Task 1 in Missions
        edit_task1 = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/div[1]/div[5]"))
        )
        edit_task1.click()
        print("edit task 1")
        time.sleep(2)

        # Click Edit Button of Relative Move Task
        edit_relative_move = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[3]/ul/li/div/div[5]"))
        )
        edit_relative_move.click()
        print("edit relative move")
        time.sleep(2)

        # Edit X Direction
        edit_x = self.driver.find_element(By.NAME, 'missionview_missionview_settingspanel_field_x')
        edit_x.clear()
        edit_x.send_keys(str(distance_x))
        print("X edited")

        # Edit Y Direction
        edit_y = self.driver.find_element(By.NAME, 'missionview_missionview_settingspanel_field_y')
        edit_y.clear()
        edit_y.send_keys(str(distance_y))
        print("Y edited")

        # Edit Orientation
        edit_o = self.driver.find_element(By.NAME, 'missionview_missionview_settingspanel_field_orientation')
        edit_o.clear()
        edit_o.send_keys(str(rotation_o))
        print("O edited")

        # Save changes
        validate_and_close = self.driver.find_element(By.NAME, 'missionview_missionview_settingspanel_field_setbutton')
        validate_and_close.click()
        print("validate and close")
        time.sleep(2)

        # Save mission
        save = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/ul/li[2]/div")
        save.click()
        print("save")
        time.sleep(2)

        # Return to missions page
        back_mission = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/ul/li[1]/a")
        back_mission.click()
        print("Go back missions")
        time.sleep(2)

        # Execute mission
        execute_task = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/div[1]/div[3]")
        execute_task.click()
        print("Execute Move Mission")
        time.sleep(2)
    
    def edit_and_wait(self, time_min, time_sec):
        """Execute wait mission (original functionality)"""
        
        # Edit Task 2 in Mission List
        edit_task1 = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/div[2]/div[5]")
        edit_task1.click()
        print("edit task 2 in list")
        time.sleep(2)

        # Edit Wait Task
        edit_wait = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[3]/ul/li/div/div[5]")
        edit_wait.click()
        print("edit wait task")
        time.sleep(1)

        # Edit seconds
        edit_sec = self.driver.find_element(By.NAME, "missionview_missionview_settingspanel_field_time_seconds")
        edit_sec.click()
        self.driver.execute_script("arguments[0].value = '15';", edit_sec)
        print("edit wait time in seconds")

        # Edit minutes
        edit_min = self.driver.find_element(By.NAME, "missionview_missionview_settingspanel_field_time_minutes")
        edit_min.click()
        self.driver.execute_script("arguments[0].value = arguments[1];", edit_min, str(time_min))
        print("edit wait time in minutes")
        time.sleep(2)

        # Save wait
        validate_and_close_wait = self.driver.find_element(By.NAME, 'missionview_missionview_settingspanel_field_setbutton')
        validate_and_close_wait.click()
        print("validate and close")
        time.sleep(1)

        # Save mission
        save = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/ul/li[2]/div")
        save.click()
        print("save")
        time.sleep(2)

        # Return to missions page
        back_mission = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/ul/li[1]/a")
        back_mission.click()
        print("Go back missions")
        time.sleep(2)

        # Execute wait
        execute_task = self.driver.find_element(By.XPATH, "/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/div[2]/div[3]")
        execute_task.click()
        print("Execute Wait Mission")
        time.sleep(2)
    
    def collaborative_mission_sequence(self, movement_sequence, ur_callback=None):
        """
        Execute a sequence of movements with UR collaboration points
        
        Args:
            movement_sequence: List of movement dicts with 'x', 'y', 'orientation' and optional 'pause_at'
            ur_callback: Function to call when robot pauses for UR operation
        """
        
        for i, move in enumerate(movement_sequence):
            print(f"Executing movement {i+1}: {move}")
            
            # Set up pause positions if specified
            pause_positions = move.get('pause_at', [])
            
            # Execute movement
            self.edit_and_run_with_pauses(
                move['x'], 
                move['y'], 
                move.get('orientation', 0),
                pause_positions
            )
            
            # If pause positions were specified, wait for pause
            if pause_positions:
                print(f"Waiting for robot to reach pause position...")
                if self.wait_for_pause(timeout=60):  # 60 second timeout
                    print("Robot paused for UR operation")
                    
                    # Execute UR callback if provided
                    if ur_callback:
                        ur_callback(movement_index=i, pause_position=pause_positions[0])
                    
                    # Wait for external signal to continue
                    input("Press Enter to resume MiR movement...")
                    self.resume_robot()
            
            # Wait a bit before next movement
            time.sleep(2)
        
        # Stop monitoring
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
    
    def stop_monitoring(self):
        """Stop position monitoring"""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
    
    def close(self):
        """Clean up resources"""
        self.stop_monitoring()
        if self.driver:
            self.driver.quit()


# Example usage for collaborative assembly
if __name__ == "__main__":
    
    def ur_operation_callback(movement_index, pause_position):
        """Callback function for UR robot operations"""
        print(f"UR robot performing operation at position: {pause_position}")
        print(f"Movement index: {movement_index}")
        # Here you would integrate with your UR robot control
        time.sleep(5)  # Simulate UR operation
        print("UR operation completed")
    
    # Initialize enhanced control
    mir_control = EnhancedWebMiRControl("192.168.1.XXX")  # Replace with your IP
    
    # Define a collaborative mission sequence
    collaborative_sequence = [
        {
            "x": 1.0, 
            "y": 0.0, 
            "orientation": 0,
            "pause_at": [{"x": 1.0, "y": 0.0}]  # Pause when reaching this position
        },
        {
            "x": 0.5, 
            "y": 0.5, 
            "orientation": 90,
            "pause_at": [{"x": 0.5, "y": 0.5}]
        },
        {
            "x": 0.0, 
            "y": 0.0, 
            "orientation": 0  # Return to start, no pause
        }
    ]
    
    try:
        # Execute collaborative sequence
        mir_control.collaborative_mission_sequence(
            collaborative_sequence, 
            ur_callback=ur_operation_callback
        )
    finally:
        mir_control.close()
