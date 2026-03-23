# import gspread
# from oauth2client.service_account import ServiceAccountCredentials

# The part to write the data to google sheet
# Define the scope
# scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

# # Load the credentials from the JSON key file
# creds = ServiceAccountCredentials.from_json_keyfile_name('./credentials.json', scope)

# # Authorize the client
# client = gspread.authorize(creds)
# client.set_timeout(10)

# # Open the Google Sheet by name
# sheet = client.open("HashKingdom").sheet1  # or use .get_worksheet(index)
# def write_data_to_sheet(data):
#     # Write data to the sheet
#     for attempt in range(3):
#         try:
#             sheet.append_row(data)
#             print("Data written successfully!")
#             break
#         except Exception as e:
#             print(f"Attempt {attempt + 1} failed for row: {data}, Error: {e}")
#             time.sleep(2)
#     else:
#         print(f"Failed to write row after 3 attempts: {data}")

# Constants