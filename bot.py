import os, json, asyncio, random, string, time, requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.getenv("BOT_TOKEN")
FACEBOOK_URL = os.getenv("FACEBOOK_URL", "https://www.facebook.com/profile.php?id=61597096690140")
CH1 = os.getenv("CHANNEL_1", "@rhlikebot")
CH2 = os.getenv("CHANNEL_2", "-1005916948342")
CH3 = os.getenv("CHANNEL_3", "@rhregionhacker")
CHANNELS = [CH1, CH2, CH3]

BIN_ID = "6b2c298220bef432c7420024"
API_KEY = "$2a$10$9.bMPtTAbLy6HAnOZ7lqJuwify6WCy39bBnO4ONCShfD5JuTFIdba"
HEADERS = {"X-Master-Key": API_KEY, "Content-Type": "application/json"}

def load_db():
    try:
        r = requests.get(f"https://api.jsonbin.io/v3/b/{BIN_ID}/latest", headers={"X-Master-Key": API_KEY}, timeout=10)
        data = r.json().get("record", {})
        if not isinstance(data, dict): return {"users":{}, "refs":{}, "files":{}}
        if "users" not in data: data["users"] = {}
        if "refs" not in data: data["refs"] = {}
        if "files" not in data: data["files"] = {}
        return data
    except:
        try:
            with open("db.json") as f: return json.load(f)
        except: return {"users":{}, "refs":{}, "files":{}}
def save_db(db):
    try:
        requests.put(f"https://api.jsonbin.io/v3/b/{BIN_ID}", headers=HEADERS, json=db, timeout=10)
    except: pass
    try:
        with open("db.json","w") as f: json.dump(db,f)
    except: pass
db = load_db()
if "files" not in db: db["files"] = {}
if "refs" not in db: db["refs"] = {}

RESTORE = {
    "rhceorafi": (11, 4),
    "rhzonepusher": (0, 0),
    "maraj1122": (0, 0),
    "itsrakib975": (0, 0),
}
RESTORE_BY_NAME = {
    "Md": (2, 2),
}

def get_user(uid):
    if uid not in db["users"]:
        db["users"][uid] = {"points":0, "refs":0, "vip_until":0, "name":"", "username":"", "restored": False}
    u = db["users"][uid]
    if "points" not in u: u["points"] = u.get("refs",0)
    if "refs" not in u: u["refs"] = 0
    if "vip_until" not in u: u["vip_until"] = 0
    if "name" not in u: u["name"] = ""
    if "username" not in u: u["username"] = ""
    if "restored" not in u: u["restored"] = False
    return u

def try_restore(uid):
    u = get_user(uid)
    if u.get("restored"):
        return
    username = (u.get("username") or "").lower()
    name = u.get("name") or ""
    if username in RESTORE:
        refs, points = RESTORE[username]
        if username == "rhceorafi":
            u["refs"] = 11
            u["points"] = 4
            if u.get("vip_until",0) < int(time.time()):
                u["vip_until"] = int(time.time()) + (3*24*3600)
        else:
            u["refs"] = refs
            u["points"] = points
        u["restored"] = True
        db["refs"][uid] = u["refs"]
        save_db(db)
        return
    if name in RESTORE_BY_NAME:
        refs, points = RESTORE_BY_NAME[name]
        u["refs"] = refs
        u["points"] = points
        u["restored"] = True
        db["refs"][uid] = u["refs"]
        save_db(db)

def display_name(uid, d):
    name = d.get("name","") or ""
    username = d.get("username","") or ""
    if username:
        return f"{name} (@{username})" if name else f"@{username}"
    if name:
        return name
    return uid

BOTTOM = ReplyKeyboardMarkup(
    [[KeyboardButton("🔗 রেফার"), KeyboardButton("🏆 টপ রেফার")]],
    resize_keyboard=True,
    is_persistent=True
)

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

def vip_text(u):
    now = int(time.time())
    if u.get("vip_until",0) > now:
        left = u["vip_until"] - now
        days = left // 86400
        hours = (left % 86400) // 3600
        return f"👑 VIP চালু আছে - বাকি: {days} দিন {hours} ঘন্টা"
    return "❌ VIP চালু নাই"

