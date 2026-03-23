from selenium import webdriver
from selenium.webdriver.common.by import By
from flask import Flask, request, jsonify
from flask_cors import CORS
import time
import threading
from datetime import datetime

from control_tag import check_button_and_click, wait_until_not_pending, find_elements, get_item, get_item_and_click, get_item_from_items_and_click, get_current_remain_time, wait_by_remain_time
from utils import get_credit_index
from bot import send_message, make_success_message, make_overflow_message, make_stop_message
from log import write_data_to_xls

# ==========================================================================================================
#                                             Global variables                                             =
# ==========================================================================================================

request_data = "" # Store the betting data from frontend for restarting bet
running = False
sub_running = False

bets = ["div.first", "div.second", "div.third"] # For selecting the bet in left/right, up/down and odd/even
left_right = ["👈 Left", "👉 Right", "✋ Draw", "👆 Up", "👇 Down", "🔤 Alphabet", "1⃣ Odd", "2⃣ Even", "🔤 Alphabet"] # For console LR, UD and OE game
lucky_hash = ["1⃣", "2⃣", "3⃣", "4⃣", "5⃣", "6⃣", "7⃣", "8⃣", "9⃣", "0⃣", "🅰", "🅱", "C", "D", "E", "F"] # For console of lucky hash game
game_types = ["Left/Right","Up/Down","Odd/Even","Lucky Hash",] # All available game types
ratio = [[2, 2, 5], [2.2, 2.2, 2], [2.2, 2.2,2 ], [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2 ]] # Ratios of all games. LR, UD, OE and LH

# ==========================================================================================================
#                                  Main Betting Function For One Loop                                      =
# ==========================================================================================================

def betting_game(driver: webdriver.Chrome, game_index, bet_number, credit_index, amount_index, multiple_index, customAmount):
    try:
        print("Step1: In betting_game")
        time.sleep(1)
        # Wait for the <div> to be clickable 
        game_tag = get_item_from_items_and_click(driver, By.CSS_SELECTOR, "div.game-item-inner", game_index)
        print("Step2: " + game_types[game_index], " betting_game begins")

        time.sleep(1)
        wait_by_remain_time(driver)

        if game_index ==3:
            hash_tag = get_item_from_items_and_click(driver, By.CSS_SELECTOR, ".v-item-wrap> .v-item", bet_number)
            print("Step3: "+lucky_hash[bet_number], " is selected.")
        else:
            bet_tag = get_item_and_click(driver, By.CSS_SELECTOR, bets[bet_number])
            print("Step3: "+left_right[game_index * 3 + bet_number], " is selected.")

        credit_tag = get_item_from_items_and_click(driver, By.CLASS_NAME, "coin-item", credit_index)
        print("Step4: Credit selected")
        multiple_tag = get_item_from_items_and_click(driver, By.CSS_SELECTOR, ".el-col-4> .amount", multiple_index + 4)
        print("Step5: Multiple selected")

        amount_tag = get_item_from_items_and_click(driver, By.CSS_SELECTOR, ".el-col-4> .amount", amount_index)
        print("Step6: Amount selected")

        input_tag = get_item(driver, By.CSS_SELECTOR, "input.el-input__inner")
        # Clear the input field (optional)
        input_tag.clear()
        # Input the desired value
        input_tag.send_keys(customAmount)
        time.sleep(1)

        print("Step7: Amount customized")

        remain_time = get_current_remain_time(driver)
        if remain_time < 22:
            time.sleep(remain_time + 2)

        confirm_tag = get_item_and_click(driver, By.CSS_SELECTOR, "button.confirm")
        print("Step8: Betting confirmed")
        # End putting bet on game

        # Begin checking the result (profit or loss) in history page
        remain_time = get_current_remain_time(driver)
        order_history = get_item_and_click(driver, By.CSS_SELECTOR, ".left> .ruleBtn")

        time.sleep(2)
        order_history_refresh = get_item_and_click(driver, By.CSS_SELECTOR, "i.el-icon-refresh")
        time.sleep(2)

        lose_elements = find_elements(driver, By.CSS_SELECTOR, "span.lose")
        win_elements = find_elements(driver, By.CSS_SELECTOR, "span.win")
        print("Step9: ====", len(lose_elements), "====", len(win_elements), "====")

        print("Step10: Waiting for the tx is verified... ", remain_time)
        wait_until_not_pending(driver, remain_time)
        print("Step11: tx is verified!")

        order_history_refresh = get_item_and_click(driver, By.CSS_SELECTOR, "i.el-icon-refresh")

        lose_elements_1 = find_elements(driver, By.CSS_SELECTOR, "span.lose")
        win_elements_1 = find_elements(driver, By.CSS_SELECTOR, "span.win")
        print("Step12: ====", len(lose_elements_1), "====", len(win_elements_1), "====")

        win = 0
        if len(lose_elements) == len(lose_elements_1) and len(win_elements) != len(win_elements_1):
            print("Step13: Your betting is success!")
            win = 1
        elif len(lose_elements) != len(lose_elements_1) and len(win_elements) == len(win_elements_1):
            print("Step13: Your betting is failed!")
            win = 0
        else: 
            print("Step13: Your betting is not passed!")
            win = 2
        # End checking the result

        # Go to main page
        home_tag = get_item_from_items_and_click(driver, By.CSS_SELECTOR, "div.pointer", 0) 
        print("Step14: Return to home")
        
        # Wait for the page to load completely
        time.sleep(2)
        return win

    finally:
        # Close the browser
        print("betting_game quits.")

