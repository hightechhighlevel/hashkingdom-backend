from telegram import Bot, Update, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import Updater, CommandHandler, CallbackContext, ContextTypes, PicklePersistence, Application, CallbackQueryHandler
import json
import dotenv
import requests
import os

dotenv.load_dotenv()

# Telegram bot token and user id from '.env' file.
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

CERT = "🪪 Version 1.0.1"
# inline_keyboard = [[{'text': "Google Sheet", 'url': "https://docs.google.com/spreadsheets/d/14jr_TZC1CZOOjaHQy3k8s3VO5GyFz4givHmgi7eg0U8/edit?gid=0#gid=0"}]]
inline_keyboard = [[{'text': "Restart", "callback_data": "Restart"}, {'text': "Stop", "callback_data": "Stop"}]]

def start_message(username):
    return f"""
👋 Hello <code>@{username}</code>
🤖 This is HashKingdom betting bot.

{CERT}
"""

# Make the message when have a profit

def make_success_message(count, semi_count, profit, total_profit):
    message = f"""
🚀 CONGRATULATIONS! 🚀 
_______________________
✅ Number: {count} 
🔗 Turn: {semi_count}
_______________________
🏅 Total: ${total_profit} 
🔹 Profit: ${profit} 
"""
    return {
        'chat_id': CHAT_ID,
        'text': message,
        'parse_mode': 'HTML',
        # 'reply_markup': json.dumps({
        #     'inline_keyboard': inline_keyboard
        # })
    }

# Make the message when have a overflow

def make_overflow_message(count, semi_count, lose, pl):
    message = f"""
🚫 OVERFLOW NOW! 🚫
____________________
✅ Number: {count} 
🔗 Turn: {semi_count} 
____________________
🗑️ Total: ${pl}
🔸 Loss: ${lose}
 
🤞 Good luck for next 📊.
"""
    return {
        'chat_id': CHAT_ID,
        'text': message,
        'parse_mode': 'HTML',
        'reply_markup': json.dumps({
            'inline_keyboard': inline_keyboard
        })
    }

# Make the message when betting is down

def make_stop_message():
    message = f"""
😱 OMG! BOT JUST DOWN. 😱
 
🚫 Please check.
"""
    return {
        'chat_id': CHAT_ID,
        'text': message,
        'parse_mode': 'HTML',
        'reply_markup': json.dumps({
            'inline_keyboard': inline_keyboard
        })
    }

# Send message to user using his/her telegram user id.

def send_message(payload):
    url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage'

    response = requests.post(url, data=payload)

    if response.status_code == 200:
        print('Message sent successfully!')
    else:
        print('Failed to send message:', response.text)

# Restart callback button

async def restart_calback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await query.answer()

        response = requests.post("http://localhost:8000/restart")
        json_response = response.json()
        print(f"Response from restart request:=> {json_response}")
        
        if json_response['ok'] == True:
            await query.edit_message_text(text="♻ Successfully restarted the bet. ♻", reply_markup=InlineKeyboardMarkup(inline_keyboard))
        else:
            await query.edit_message_text(text=f"🟥 Failed restarting the bet. \n❓ Reason: {json_response['error_type']}", reply_markup=InlineKeyboardMarkup(inline_keyboard))
    except Exception as e:
        print(f"Error while restarting the bet:=> {e}")
        await query.edit_message_text(text=f"🟥 Failed restarting the bet. \n❓ Reason: {type(e).__name__}", reply_markup=InlineKeyboardMarkup(inline_keyboard))

# Stop callback button

async def stop_calback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await query.answer()
        await query.edit_message_text(text="⏳ Stopping the bet... \n🙏 Please wait just a sec")

        response = requests.post("http://localhost:8000/stop")
        json_response = response.json()
        print(f"Response from stop request:=> {json_response}")

        if json_response['ok'] == True:
            await query.edit_message_text(text="🛑 Successfully stopped the bet. 🛑", reply_markup=InlineKeyboardMarkup(inline_keyboard))
        else:
            await query.edit_message_text(text=f"🟥 Failed stopping the bet. \n❓ Reason: {json_response['error_type']}", reply_markup=InlineKeyboardMarkup(inline_keyboard))
            
    except Exception as e:
        print(f"Error while stopping the bet:=> {e}")
        await query.edit_message_text(text=f"🟥 Failed stopping the bet. \n❓ Reason: {type(e).__name__}", reply_markup=InlineKeyboardMarkup(inline_keyboard))

# Start command handler '/start'

async def start(update: Update, context: CallbackContext):
    await update.message.reply_text(start_message(update.message.chat.username), parse_mode=ParseMode.HTML, reply_markup=InlineKeyboardMarkup(inline_keyboard))

# Restart command handler '/restart'

async def restart(update: Update, context: CallbackContext):
    try:
        response = requests.post("http://localhost:8000/restart")
        json_response = response.json()
        
        if json_response['ok'] == True:
            await update.message.reply_text(text="🟩 Successfully restarted the bet.", reply_markup=InlineKeyboardMarkup(inline_keyboard))
        else:
            await update.message.reply_text(text=f"🟥 Failed restarting the bet. \n❓ Reason: {json_response['error_type']}", reply_markup=InlineKeyboardMarkup(inline_keyboard))
    except Exception as e:
        print(f"Error while restarting the bet:=> {e}")
        await update.message.reply_text(text=f"🟥 Failed restarting the bet. \n❓ Reason: {type(e).__name__}", reply_markup=InlineKeyboardMarkup(inline_keyboard))

# Stop command handler '/stop'

async def stop(update: Update, context: CallbackContext):
    try:
        await update.message.reply_text(text="⏳ Stopping the bet... \n🙏 Please wait just a sec")
        response = requests.post("http://localhost:8000/restart")
        json_response = response.json()
        
        if json_response['ok'] == True:
            await update.message.reply_text(text="🛑 Successfully stopped the bet. 🛑", reply_markup=InlineKeyboardMarkup(inline_keyboard))
        else:
            await update.message.reply_text(text=f"🟥 Failed stopping the bet. \n❓ Reason: {json_response['error_type']}", reply_markup=InlineKeyboardMarkup(inline_keyboard))
    except Exception as e:
        print(f"Error while restarting the bet:=> {e}")
        await update.message.reply_text(text=f"🟥 Failed stopping the bet. \n❓ Reason: {type(e).__name__}", reply_markup=InlineKeyboardMarkup(inline_keyboard))

# Set and run the bot

def main():
    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("restart", restart))
    application.add_handler(CommandHandler("stop", stop))
    
    application.add_handler(CallbackQueryHandler(restart_calback, pattern="Restart"))
    application.add_handler(CallbackQueryHandler(stop_calback, pattern="Stop"))

    print("Bot is running...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

# Run main function

if __name__ == "__main__":
    main()