def refer_text(username, uid):
    u = get_user(uid)
    link = f"https://t.me/{username}?start=ref_{uid}"
    save_db(db)
    return f"🔗 আপনার রেফার লিংক:\n{link}\n\n👤 আপনার রেফার: {u['refs']} টা\n⭐ আপনার পয়েন্ট: {u['points']} পয়েন্ট\n\n{vip_text(u)}\n\n📌 নিয়ম:\n• ১ রেফার = ১ পয়েন্ট\n• ৭ পয়েন্ট হইলেই ৩ দিনের VIP (অটো লাইক) অটো চালু হবে\n• ১৪ রেফার = ৬ দিন VIP\n\nDeveloper by RH CEO RAFI"

def top_text():
    all_users = dict(db["users"])
    for uname, (refs, points) in RESTORE.items():
        found = False
        for uid, d in all_users.items():
            if (d.get("username") or "").lower() == uname:
                found = True
                break
        if not found:
            fake_id = f"restore_{uname}"
            all_users[fake_id] = {"name": uname, "username": uname, "refs": refs, "points": points}
    # Md - টপ ২ - নাম দিয়ে
    found_md = False
    for uid, d in all_users.items():
        if (d.get("name") or "") == "Md":
            found_md = True
            break
    if not found_md:
        all_users["restore_Md"] = {"name": "Md", "username": "", "refs": 2, "points": 2}
    users = sorted(all_users.items(), key=lambda x: x[1].get("refs",0), reverse=True)[:10]
    txt = "🏆 টপ রেফার - প্রতিযোগিতা চলতেছে:\n\n"
    for i, (u_id, d) in enumerate(users, 1):
        name = display_name(u_id, d)
        medal = "🥇" if i==1 else "🥈" if i==2 else "🥉" if i==3 else f"{i}."
        txt += f"{medal} {name} - {d.get('refs',0)} রেফার | {d.get('points',0)} পয়েন্ট\n"
    if not users: txt += "এখনো কেউ রেফার করে নাই।"
    txt += "\n\n🔥 সবচেয়ে বেশি রেফার করলেই ১ নাম্বারে থাকবেন!"
    return txt

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private":
        return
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
    await msg.reply_text(f"✅ ফাইল সেভ হইছে!\n\n🔗 আপনার লিংক:\n{link}\n\nএই লিংকটা কপি করে সবাইকে দেন। লিংকে চাপ দিলে ভেরিফাই করে ফাইল পাবে।\n\nDeveloper by RH CEO RAFI", reply_markup=BOTTOM)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private":
        return
    uid = str(update.effective_user.id)
    u = get_user(uid)
    u["name"] = update.effective_user.first_name or ""
    u["username"] = update.effective_user.username or ""
    try_restore(uid)
    save_db(db)
    if not context.args:
        context.user_data["pending_file"] = None
    if context.args and context.args[0].startswith("ref_"):
        ref_id = context.args[0].replace("ref_", "")
        if ref_id != uid:
            if "ref_by" not in db["users"][uid] or not db["users"][uid].get("counted"):
                db["users"][uid]["ref_by"] = ref_id
                db["users"][uid]["counted"] = True
                ru = get_user(ref_id)
                ru["refs"] += 1
                ru["points"] += 1
                db["refs"][ref_id] = ru["refs"]
                while ru["points"] >= 7:
                    ru["points"] -= 7
                    now = int(time.time())
                    if ru.get("vip_until",0) > now:
                        ru["vip_until"] += (3*24*3600)
                    else:
                        ru["vip_until"] = now + (3*24*3600)
                    try: await context.bot.send_message(ref_id, f"🎉 অভিনন্দন!\nআপনার ৭ রেফার সম্পূর্ণ হইছে।\n👑 ৩ দিনের VIP (অটো লাইক) চালু / বাড়ানো হইছে!\n{vip_text(ru)}\n⭐ বাকি পয়েন্ট: {ru['points']}\n\nDeveloper by RH CEO RAFI", reply_markup=BOTTOM)
                    except: pass
                if ru["points"] > 0:
                    try: await context.bot.send_message(ref_id, f"🎉 নতুন রেফার! +১ পয়েন্ট\n\n👤 মোট রেফার: {ru['refs']} টা\n⭐ মোট পয়েন্ট: {ru['points']} / ৭\n{vip_text(ru)}", reply_markup=BOTTOM)
                    except: pass
                save_db(db)
    await update.message.reply_text("নিচে 🔗 রেফার / 🏆 টপ রেফার বাটন চলে আসছে।", reply_markup=BOTTOM)
    if context.args and context.args[0].startswith("file_"):
        code = context.args[0].replace("file_", "")
        context.user_data["pending_file"] = code
        await update.message.reply_text("👋 স্বাগতম RH FiLE STORE এ!\n\nফাইল পাইতে প্রথমে নিচের সবগুলোতে জয়েন করুন, তারপর ✅ Verify করুন বাটনে চাপ দিন।\nজয়েন থাকলেও Verify চাপতেই হবে।\n\nDeveloper by RH CEO RAFI", reply_markup=main_menu())
        return
    await update.message.reply_text("👋 স্বাগতম RH FiLE STORE এ!\n\nপ্রথমে নিচের সবগুলোতে জয়েন করুন, তারপর ✅ Verify করুন বাটনে চাপ দিন।\nজয়েন থাকলেও Verify চাপতেই হবে।\n\nDeveloper by RH CEO RAFI", reply_markup=main_menu())