# Define start betting function

def start_betting(driver: webdriver.Chrome, data):
    print("start_betting function", data)
    game_index = data['gameIndex']          # Select the game type: 0: LR, 1: UD, 2: OE, 3: LH
    bet_number = data['default']            # Select which one we bet: Left or Rignt or Draw if LR
    amount = data['customAmount']           # The amount customized on frontend
    logic_index = data['logicIndex']        # The logic to change the amount when failed: 0: amount X 2, 1: amount X 2 + initial
    initial_amount = data['customAmount']   # initial amount
    max_amount = 5000
    bet_type = left_right[game_index * 3 + bet_number] if game_index != 3 else lucky_hash[bet_number]

    # global connected
    global running
    global sub_running
    running = True

    game_win = False
    count = 1
    semi_count = 1
    total_profit = 0
    lose = 0
    write_data = []
    write_data_to_xls(["Start", datetime.now().strftime("%Y-%m-%d %H:%M:%S")], 4)
    while running:
        sub_running = True
        try:
            print("==============================", count, "==============================")

            game_win = betting_game(driver, game_index, bet_number, get_credit_index(data['credit']), 0, 0, amount)  # Production

            if game_win == 1:
                profit = amount * (ratio[game_index][bet_number] - 1)
                total_profit += profit
                write_data = ["Profit", datetime.now().strftime("%Y-%m-%d %H:%M:%S"), game_types[game_index], bet_type, data['credit'], amount, profit, total_profit]
                print(">>>>>>>>>>>> Profit: ", semi_count, profit, total_profit)
                send_message(make_success_message(count, semi_count, round(profit, 2), round(total_profit, 2)))

                count += 1
                semi_count = 1
                lose = 0
                amount = initial_amount
            elif game_win == 2:
                amount = amount
            else:
                lose += amount
                total_profit -= amount
                write_data = ["Lose", datetime.now().strftime("%Y-%m-%d %H:%M:%S"), game_types[game_index], bet_type, data['credit'], amount, -amount, total_profit]
                
                count += 1
                semi_count += 1
                if logic_index == 0:
                    amount = amount * 2
                else:
                    amount = amount * 2 + initial_amount

            if amount > max_amount:
                write_data = ["Lose", datetime.now().strftime("%Y-%m-%d %H:%M:%S"), game_types[game_index], bet_type, data['credit'], amount, "Overflow", total_profit]
                print(">>>>>>>>>>>> Overflow: ", semi_count, lose, total_profit)
                send_message(make_overflow_message(count, semi_count, round(lose, 2), round(total_profit, 2)))
                lose = 0
                semi_count = 0
                amount = initial_amount

            print("===== data to write to xls file => ", write_data)
            try: 
                if game_win == 0:
                    write_data_to_xls(write_data, 2)
                elif game_win == 1:
                    write_data_to_xls(write_data, 3)
            except:
                print("Error while writing data to xls file")
                pass
            sub_running = False
                
        except Exception as e:
            send_message(make_stop_message())
            sub_running = False
            running = False
            # driver.close()
            print(f"Occured error while betting: {e}")

