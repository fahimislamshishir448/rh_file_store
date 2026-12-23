import os, json, asyncio, random, string
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID", "")
FACEBOOK_URL = os.getenv("FACEBOOK_URL", "https://www.facebook.com/profile.php?id=61597096690140")
CH1 = os.getenv("CHANNEL_1", "@rhlikebot")
CH2 = os.getenv("CHANNEL_2", "-1005916948342")
CH3 = os.getenv("CHANNEL_3", "@rhregionhacker")
CHANNELS = [CH1, CH2, CH3]

DB_FILE = "db.json"
def load_db():
    try:
        with open(DB_FILE) as f: return json.load(f)
    except: return {"users":{}, "refs":{}, "files":{}}
def save_db(db):
    with open(DB_FILE,"w") as f: json.dump(db,f)
db = load_db()
if "files" not in db: db["files"] = {}

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👍 ফেসবুক পেজ ফলো করুন", url=FACEBOOK_URL)],
        [InlineKeyboardButton("📢 চ্যানেল ১ জয়েন করুন", url="https://t.me/rhlikebot")],
        [InlineKeyboardButton("📢 চ্যানেল ২ জয়েন করুন", url="https://t.me/+Nxo5iQ_neM5jYTQ1")],
        [InlineKeyboardButton("📢 চ্যানেল ৩ জয়েন করুন", url="https://t.me/rhregionhacker")],
        [InlineKeyboardButton("✅ Verify করুন", callback_data="verify")],
        [InlineKeyboardButton("🔗 রেফার", callback_data="refer"), InlineKeyboardButton("🏆 টপ রেফার", callback_data="top")],
    ])

async def check_all(update, context):
    user_id = update.effective_user.id
    for ch in CHANNELS:
        try:
            m = await context.bot.get_chat_member(ch, user_id)
            if m.status in ["left", "kicked"]:
                return False
        except:
            return False
    return True

def gen_code():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=8))

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    file_id = None
    file_type = "file"
    if msg.document:
        file_id = msg.document.file_id
        file_type = "document"
    elif msg.photo:
        file_id = msg.photo[-1].file_id
        file_type = "photo"
    elif msg.video:
        file_id = msg.video.file_id
        file_type = "video"
    elif msg.audio:
        file_id = msg.audio.file_id
        file_type = "audio"
    if not file_id:
        return
    code = gen_code()
    db["files"][code] = {"file_id": file_id, "type": file_type, "caption": msg.caption or ""}
    save_db(db)
    try:
        me = await context.bot.get_me()
        username = me.username
    except:
        username = "rh_file_store_bot"
    link = f"https://t.me/{username}?start=file_{code}"
    await msg.reply_text(f"✅ ফাইল সেভ হইছে!\n\n🔗 আপনার লিংক:\n{link}\n\nএই লিংকটা কপি করে সবাইকে দেন। লিংকে চাপ দিলে ভেরিফাই করে ফাইল পাবে।\n\nDeveloper by RH Hacker")

