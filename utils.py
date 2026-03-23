import time
import random

def wait_for_time(specific_time):
    time.sleep(specific_time)

# Get index based on credit text

def get_credit_index(credit):
    if credit == "USDT":
        return 0
    elif credit == "Rolling Credits":
        return 1
    elif credit == "Promo Credits":
        return 2
    elif credit == "Playing Credits":
        return 3
    elif credit == "Game Credits":
        return 4
    elif credit == "Rolling Game Credits":
        return 5
    else:
        return 6

# Get index of amount based on amount and game type  general: left/right, up/down, odd/even games else: lucky hash game

def get_betting_amount_index(amount, type):
    if type == "general":
        if amount == 1:
            return 0
        elif amount == 5:
            return 1
        elif amount == 10:
            return 2
        else:
            return 3
    else:
        if amount == 1:
            return 0
        elif amount == 10:
            return 1
        elif amount == 20:
            return 2
        else:
            return 3

# Get betting number based on game types  general: left/right, up/down, odd/even games (between 0, 2) else: lucky hash game (between 0, 15)

def get_betting_number(type):
    if type == "general":
        return random.randint(0, 2)
    else:
        return random.randint(0, 15)

# Get game type

def random_betting_type_index():
    return random.randint(0, 3)

# ==========================================================================================================
#                                            Helpful function
# ==========================================================================================================

# Wait for permanently

# def wait_permanently(data):
#     while True:
#         try:
#             elements = driver.find_elements(whichBy, unique)
#             break
#         except:
#             pass
#         time.sleep(0.1)
#     return elements