# ==========================================================================================================
#                              The function to click the 'close' button of modal                           =
# ==========================================================================================================

def check_modal(driver):
    check_button_and_click(driver)

# ==========================================================================================================
#                                         Connect Drive Function                                           =
# ==========================================================================================================

def connect_drive():
    try:
        # ======================================== Begin setting up Chrome options and driver to connect to the existing session
        chrome_options = webdriver.ChromeOptions()
        chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9235")
        driver = webdriver.Chrome(options=chrome_options)
        print("Driver current url: ", driver.current_url)

        # ======================================== Close the MetaMask offscreen page if it's open
        for window_handle in driver.window_handles:
            driver.switch_to.window(window_handle)
            if "offscreen.html" in driver.current_url:
                driver.close()  # Close the offscreen page

        # ======================================== Switch back to the main window
        for window_handle in driver.window_handles:
            driver.switch_to.window(window_handle)
            if "offscreen.html" not in driver.current_url:
                break

        # ======================================== Now try to navigate to your desired URL using JavaScript
        driver.execute_script("window.location.href = 'https://www.hashkingdom.com/';")
        print("Current location after navigation: ", driver.current_url)

        return driver

    except Exception as e:
        print(f"Error while connecting driver: {e}")
        return False

# ==========================================================================================================
#                                               RestFul API                                                =
# ==========================================================================================================

app = Flask(__name__)
CORS(app)

# Post request from http://localhost:5173 into http://localhost:8000/begin

@app.route('/begin', methods=['POST'])
def begin():
    global request_data
    global running
    running = False
    try:
        # ========================================  Get the JSON data from the request
        data = request.json
        print("Request.data: ", data)
        request_data = data['data']

        # ========================================  Connect driver with HashKingdom Bet site
        driver = connect_drive()
        if driver == False:
            print("Bet is paused because of the error of connecting driver")
            return

        # ========================================  Main Game thread
        main_thread = threading.Thread(target=start_betting, args=(driver, data['data']))
        main_thread.start()
        print("Running main thread...")

        # ========================================  Thread to click the close button of modal
        modal_close_thread = threading.Thread(target=check_modal, args=(driver,))
        modal_close_thread.daemon = True
        modal_close_thread.start()
        print("Running Modal thread...")

        # ========================================  Return a response (optional)
        return jsonify({"message": "Data received", "data": data}), 200

    except Exception as e:
        print(f"Error while beginning the bet: {e}")
        driver.close()
        
# Post request from http://localhost:5173 into http://localhost:8000/restart

@app.route('/restart', methods=['POST'])
def restart():
    global running
    running = False
    try:
        driver = connect_drive()

        # For test, static data
        main_thread = threading.Thread(target=start_betting, args=(driver, {'gameIndex': 0, 'default': 0, 'customAmount': 10, 'logicIndex': 0, 'credit': 'Playing Credits'}))

        # For real, dynamic data from frontend
        # main_thread = threading.Thread(target=start_betting, args=(driver, request_data))
        main_thread.start()
        print("Running main thread...")

        modal_close_thread = threading.Thread(target=check_modal, args=(driver,))
        modal_close_thread.daemon = True
        modal_close_thread.start()
        print("Running Modal thread...")

        # Return a response (optional)
        return jsonify({"ok": True, "message": "Data received", }), 200
    
    except Exception as e:
        print(f"Error while restarting the bet: {e}")
        driver.close()
        return jsonify({"ok": False, "error_type": type(e).__name__, "error_message": str(e) })

# Post request from http://localhost:5173 into http://localhost:8000/stop

@app.route('/stop', methods=['POST'])
def stop():
    try:
        global running
        running = False

        print("Before while :=> ", sub_running)
        while sub_running == True:
            print("Inside while :=> ", sub_running)
            time.sleep(1)
        print("After while :=> ", sub_running)

        return jsonify({"ok": True, "message": "Successfully stopped!"}), 200
    except Exception as e:
        print(f"Error while restarting the bet: {e}")
        return jsonify({"ok": False, "error_type": type(e).__name__, "error_message": str(e) })
    
if __name__ == '__main__':
    app.run(debug=False, host='localhost', port=8000)
