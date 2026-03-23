from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webelement import WebElement
from selenium.common.exceptions import TimeoutException

import time

def find_elements(driver : webdriver.Chrome, whichBy, unique : str) -> list[WebElement]:
    while True:
        try:
            elements = driver.find_elements(whichBy, unique)
            time.sleep(1)
            break
        except:
            pass
        time.sleep(0.1)
    return elements

def get_item(driver: webdriver.Chrome, whichBy, unique):
    # time.sleep(2)
    # item = WebDriverWait(driver, 60).until(
    #     EC.visibility_of_element_located((whichBy, unique))
    # )
    # return item
    while True:
        try:
            element = driver.find_element(whichBy, unique)
            time.sleep(1)
            break
        except:
            pass
        time.sleep(0.1)
    return element
    
def get_item_and_click(driver: webdriver.Chrome, whichBy, unique):
    while True:
        try:
            element = driver.find_element(whichBy, unique)
            element.click()
            time.sleep(1)
            break
        except:
            pass
        time.sleep(0.1)
    return element

def get_item_from_items_and_click(driver: webdriver.Chrome, whichBy, unique: str, index: int):
    items = find_elements(driver, whichBy , unique)
    driver.execute_script("arguments[0].scrollIntoView(true);", items[0])
    while True:
        try:
            items[index].click()
            break
        except:
            pass
        time.sleep(0.1)

    return items[index]

def check_button_and_click(driver: webdriver.Chrome):
    while True:
        try:
            button = driver.find_element(By.CSS_SELECTOR, "i.el-icon-close")
            button.click()
            print("Overtime modal close button is clicked")
        except:
            pass
        time.sleep(0.1)

# Get current remain time

def get_current_remain_time(driver: webdriver.Chrome):
    try:
        time_tag = get_item(driver, By.CSS_SELECTOR, "div.el-progress__text")
        return int(time_tag.text.split(":")[1])
    except Exception as e:
        print(f"Error while getting current remain time: {e}")
        return 60

def wait_by_remain_time(driver: webdriver.Chrome):
    remain_time = get_current_remain_time(driver)
    print("⏳ Time: ", remain_time)
    if remain_time < 30:
        time.sleep(remain_time + 2)
        # check_button_and_click(driver)

def check_reamin_time(driver: webdriver.Chrome):
    try:
        time_tag = get_item(driver, By.CSS_SELECTOR, "div.el-progress__text")
        print("==== remain time: ", int(time_tag.text.split(":")[1]))
        return False if int(time_tag.text.split(":")[1]) < 24 else True
    except Exception as e:
        print(f"Error while condition checking: {e}")
        return True

def wait_until_not_pending(driver: webdriver.Chrome, min_time):
    running = True
    time.sleep(min_time)
    while running:
        try:
            pending_tag = find_elements(driver, By.CSS_SELECTOR, ".el-col-4> span")
            pending_text = pending_tag[0].get_attribute("innerHTML")
            if pending_text != 'Pending':
                running = False
        except:
            pass
        time.sleep(1)