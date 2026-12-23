import os, time, json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, CallbackQueryHandler, filters

TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = 8901630372

CHANNELS = ["@rhregionhacker", -1005916948342, -1005902625851]
CHANNEL_LINKS = ["https://t.me/rhregionhacker", "https://t.me/+P1ilmkpygW5mZv1", "https://t.me/+Nx5i0_peM5iYTO1"]

# --- পার্মানেন্ট সেভ সিস্টেম ---
DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                d = json.load(f)
                # referrals set আবার বানানো
                for k, v in d.get("users", {}).items():
                    v["referrals"] = set(v.get("referrals", []))
                return d
        except: pass
    return {"files": {}, "users": {}}

def save_data():
    try:
        d = {"files": files, "users": {}}
        for k, v in users.items():
            d["users"][str(k)] = {"referrals": list(v["referrals"]), "premium_until": v["premium_until"], "referred_by": v["referred_by"]}
        with open(DATA_FILE, "w") as f:
            json.dump(d, f)
    except: pass

data = load_data()
files = data["files"]
users = {}
for k, v in data["users"].items():
    users[int(k)] = v
# --- শেষ ---

def get_user(uid):
    if uid not in users:
        users[uid] = {"referrals": set(), "premium_until": 0, "referred_by": None}
    return users[uid]

def is_premium(uid):
    return get_user(uid)["premium_until"] > time.time()

async def is_joined(context, user_id):
    for ch in CHANNELS:
        try:
            m = await context.bot.get_chat_member(ch, user_id)
            if m.status not in ["member", "administrator", "creator"]:
                return False
        except: return False
    return True

def join_keyboard():
    buttons = []
    for i, link in enumerate(CHANNEL_LINKS):
        buttons.append([InlineKeyboardButton(f"📢 Channel {i+1} Join করুন", url=link)])
    buttons.append([InlineKeyboardButton("✅ Verify - আমি Join করছি", callback_data="check_join")])
    return InlineKeyboardMarkup(buttons)

async def start_with_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = user.id
    me = get_user(uid)
    bot_username = (await context.bot.get_me()).username

    if context.args:
        arg = context.args[0]
        if arg.startswith("ref_"):
            try:
                referrer_id = int(arg.replace("ref_", ""))
                if referrer_id != uid and me["referred_by"] is None:
                    me["referred_by"] = referrer_id
                    ref_user = get_user(referrer_id)
                    ref_user["referrals"].add(uid)
                    save_data()
                    count = len(ref_user["referrals"])
                    if count == 7 and not is_premium(referrer_id):
                        ref_user["premium_until"] = time.time() + (3 * 24 * 60 * 60)
                        save_data()
                        try: await context.bot.send_message(referrer_id, "🎉 অভিনন্দন! আপনার ৭টা Refer হয়ে গেছে!\n\n🔥 আপনার **৩ দিনের Auto Like** চালু হয়ে গেছে!")
                        except: pass
                    else:
                        try: await context.bot.send_message(referrer_id, f"👥 নতুন Refer! এখন মোট: {count}/7\nআর {7-count} জন হলেই ৩ দিনের Auto Like পাবেন!")
                        except: pass
            except: pass
        elif arg.isdigit():
            if not await is_joined(context, uid):
                await update.message.reply_text("⚠️ ফাইল পেতে হলে আগে সব চ্যানেলে Join করতে হবে!", reply_markup=join_keyboard())
                return
            file_id = files.get(arg)
            if file_id:
                await update.message.reply_document(document=file_id, caption=f"ফাইল কোড: {arg}")
                return

    if not await is_joined(context, uid):
        await update.message.reply_text("⚠️ ফাইল পেতে হলে আগে নিচের সব চ্যানেলে Join করতে হবে!\n\nJoin করে ✅ Verify বাটনে চাপ দিন.", reply_markup=join_keyboard())
        return
    premium_text = ""
    if is_premium(uid):
        left = datetime.fromtimestamp(me["premium_until"]).strftime("%d/%m %I:%M %p")
        premium_text = f"\n\n🔥 Auto Like চালু আছে! শেষ হবে: {left}"
    save_data()
    await update.message.reply_text(f"Hi {user.first_name}! ✅ আপনি Verified.{premium_text}\n\n📁 ফাইল পাঠালে আমি লিংক বানিয়ে দিবো।\n👥 /refer - আপনার Refer লিংক দেখুন\n⭐ /premium - আপনার Auto Like স্ট্যাটাস দেখুন\n\nফাইল পেতে: /get <code>")

