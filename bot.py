import sqlite3
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# 填入你的 Telegram Bot Token（保留双引号）
TOKEN = "@chenyu_jizhang_bot"

def init_db():
    conn = sqlite3.connect('ledger.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            category TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("欢迎使用记账机器人！\n发送如 `-35 吃饭` 或 `100 工资` 记账，发送 `/today` 查看今日账单。")

async def record_expense(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    parts = text.split(maxsplit=1)
    try:
        amount = float(parts[0])
        category = parts[1] if len(parts) > 1 else "未分类"
    except ValueError:
        return

    user_id = update.effective_user.id
    conn = sqlite3.connect('ledger.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO records (user_id, amount, category) VALUES (?, ?, ?)', (user_id, amount, category))
    conn.commit()
    conn.close()

    type_str = "支出" if amount < 0 else "收入"
    await update.message.reply_text(f"✅ 已记录{type_str}：{abs(amount)} 元（{category}）")

async def today(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conn = sqlite3.connect('ledger.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT amount, category FROM records 
        WHERE user_id = ? AND date(timestamp, 'localtime') = date('now', 'localtime')
    ''', (user_id,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        await update.message.reply_text("📅 今天还没有记账记录哦。")
        return

    total = sum(r[0] for r in rows)
    msg = "📅 今日账单：\n" + "\n".join([f"• {r[1]}: {r[0]}元" for r in rows])
    msg += f"\n----------------\n合计：{total:.2f} 元"
    await update.message.reply_text(msg)

def main():
    init_db()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("today", today))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, record_expense))
    print("记账机器人已启动...")
    app.run_polling()

if __name__ == '__main__':
    main()
