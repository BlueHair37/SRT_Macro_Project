import time
import random
import os
import sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options

class SRTMacro:
    def __init__(self, login_id, login_pw, log_callback=None):
        self.login_id = login_id
        self.login_pw = login_pw
        self.log_callback = log_callback
        self.stop_request = False
        
        options = Options()
        # options.add_argument('--headless') # Headless mode disabled for visual confirmation
        
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        self.wait = WebDriverWait(self.driver, 10)
        
        # Pre-generate alert sound for low latency
        self.alert_file = self.resource_path("alert.aiff")
        if not os.path.exists(self.alert_file):
            # Generate it if it doesn't exist (only works on Mac/dev env usually, 
            # in frozen app checking existence is enough, we don't want to try popen if system is read-only)
            if not getattr(sys, 'frozen', False):
                os.system(f'say -o {self.alert_file} "자리가 났습니다. 결제하세요."')

    def resource_path(self, relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)

    def log(self, message):
        print(message)
        if self.log_callback:
            self.log_callback(message)

    def login(self):
        self.log("Logging in...")
        self.driver.get('https://etk.srail.kr/cmc/01/selectLoginForm.do?pageId=TK0701000000')
        
        # Simple ID Login
        try:
            self.wait.until(EC.presence_of_element_located((By.ID, 'srchDvNm01'))).send_keys(self.login_id)
            self.driver.find_element(By.ID, 'hmpgPwdCphd01').send_keys(self.login_pw)
            self.driver.find_element(By.CSS_SELECTOR, 'input.loginSubmit').click()
            time.sleep(2) # Wait for login processing
            self.log("Login submitted.")
        except Exception as e:
            self.log(f"Login failed: {e}")

    def go_to_search(self, dep_stn, arr_stn):
        self.log("Navigating to booking page...")
        self.driver.get('https://etk.srail.kr/hpg/hra/01/selectScheduleList.do?pageId=TK0101010000')
        
        try:
            # Departure Station
            dep_input = self.wait.until(EC.presence_of_element_located((By.ID, 'dptRsStnCdNm')))
            dep_input.clear()
            dep_input.send_keys(dep_stn)
            
            # Arrival Station
            arr_input = self.driver.find_element(By.ID, 'arvRsStnCdNm')
            arr_input.clear()
            arr_input.send_keys(arr_stn)
            
            self.log(f"Set stations: {dep_stn} -> {arr_stn}")
        except Exception as e:
            self.log(f"Station setup failed: {e}")

    def stop(self):
        self.stop_request = True
        self.log("Stopping macro...")

    def start_search_loop(self, search_is_standing=False):
        self.log(f"Starting Search Loop (Standing Seat Included: {search_is_standing})...")
        self.stop_request = False
        
        while not self.stop_request:
            try:
                # Click Search using JS to avoid interception
                search_btn = self.driver.find_element(By.CSS_SELECTOR, "input.inquery_btn")
                self.driver.execute_script("arguments[0].click();", search_btn)
                
                self.wait.until(EC.invisibility_of_element_located((By.CLASS_NAME, 'loading'))) # Wait for loading to finish
                
                # Check for "Reservation" buttons
                # Using XPath to find any element containing the text "예약하기" inside the table body
                # If search_is_standing is True, also check for "입석+좌석"
                
                xpath_query = "//tbody//*[contains(text(), '예약하기')]"
                if search_is_standing:
                    xpath_query = "//tbody//*[contains(text(), '예약하기') or contains(text(), '입석+좌석')]"
                
                reservation_buttons = self.driver.find_elements(By.XPATH, xpath_query)
                
                found = False
                for btn in reservation_buttons:
                    # Check if visible to avoid hidden buttons for Sold Out seats
                    if not btn.is_displayed():
                        continue
                        
                    # sometimes hidden elements match, so check visibility if needed, 
                    # but usually SRT buttons are visible if in DOM.
                    # We want to click the parent <a> tag if the match is a <span>
                    try:
                        parent = btn.find_element(By.XPATH, "./..")
                        target = btn if btn.tag_name == 'a' else parent
                        
                        self.log(f"Seat found! Clicking... (Text: {btn.text})")
                        self.driver.execute_script("arguments[0].click();", target)
                        found = True
                        break
                    except:
                        # Fallback: just click the element itself if parent check fails
                        self.driver.execute_script("arguments[0].click();", btn)
                        found = True
                        break
                
                if found:
                    self.notify_success()
                    break
                else:
                    self.log(f"No seats found. (Scanned {len(reservation_buttons)} potential elements, none valid). Refreshing...")
                    time.sleep(random.uniform(2, 4)) # Random wait
                    
            except Exception as e:
                self.log(f"Error during search loop: {e}")
                time.sleep(3)

    def notify_success(self):
        self.log("SUCCESS! Seat reserved. Please complete payment.")
        # Play chime then TTS
        os.system('afplay /System/Library/Sounds/Glass.aiff')
        os.system(f'afplay "{self.alert_file}"')
        # Keep browser open
        input("Press Enter to close browser...")

if __name__ == "__main__":
    pass
