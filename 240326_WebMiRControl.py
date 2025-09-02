#!/usr/bin/env python3

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

class WebMirControl():
    
    def __init__(self):

        self.driver = webdriver.Chrome()

        # URL of website

        url = "http://mir.com"

        # Opening the website
        self.driver.get(url)

        # Input Username
        username_field = self.driver.find_element(By.ID, 'login_username')
        username_field.send_keys('Distributor')
        print("username")

        # Input Password
        password_field = self.driver.find_element(By.ID,'login_password')
        password_field.send_keys('distributor')
        print("password")

        # Click Login
        login_button = self.driver.find_element(By.ID, 'submit')
        login_button.click()
        print("login")

        time.sleep(1)

        # Maximize Window
        self.driver.maximize_window()
        print("maximize window")

        # Click Setup
        setup_button = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[1]/div[1]/ul/li[2]")
        setup_button.click()
        print("click setup")

        time.sleep(1)

        # Click Missions
        missions_button = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[1]/div[2]/div[2]/ul/li[1]/a/span")
        missions_button.click()
        print("click missions")

        time.sleep(1)

        print("MiR Relative Move Initialized")

        time.sleep(2)

    def edit_and_run(self, distance_x, distance_y,rotation_o):

        ############# Enter Relative Move #############

        # Click Edit Button of Task 1 in Missions

        edit_task1 = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/div[1]/div[5]")
        edit_task1.click()
        print("edit task 1")

        time.sleep(2)

        # Click Edit Button of Relative Move Task
        
        edit_relative_move = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[3]/ul/li/div/div[5]")
        edit_relative_move.click()
        print("edit relative move")

        time.sleep(2)

        ############# Edit Relative Move #############

        # Edit Move in X Direction (Positive Direction of MiR)
        edit_x = self.driver.find_element(By.NAME,'''missionview_missionview_settingspanel_field_x''')
        edit_x.clear()
        distance_x = str(distance_x)
        edit_x.send_keys(distance_x)

        print("X edited")

        # Edit Move in Y
        edit_y = self.driver.find_element(By.NAME,'''missionview_missionview_settingspanel_field_y''')
        edit_y.clear()
        distance_y = str(distance_y)
        edit_y.send_keys(distance_y)

        print("Y edited")

        # Edit Move in Orientation
        edit_o = self.driver.find_element(By.NAME,'''missionview_missionview_settingspanel_field_orientation''')
        edit_o.clear()
        rotation_o = str(rotation_o)
        edit_o.send_keys(rotation_o)

        print("O edited")

        ################# Save Relative Move ################

        # Click Edit Button of Task 2 in Missions
        validate_and_close = self.driver.find_element(By.NAME,'missionview_missionview_settingspanel_field_setbutton')
        validate_and_close.click()
        print("validate and close")

        time.sleep(2)

        # save
        save = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/ul/li[2]/div")
        save.click()
        print("save")

        time.sleep(2)

        # Return to missions page
        back_mission = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/ul/li[1]/a")
        back_mission.click()
        print("Go back missions")

        time.sleep(2)

        ############## RUN Relative Move #############

        execute_task = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/div[1]/div[3]")
        execute_task.click()
        print("Execute Move Mission")

        time.sleep(2)
   
    def edit_and_wait(self, time_min, time_sec):
        
        ############# Enter Wait #############
        
        # Edit Task 2 in Mission List
        edit_task1 = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/div[2]/div[5]")
        edit_task1.click()
        print("edit task 2 in list")

        time.sleep(2)

        # Edit Button of Wait Task
        
        edit_wait = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[3]/ul/li/div/div[5]")
        edit_wait.click()
        print("edit wait task")

        time.sleep(1)

        ############# Edit Wait Time #############

        # Edit Wait Time in Second
        
        edit_sec = self.driver.find_element(By.NAME,"missionview_missionview_settingspanel_field_time_seconds")
        #edit_sec.clear()
        edit_sec.click()
        # time_sec = str(time_sec)
        # use execute script here
        # self.driver.execute_script("arguments[0].value = arguments[1];", edit_sec, time_sec)
        self.driver.execute_script("arguments[0].value = '15';", edit_sec)

        print("edit wait time in seconds")
        edit_sec.click()

        edit_min = self.driver.find_element(By.NAME,"missionview_missionview_settingspanel_field_time_minutes")
        edit_min.click()
        # time_min = str(time_min)
        # use execute script here
        self.driver.execute_script("arguments[0].value = arguments[1];", edit_min, time_min)
        print("edit wait time in minutes")
        edit_min.click()
        time.sleep(2)


        ################ Save Wait ################

        # validate and close button #
        validate_and_close_wait = self.driver.find_element(By.NAME,'missionview_missionview_settingspanel_field_setbutton')
        # validate_and_close_wait = self.driver.find_element(By.XPATH,'/html/body/div[7]/div[2]/div[2]/div[5]/input[2]')
        validate_and_close_wait.click()
        print("validate and close")

        time.sleep(1)

        # save
        save = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/ul/li[2]/div")
        save.click()
        print("save")
        time.sleep(2)

        # Return to missions page
        back_mission = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/ul/li[1]/a")
        back_mission.click()
        print("Go back missions")

        time.sleep(2)

        ############## RUN Wait #############

        execute_task = self.driver.find_element(By.XPATH,"/html/body/div[7]/div[2]/div[2]/div[1]/div[2]/div[2]/div[3]")
        execute_task.click()
        print("Execute Wait Mission")

        time.sleep(2)

if __name__ == "__main__":
    MiR = WebMirControl()
    MiR.edit_and_run(0,0,-90)
    MiR.edit_and_wait(1, 15)
    MiR.edit_and_run(1.5,0,0)
    #MiR.edit_and_run(0,0,90)
    time.sleep(10000)