async def refer_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    me = get_user(uid)
    bot_username = (await context.bot.get_me()).username
    count = len(me["referrals"])
    link = f"https://t.me/{bot_username}?start=ref_{uid}"
    await update.message.reply_text(f"👥 **আপনার Refer লিংক:**\n{link}\n\n📊 আপনার Refer: {count}/7\n\n৭ জন Refer করলেই **৩ দিনের Auto Like** ফ্রি পাবেন!")

async def premium_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    me = get_user(uid)
    if is_premium(uid):
        left = datetime.fromtimestamp(me["premium_until"]).strftime("%d/%m %I:%M %p")
        await update.message.reply_text(f"🔥 আপনার Auto Like চালু আছে!\nশেষ হবে: {left}")
    else:
        await update.message.reply_text(f"❌ আপনার Auto Like চালু নাই।\nআপনার Refer: {len(me['referrals'])}/7\n৭টা Refer করলেই ৩ দিনের Auto Like পাবেন।\nদেখতে: /refer")

async def check_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    if await is_joined(context, uid):
        await query.edit_message_text("✅ Verify হয়ে গেছে!\n\nএখন আমাকে ফাইল পাঠান, আমি লিংক বানিয়ে দিবো।\nRefer লিংক পেতে: /refer লিখুন")
    else:
        await query.answer("❌ এখনো সব চ্যানেলে Join করেন নাই!", show_alert=True)

async def save_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not await is_joined(context, uid):
        await update.message.reply_text("⚠️ আগে সব চ্যানেলে Join করে Verify করতে হবে!", reply_markup=join_keyboard())
        return
    msg = update.message
    file_id = None
    file_name = "file"
    if msg.document:
        file_id = msg.document.file_id
        file_name = msg.document.file_name or "file"
    elif msg.photo:
        file_id = msg.photo[-1].file_id
        file_name = "photo.jpg"
    elif msg.video:
        file_id = msg.video.file_id
        file_name = "video.mp4"
    elif msg.audio:
        file_id = msg.audio.file_id
        file_name = "audio.mp3"
    else:
        await msg.reply_text("এই ধরনের ফাইল সাপোর্ট করে না।")
        return
    code = str(len(files) + 1)
    files[code] = file_id
    save_data()
    bot_username = (await context.bot.get_me()).username
    await msg.reply_text(f"✅ সেভ হইছে! (এখন আর মুছবে না)\n\nফাইল: {file_name}\nকোড: {code}\nলিংক: https://t.me/{bot_username}?start={code}")

async def get_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not await is_joined(context, uid):
        await update.message.reply_text("⚠️ ফাইল পেতে হলে আগে সব চ্যানেলে Join করে Verify করতে হবে!", reply_markup=join_keyboard())
        return
    if not context.args:
        await update.message.reply_text("ব্যবহার: /get <code>\nযেমন: /get 1")
        return
    code = context.args[0]
    file_id = files.get(code)
    if not file_id:
        await update.message.reply_text("এই কোডে কোনো ফাইল পাওয়া যায়নি।")
        return
    await update.message.reply_document(document=file_id, caption=f"ফাইল কোড: {code}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start_with_code))
    app.add_handler(CommandHandler("get", get_file))
    app.add_handler(CommandHandler("refer", refer_cmd))
    app.add_handler(CommandHandler("premium", premium_cmd))
    app.add_handler(CallbackQueryHandler(check_join_callback, pattern="check_join"))
    app.add_handler(MessageHandler(filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO, save_file))
    print("Bot is running...")
    app.run_polling()
