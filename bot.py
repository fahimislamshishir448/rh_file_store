import json, os, uuid, time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = 8901630372
FB_LINK = "https://www.facebook.com/profile.php?id=61597096690140"
CHANNELS = ["@rhlikebot", "@rhregionhacker", -1005916948342]
PRIVATE_CHANNEL_LINK = "https://t.me/+Nxo5iQ_neM5jYTQ1"

DB_FILE = "db.json"
if not os.path.exists(DB_FILE):
    with open(DB_FILE, "w") as f: json.dump({"files": {}, "users": {}}, f)

def load_db():
    with open(DB_FILE) as f: return json.load(f)
def save_db(d):
    with open(DB_FILE, "w") as f: json.dump(d, f, indent=2)

def join_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("1️⃣ 👍 ফেসবুক পেজ ফলো করুন", url=FB_LINK)],
        [InlineKeyboardButton("2️⃣ 📢 চ্যানেল ১ জয়েন করুন", url=PRIVATE_CHANNEL_LINK)],
        [InlineKeyboardButton("3️⃣ 📢 চ্যানেল ২ জয়েন করুন", url="https://t.me/rhlikebot")],
        [InlineKeyboardButton("4️⃣ 📢 চ্যানেল ৩ জয়েন করুন", url="https://t.me/rhregionhacker")],
        [InlineKeyboardButton("✅ Verify করুন", callback_data="verify")]
    ])

async def check_joined(bot, user_id):
    for ch in CHANNELS:
        try:
            m = await bot.get_chat_member(ch, user_id)
            if m.status in ['left', 'kicked']:
                return False, ch
        except:
            return False, ch
    return True, None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db = load_db()
    user = update.effective_user
    uid = str(user.id)
    if uid not in db["users"]:
        db["users"][uid] = {"verified": False, "referrals": [], "referral_count": 0, "premium_until": 0}
    u = db["users"][uid]
    args = context.args
    if args and args[0].startswith("ref_"):
        ref_id = args[0].replace("ref_", "")
        if ref_id != uid and uid not in db["users"].get(ref_id, {}).get("referrals", []):
            if ref_id not in db["users"]:
                db["users"][ref_id] = {"verified": False, "referrals": [], "referral_count": 0, "premium_until": 0}
            db["users"][ref_id]["referrals"].append(uid)
            db["users"][ref_id]["referral_count"] = len(db["users"][ref_id]["referrals"])
            if db["users"][ref_id]["referral_count"] >= 7:
                db["users"][ref_id]["premium_until"] = time.time() + (3*24*3600)
                try:
                    await context.bot.send_message(chat_id=int(ref_id), text="🎉 অভিনন্দন! ৭টা রেফার সম্পূর্ণ!\n✅ ৩ দিনের Auto Like চালু হয়ে গেছে!")
                except: pass
            save_db(db)
    if not args or args[0].startswith("ref_"):
        ref_link = f"https://t.me/{context.bot.username}?start=ref_{user.id}"
        prem = "ON ✅" if u["premium_until"] > time.time() else "OFF ❌"
        await update.message.reply_text(f"👋 হ্যালো {user.first_name}!\n\n👥 রেফার: {u['referral_count']}/7\n❤️ Auto Like: {prem}\n\n🎁 ৭ জনকে রেফার করলে ৩ দিনের Auto Like ফ্রি!\n\n🔗 আপনার লিংক:\n`{ref_link}`", parse_mode="Markdown")
        save_db(db)
        return
    file_code = args[0].replace("file_", "")
    context.user_data['want_file'] = file_code
    if not u["verified"]:
        await update.message.reply_text("⚠️ ফাইল পেতে প্রথমে ফেসবুক পেজ ফলো করুন, তারপর সবগুলো চ্যানেল জয়েন করুন।\n\nতারপর ✅ Verify বাটনে চাপ দিন।\nজয়েন থাকলেও Verify না করলে ফাইল পাবেন না।", reply_markup=join_keyboard())
        save_db(db)
        return
    await send_file(update, context, file_code)
    save_db(db)

async def verify_btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    db = load_db()
    uid = str(query.from_user.id)
    ok, missing = await check_joined(context.bot, query.from_user.id)
    if not ok:
        await query.answer(f"❌ আপনি এখনো {missing} জয়েন করেন নাই!", show_alert=True)
        return
    if uid not in db["users"]:
        db["users"][uid] = {"verified": False, "referrals": [], "referral_count": 0, "premium_until": 0}
    db["users"][uid]["verified"] = True
    save_db(db)
    await query.message.edit_text("✅ ভেরিফাই সফল! ফাইল পাঠাচ্ছি...")
    file_code = context.user_data.get('want_file')
    if file_code:
        await send_file_from_query(query, context, file_code)

async def send_file(update, context, file_code):
    db = load_db()
    if file_code not in db["files"]:
        await update.message.reply_text("❌ এই ফাইলটি পাওয়া যায়নি।")
        return
    data = db["files"][file_code]
    await send_by_type(update.message, data)

async def send_file_from_query(query, context, file_code):
    db = load_db()
    if file_code not in db["files"]: return
    data = db["files"][file_code]
    chat_id = query.message.chat_id
    if data['type'] == 'document':
        await context.bot.send_document(chat_id, data['file_id'], caption=data.get('caption',''))
    elif data['type'] == 'video':
        await context.bot.send_video(chat_id, data['file_id'], caption=data.get('caption',''))
    elif data['type'] == 'photo':
        await context.bot.send_photo(chat_id, data['file_id'], caption=data.get('caption',''))

async def send_by_type(message, data):
    if data['type'] == 'document':
        await message.reply_document(data['file_id'], caption=data.get('caption',''))
    elif data['type'] == 'video':
        await message.reply_video(data['file_id'], caption=data.get('caption',''))
    elif data['type'] == 'photo':
        await message.reply_photo(data['file_id'], caption=data.get('caption',''))
    elif data['type'] == 'text':
        await message.reply_text(data['text'])

async def admin_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    db = load_db()
    code = str(uuid.uuid4())[:8]
    msg = update.message
    data = {"caption": msg.caption or ""}
    if msg.document:
        data.update({"type": "document", "file_id": msg.document.file_id})
    elif msg.video:
        data.update({"type": "video", "file_id": msg.video.file_id})
    elif msg.photo:
        data.update({"type": "photo", "file_id": msg.photo[-1].file_id})
    elif msg.text and not msg.text.startswith("/"):
        data.update({"type": "text", "text": msg.text})
    else:
        return
    db["files"][code] = data
    save_db(db)
    bot_username = (await context.bot.get_me()).username
    link = f"https://t.me/{bot_username}?start=file_{code}"
    await msg.reply_text(f"✅ ফাইল সেভ হয়েছে!\n\n🔗 লিংক:\n`{link}`", parse_mode="Markdown")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(verify_btn, pattern="verify"))
    app.add_handler(MessageHandler(filters.ATTACHMENT | filters.TEXT & ~filters.COMMAND, admin_upload))
    print("Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
