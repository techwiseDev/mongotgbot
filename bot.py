from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from databaseconfig import dbconnect
from datetime import datetime,timezone
from dotenv import load_dotenv
import os

load_dotenv()

# Conversation States
CLASS, STUDENTID, ATTCODE = range(3)

# Collection name
COLLECTION_NAME = "attendances"


# Ask for Class
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["Nodejs B1", "Python B2"], ["React js B3", "WDF 15"]]
    markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    await update.message.reply_text("Please choose your class:", reply_markup=markup)
    return CLASS


# Save class and ask for student id
async def getclass(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["class"] = update.message.text
    await update.message.reply_text("Enter your Student ID (eg. WDF1001):")
    return STUDENTID


# Save student id and ask for attendance code
async def getstudentsid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["studentid"] = update.message.text
    await update.message.reply_text("Enter your Attendance ID (eg. 19CB):")
    return ATTCODE


# Save attendance code and insert to DB
async def getattcode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["attcode"] = update.message.text
    user = update.effective_user #telegram user id  

    user_class = context.user_data.get("class")
    user_studentid = context.user_data.get("studentid")
    user_attcode = context.user_data.get("attcode")

    db = dbconnect()  
    collection = db[COLLECTION_NAME] # Auto ID

    data = {
        "user_id": str(user.id),
        "class": user_class,
        "studentid": user_studentid,
        "attcode": user_attcode,
        "createdAt": datetime.now(timezone.utc)
    }

    try:
        collection.insert_one(data)
        await update.message.reply_text("Attendance record saved successfully.")
    except Exception as e:
        print("Error inseting  attendance:", e)
        await update.message.reply_text("Failed to save attendance record.")
    return ConversationHandler.END


# Fetch own Date
async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = str(user.id)

    db = dbconnect()
    collection = db[COLLECTION_NAME]

    try:
        records = list (
            collection.find({"user_id": user_id}).sort("createdAt", -1) # adn then pymongo.ASCENDING # -1

        )

        if records:
            message = "Your Attendance Records: \n\n"


            for record in records:
                createdAt = record.get("createdAt")
                createdAtstr= record.get('createdAt').strftime("%Y-%m-%d %H:%M:%S") if createdAt else "N/A"
                message +=(
                    f"Class: {record.get('class')}\n"
                    f"Student ID: {record.get('studentid')}/n"
                    f"Attendance Coe: {record.get('attcode')}\n"
                    f"Date :{createdAtstr}\n\n"
                )
                # 24 min 
        else:
            message = "No attendance records found."
        await update.message.reply_text(message)
    except Exception as e:
        print("Error fetching attendance:", e)
        await update.message.reply_text("Failed to fetch attendance records.")
    return ConversationHandler.END


# Cancel command /cancel
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Registration cancelled!")
    return ConversationHandler.END


def main():
    app = ApplicationBuilder().token(os.getenv("TELEGRAM_TOKEN")).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CLASS: [MessageHandler(filters.TEXT & ~filters.COMMAND, getclass)],
            STUDENTID: [MessageHandler(filters.TEXT & ~filters.COMMAND, getstudentsid)],
            ATTCODE: [MessageHandler(filters.TEXT & ~filters.COMMAND, getattcode)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    app.add_handler(CommandHandler("report", report))
    print("Bot is running .....")
    app.run_polling()


if __name__ == "__main__":
    main()
# ...existing code...