async def handle_bottom(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private":
        return
    text = (update.message.text or "").strip()
    uid = str(update.effective_user.id)
    u = get_user(uid)
    u["name"] = update.effective_user.first_name or ""
    u["username"] = update.effective_user.username or ""
    try_restore(uid)
    save_db(db)
    if text == "🔗 রেফার":
        try:
            me = await context.bot.get_me()
            username = me.username
        except: username = "rh_file_store_bot"
        await update.message.reply_text(refer_text(username, uid), reply_markup=BOTTOM)
    elif text == "🏆 টপ রেফার":
        await update.message.reply_text(top_text(), reply_markup=BOTTOM)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private":
        return
    q = update.callback_query
    await q.answer()
    uid = str(q.from_user.id)
    u = get_user(uid)
    u["name"] = q.from_user.first_name or ""
    u["username"] = q.from_user.username or ""
    try_restore(uid)
    save_db(db)
    if q.data == "menu":
        await q.message.reply_text("👋 স্বাগতম RH FiLE STORE এ!\n\nপ্রথমে নিচের সবগুলোতে জয়েন করুন, তারপর ✅ Verify করুন বাটনে চাপ দিন।\n\nDeveloper by RH CEO RAFI", reply_markup=main_menu())
    elif q.data == "verify":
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
                    await q.message.reply_text("🎉 ফাইল পেয়ে গেছেন!\n\nনিচের বাটন দিয়ে রেফার করে VIP নিন।\n\nDeveloper by RH CEO RAFI", reply_markup=BOTTOM)
                    return
                else:
                    await q.message.reply_text("❌ এই ফাইলটা পাওয়া যায় নাই।")
                    return
            await q.message.reply_text("✅ ভেরিফাই সফল!\nএখন ফাইলের লিংকে চাপ দিন।", reply_markup=BOTTOM)
        else:
            await q.message.reply_text("❌ এখনো সব চ্যানেলে জয়েন করেন নাই।\nআবার ৩টা চ্যানেলে জয়েন করে Verify চাপুন।", reply_markup=main_menu())
    elif q.data == "refer":
        try:
            me = await context.bot.get_me()
            username = me.username
        except: username = "rh_file_store_bot"
        await q.message.reply_text(refer_text(username, uid), reply_markup=BOTTOM)
    elif q.data == "top":
        await q.message.reply_text(top_text(), reply_markup=BOTTOM)

app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start, filters.ChatType.PRIVATE))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT & filters.Regex("^(🔗 রেফার|🏆 টপ রেফার)$") & filters.ChatType.PRIVATE, handle_bottom))
app.add_handler(MessageHandler((filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO) & filters.ChatType.PRIVATE, handle_file))
app.run_polling()
