import gspread
from google.oauth2.service_account import Credentials
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
import datetime

# -----------------------------
TOKEN = "8598771772:AAHpTrKJB0xt9IOUH9TX10QrE3wWbHz22oc"

# -----------------------------
SERVICE_ACCOUNT_FILE = 'service_account.json'
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
client = gspread.authorize(creds)

# -----------------------------
sheets_links = {
    "Вадим": "https://docs.google.com/spreadsheets/d/1gZ1_KAcUljTt2_yGLJIRtzatPRuE8tAPkO2nVZPZYvc/edit?usp=sharing",
    "Олег": "https://docs.google.com/spreadsheets/d/1gZ1_KAcUljTt2_yGLJIRtzatPRuE8tAPkO2nVZPZYvc/edit?usp=sharing",
    "Андрій": "https://docs.google.com/spreadsheets/d/1gZ1_KAcUljTt2_yGLJIRtzatPRuE8tAPkO2nVZPZYvc/edit?usp=sharing",
    "Вова": "https://docs.google.com/spreadsheets/d/18TsPCY7cevA4LAlksuD247GVESt8-cxpp454istsO1o/edit?usp=sharing",
    "Ярослав": "https://docs.google.com/spreadsheets/d/12KNJzq6wwNFj65JpiEcL6gI40ihy-8xySZf5uFDdhWQ/edit?usp=sharing",
}

ranges = {
    "Вадим": "C2:D56",
    "Олег": "F2:G44",
    "Андрій": "I2:J41",
    "Вова": "C2:D56",
    "Ярослав": "C2:D56",
}

scenarios = {
    690076048: "Вадим",
    222222222: "Олег",
    861948424: "Андрій",
    534445934: "Вова",
    275307082: "Ярослав",
    666666666: "scenario6",
    587179007: "scenario7",
}

all_scenarios = ["Вадим", "Олег", "Андрій", "Вова", "Ярослав"]

months = ["Січень", "Лютий", "Березень", "Квітень", "Травень", "Червень",
          "Липень", "Серпень", "Вересень", "Жовтень", "Листопад", "Грудень"]

# -----------------------------
def get_sheet_data(scenario, month):
    sheet_url = sheets_links[scenario]
    try:
        sheet = client.open_by_url(sheet_url)
    except Exception:
        return [["Помилка відкриття таблиці"]]

    try:
        worksheet = sheet.worksheet(month)
    except gspread.exceptions.WorksheetNotFound:
        return [["Вкладка не знайдена"]]

    cell_range = ranges[scenario]
    data = worksheet.get(cell_range)
    return data

# -----------------------------
def chunk_list(lst, n):
    """Розбиває список на підсписки по n елементів"""
    return [lst[i:i+n] for i in range(0, len(lst), n)]

# -----------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    scenario = scenarios.get(user_id, None)
    if not scenario:
        await update.message.reply_text("У вас немає сценарію.")
        return

    if scenario in ["scenario6", "scenario7"]:
        # 2–3 кнопки в ряд
        keyboard = chunk_list(all_scenarios, 3)
    else:
        keyboard = [[scenario]]

    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text("Оберіть сценарій:", reply_markup=reply_markup)

# -----------------------------
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    scenario = scenarios.get(user_id)
    text = update.message.text

    if scenario in ["scenario6", "scenario7"]:
        if text in all_scenarios:
            context.user_data["selected_scenario"] = text
            scenario_to_use = text
            # кнопки місяців 3–4 в ряд + кнопка повернення
            month_buttons = chunk_list(months, 4)
            month_buttons.append(["Повернутись до вибору ЗП"])
            reply_markup = ReplyKeyboardMarkup(month_buttons, resize_keyboard=True, one_time_keyboard=True)
            await update.message.reply_text(f"Ви обрали {scenario_to_use}. Оберіть місяць:", reply_markup=reply_markup)
            return
        elif text == "Повернутись до вибору ЗП":
            keyboard = chunk_list(all_scenarios, 3)
            reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
            await update.message.reply_text("Оберіть сценарій:", reply_markup=reply_markup)
            return
        elif "selected_scenario" in context.user_data:
            scenario_to_use = context.user_data["selected_scenario"]
        else:
            await update.message.reply_text("Будь ласка, оберіть сценарій кнопкою.")
            return
    else:
        scenario_to_use = scenario

    # -----------------------------
    if text == "Поточний":
        now = datetime.datetime.now()
        month = months[now.month - 1]
    elif text in months:
        month = text
    else:
        await update.message.reply_text("Будь ласка, оберіть місяць кнопкою.")
        return

    data = get_sheet_data(scenario_to_use, month)
    formatted_text = ""
    for row in data:
        formatted_text += " | ".join(cell if cell != "" else " " for cell in row) + "\n"

    await update.message.reply_text(f"Місяць: {month}\nСценарій: {scenario_to_use}\n\n{formatted_text}")

    # -----------------------------
    if scenario in ["scenario6", "scenario7"]:
        keyboard = chunk_list(all_scenarios, 3)
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
        context.user_data.pop("selected_scenario", None)
        await update.message.reply_text("Оберіть сценарій:", reply_markup=reply_markup)
    else:
        month_buttons = chunk_list(months, 4)
        month_buttons.append(["Поточний"])
        reply_markup = ReplyKeyboardMarkup(month_buttons, resize_keyboard=True, one_time_keyboard=True)
        await update.message.reply_text("Оберіть місяць:", reply_markup=reply_markup)

# -----------------------------
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
app.run_polling()