async def send_stored_file(update, context, code):
    data = db["files"].get(code)
    if not data:
        await update.message.reply_text("❌ এই ফাইলটা পাওয়া যায় নাই।")
        return
    try: await update.message.delete()
    except: pass
    msg = await update.message.reply_text("✅ ভেরিফাই সফল! ফাইল পাঠাচ্ছি...")
    try:
        if data["type"] == "photo":
            await update.message.reply_photo(data["file_id"], caption=data.get("caption",""))
        elif data["type"] == "video":
            await update.message.reply_video(data["file_id"], caption=data.get("caption",""))
        elif data["type"] == "audio":
            await update.message.reply_audio(data["file_id"], caption=data.get("caption",""))
        else:
            await update.message.reply_document(data["file_id"], caption=data.get("caption",""))
        await asyncio.sleep(5)
        try: await msg.delete()
        except: pass
    except:
        await update.message.reply_text("ফাইল পাঠাতে সমস্যা হইছে।")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    if context.args and context.args[0].startswith("ref_"):
        ref_id = context.args[0].replace("ref_", "")
        if ref_id != uid and uid not in db["users"]:
            db["refs"][ref_id] = db["refs"].get(ref_id, 0) + 1
            db["users"][uid] = {"ref_by": ref_id}
            save_db(db)
            try: await context.bot.send_message(ref_id, f"🎉 নতুন রেফার! এখন মোট: {db['refs'][ref_id]} টা")
            except: pass
    if uid not in db["users"]:
        db["users"][uid] = {}
        save_db(db)
    if context.args and context.args[0].startswith("file_"):
        code = context.args[0].replace("file_", "")
        context.user_data["pending_file"] = code
        ok = await check_all(update, context)
        if ok:
            await send_stored_file(update, context, code)
        else:
            await update.message.reply_text("👋 স্বাগতম RH FiLE STORE এ!\n\nফাইল পাইতে প্রথমে নিচের সবগুলোতে জয়েন করুন, তারপর Verify চাপুন।\n\nDeveloper by RH Hacker", reply_markup=main_menu())
        return
    ok = await check_all(update, context)
    if ok:
        await update.message.reply_text("👋 আপনি ভেরিফাই করা আছেন।\nফাইল পাইতে ফাইলের লিংকে চাপ দিন।", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔗 রেফার", callback_data="refer"), InlineKeyboardButton("🏆 টপ রেফার", callback_data="top")]]))
    else:
        await update.message.reply_text("👋 স্বাগতম RH FiLE STORE এ!\n\nপ্রথমে নিচের সবগুলোতে জয়েন করুন, তারপর Verify চাপুন।\n\nDeveloper by RH Hacker", reply_markup=main_menu())

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = str(q.from_user.id)
    if q.data == "verify":
        ok = await check_all(update, context)
        if ok:
            try: await q.message.delete()
            except: pass
            code = context.user_data.get("pending_file")
            if code:
                data = db["files"].get(code)
                if data:
                    msg = await q.message.reply_text("✅ ভেরিফাই সফল! ফাইল পাঠাচ্ছি...")
                    try:
                        if data["type"] == "photo": await q.message.reply_photo(data["file_id"], caption=data.get("caption",""))
                        elif data["type"] == "video": await q.message.reply_video(data["file_id"], caption=data.get("caption",""))
                        elif data["type"] == "audio": await q.message.reply_audio(data["file_id"], caption=data.get("caption",""))
                        else: await q.message.reply_document(data["file_id"], caption=data.get("caption",""))
                        await asyncio.sleep(5)
                        try: await msg.delete()
                        except: pass
                    except: await q.message.reply_text("ফাইল পাঠাতে সমস্যা হইছে।")
                    return
            await q.message.reply_text("✅ ভেরিফাই সফল!\nএখন ফাইলের লিংকে চাপ দিন।", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔗 রেফার", callback_data="refer"), InlineKeyboardButton("🏆 টপ রেফার", callback_data="top")]]))
        else:
            await q.message.reply_text("❌ এখনো সব চ্যানেলে জয়েন করেন নাই।\nআবার ৩টা চ্যানেলে জয়েন করে Verify চাপুন।", reply_markup=main_menu())
    elif q.data == "refer":
        try:
            me = await context.bot.get_me()
            username = me.username
        except: username = "rh_file_store_bot"
        link = f"https://t.me/{username}?start=ref_{uid}"
        total = db["refs"].get(uid, 0)
        await q.message.reply_text(f"🔗 আপনার রেফার লিংক:\n{link}\n\nআপনার মোট রেফার: {total} টা\n৭টা রেফার হইলে ৩ দিনের VIP চালু হবে।")
    elif q.data == "top":
        top = sorted(db["refs"].items(), key=lambda x: x[1], reverse=True)[:10]
        txt = "🏆 টপ রেফার:\n\n"
        for i, (u, c) in enumerate(top, 1):
            txt += f"{i}. {u} - {c} টা\n"
        if not top: txt += "এখনো কেউ রেফার করে নাই।"
        await q.message.reply_text(txt)

app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO, handle_file))
app.run_polling()
