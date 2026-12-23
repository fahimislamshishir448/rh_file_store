import json, os, uuid, time
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# ===== RH FILE STORES - @rhlikebot =====
BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = 8901630372

CHANNELS = [
    "@rhregionhacker",
    -1005916948342,
    -1005902625851,
]
CHANNEL_LINKS = [
    "https://t.me/rhregionhacker",
    "https://t.me/+PIilmkxpygw5MzVl",
    "https://t.me/+Nxo5iQ_neM5jYTQ1",
]
FB_LINK = "https://www.facebook.com/profile.php?id=61597096690140"
REFER_POINT = 1
# =========================================

DB_FILE = "files.json"
USERS_FILE = "users.json"
for f in [DB_FILE, USERS_FILE]:
    if not os.path.exists(f):
        with open(f, "w") as f2: json.dump({}, f2)

def load_db(): return json.load(open(DB_FILE))
def save_db(d): json.dump(d, open(DB_FILE, "w"))
def load_users(): return json.load(open(USERS_FILE))
def save_users(d): json.dump(d, open(USERS_FILE, "w"))

def join_keyboard():
    btns = []
    for i, link in enumerate(CHANNEL_LINKS, 1):
        btns.append([InlineKeyboardButton(f"📢 চ্যানেল {i} জয়েন করুন", url=link)])
    btns.append([InlineKeyboardButton("👍 ফেসবুক পেজ ফলো করুন", url=FB_LINK)])
    btns.append([InlineKeyboardButton("✅ Verify করুন", callback_data="verify")])
    return InlineKeyboardMarkup(btns)

async def check_joined(bot, user_id):
    for ch in CHANNELS:
        try:
            m = await bot.get_chat_member(ch, user_id)
            if m.status in ['left', 'kicked']:
                return False, ch
        except: return False, ch
    return True, None

def get_vip_text(vip_until):
    if not vip_until or time.time() > vip_until: return None
    left = vip_until - time.time()
    days = int(left // 86400)
    if days >= 2: return "✅ ৩ দিনের অটো লাইক চালু হয়েছে!\n⏳ আর ৩ দিন সময় আছে"
    elif days == 1: return "✅ অটো লাইক চলছে!\n⏳ আর ২ দিন সময় আছে"
    else: return "✅ অটো লাইক চলছে!\n⏳ আর ১ দিন সময় আছে (আজকেই শেষ)"

async def check_and_give_vip(user_id, context):
    users = load_users(); uid = str(user_id); u = users.get(uid)
    if not u: return
    vip_count = u.get("vip_count", 0)
    need = (vip_count + 1) * 7
    if u.get("referrals", 0) >= need:
        if u.get("vip_until", 0) > time.time(): return
        vip_until = (datetime.now() + timedelta(days=3)).timestamp()
        u["vip_until"] = vip_until; u["vip_count"] = vip_count + 1
        save_users(users)
        await context.bot.send_message(user_id,
            f"🎉🎉 অভিনন্দন {u.get('name','')}!\n\n"
            f"আপনি {need}টা রেফার সম্পন্ন করেছেন!\n\n"
            f"✅ **৩ দিনের অটো লাইক চালু হয়েছে!**\n"
            f"📅 শেষ হবে: {datetime.fromtimestamp(vip_until).strftime('%d %B, %I:%M %p')}\n\n"
            f"আপনার পোস্টের লিংকটা অ্যাডমিনকে পাঠান, অ্যাডমিন ৩ দিন লাইক পাঠিয়ে দিবে।\n\n"
            f"স্ট্যাটাস দেখতে: /vip")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; users = load_users(); uid = str(user.id); args = context.args
    if uid not in users:
        users[uid] = {"name": user.first_name, "points": 0, "referrals": 0, "referred_by": None, "verified": False, "vip_count": 0, "vip_until": 0}
        ref_id = None
        for a in args:
            if a.startswith("ref_"): ref_id = a.replace("ref_", "")
        if ref_id and ref_id != uid and ref_id in users:
            users[uid]["referred_by"] = ref_id
        save_users(users)
    if not args or (len(args)==1 and args[0].startswith("ref_")):
        bot_user = (await context.bot.get_me()).username
        my_link = f"https://t.me/{bot_user}?start=ref_{user.id}"
        await update.message.reply_text(
            f"👋 স্বাগতম RH FILE STORES এ!\n\n📁 এখানে পাবেন সকল প্রিমিয়াম APK, ভিডিও আর লিংক একদম ফ্রিতে।\n\n🎁 রেফার অফার:\nপ্রতিটা রেফারে ১ পয়েন্ট।\n৭টা রেফার করলেই ৩ দিনের অটো লাইক VIP! 👑\n\n🔗 আপনার রেফার লিংক:\n`{my_link}`\n\nকমান্ড:\n/myref - আমার রেফার লিংক\n/mypoints - আমার পয়েন্ট\n/vip - VIP স্ট্যাটাস\n/leaderboard - টপ রেফারার",
            parse_mode="Markdown")
        return
    file_code = None
    for a in args:
        if a.startswith("file_"): file_code = a.replace("file_", "")
    if file_code:
        context.user_data['want_file'] = file_code
        await update.message.reply_text("👋 RH FILE STORES এ স্বাগতম!\n\n📁 ফাইল পেতে নিচে Verify করুন।\n\n⚠️ আগে ৩টা চ্যানেল জয়েন আছে কিনা চেক করে নিবেন।", reply_markup=join_keyboard())

async def verify_btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query; await query.answer()
    user_id = str(query.from_user.id); users = load_users()
    ok, missing = await check_joined(context.bot, int(user_id))
    if not ok:
        await query.answer(f"❌ আপনি এখনো সব চ্যানেল জয়েন করেন নাই!", show_alert=True); return
    if user_id in users and not users[user_id].get("verified"):
        users[user_id]["verified"] = True
        ref_by = users[user_id].get("referred_by")
        if ref_by and ref_by in users:
            users[ref_by]["points"] += REFER_POINT; users[ref_by]["referrals"] += 1
            save_users(users)
            try: await context.bot.send_message(int(ref_by), f"🎉 আপনার লিংক থেকে {query.from_user.first_name} জয়েন করেছে।\nআপনি পেলেন +{REFER_POINT} পয়েন্ট। মোট: {users[ref_by]['points']}")
            except: pass
            await check_and_give_vip(ref_by, context)
        save_users(users)
    await query.message.edit_text("✅ ভেরিফাই সফল! ধন্যবাদ RH FILE STORES এর সাথে থাকার জন্য।\nফাইল পাঠাচ্ছি...")
    file_code = context.user_data.get('want_file')
    if file_code: await send_file_from_query(query, context, file_code)

async def myref(update, context):
    bot_user = (await context.bot.get_me()).username
    link = f"https://t.me/{bot_user}?start=ref_{update.effective_user.id}"
    await update.message.reply_text(f"🔗 RH FILE STORES - আপনার রেফার লিংক:\n`{link}`", parse_mode="Markdown")
async def mypoints(update, context):
    users = load_users(); u = users.get(str(update.effective_user.id), {"points":0,"referrals":0})
    await update.message.reply_text(f"⭐ আপনার পয়েন্ট: {u['points']}\n👥 মোট রেফার: {u['referrals']}\n🎯 ৭টা হলেই ৩ দিনের VIP!")
async def vip_status(update, context):
    users = load_users(); u = users.get(str(update.effective_user.id), {})
    vip_until = u.get("vip_until", 0)
    if not vip_until or time.time() > vip_until:
        need = (u.get("vip_count",0)+1)*7; left = need - u.get("referrals",0)
        await update.message.reply_text(f"❌ আপনার VIP চালু নাই।\n👥 রেফার: {u.get('referrals',0)}\n🎯 পরের VIP এর জন্য আরো {left}টা রেফার লাগবে।\n\nলিংক: /myref"); return
    await update.message.reply_text(f"{get_vip_text(vip_until)}\n\n📅 শেষ: {datetime.fromtimestamp(vip_until).strftime('%d %B, %I:%M %p')}\nআপনার লিংক অ্যাডমিনকে পাঠিয়ে দিন।")
async def leaderboard(update, context):
    users = load_users(); top = sorted(users.items(), key=lambda x: x[1].get("points",0), reverse=True)[:10]
    txt = "🏆 RH FILE STORES - টপ ১০ রেফারার:\n\n"
    for i,(uid,d) in enumerate(top,1): txt += f"{i}. {d.get('name','User')} - {d.get('points',0)} পয়েন্ট ({d.get('referrals',0)} জন)\n"
    await update.message.reply_text(txt)
async def viplist(update, context):
    if update.effective_user.id != ADMIN_ID: return
    users = load_users(); txt = "👑 VIP চলছে যাদের (লাইক পাঠাতে হবে):\n\n"; found=False
    for uid,u in users.items():
        if u.get("vip_until",0) > time.time():
            found=True; left=int((u["vip_until"]-time.time())//86400)+1
            txt+=f"👤 {u.get('name')} - ID: `{uid}` - আর {left} দিন বাকি\n"
    if not found: txt="এখন কারো VIP চালু নাই।"
    await update.message.reply_text(txt, parse_mode="Markdown")

async def send_file(update, context, file_code):
    db=load_db()
    if file_code not in db: await update.message.reply_text("❌ ফাইল পাওয়া যায়নি।"); return
    await send_by_type(update.message, db[file_code])
async def send_file_from_query(query, context, file_code):
    db=load_db()
    if file_code not in db: return
    data=db[file_code]; chat_id=query.message.chat_id
    if data['type']=='document': await context.bot.send_document(chat_id, data['file_id'], caption=data.get('caption',''))
    elif data['type']=='video': await context.bot.send_video(chat_id, data['file_id'], caption=data.get('caption',''))
    elif data['type']=='photo': await context.bot.send_photo(chat_id, data['file_id'], caption=data.get('caption',''))
    elif data['type']=='text': await context.bot.send_message(chat_id, data['text'])
async def send_by_type(message, data):
    if data['type']=='document': await message.reply_document(data['file_id'], caption=data.get('caption',''))
    elif data['type']=='video': await message.reply_video(data['file_id'], caption=data.get('caption',''))
    elif data['type']=='photo': await message.reply_photo(data['file_id'], caption=data.get('caption',''))
    elif data['type']=='text': await message.reply_text(data['text'])
async def admin_upload(update, context):
    if update.effective_user.id != ADMIN_ID: return
    db=load_db(); code=str(uuid.uuid4())[:8]; msg=update.message; data={"caption":msg.caption or ""}
    if msg.document: data.update({"type":"document","file_id":msg.document.file_id})
    elif msg.video: data.update({"type":"video","file_id":msg.video.file_id})
    elif msg.photo: data.update({"type":"photo","file_id":msg.photo[-1].file_id})
    elif msg.text and not msg.text.startswith("/"): data.update({"type":"text","text":msg.text})
    else: return
    db[code]=data; save_db(db)
    bot_username=(await context.bot.get_me()).username
    link=f"https://t.me/{bot_username}?start=file_{code}"
    await msg.reply_text(f"✅ RH FILE STORES - সেভ হয়েছে!\n\n🔗 লিংক:\n`{link}`", parse_mode="Markdown")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myref", myref))
    app.add_handler(CommandHandler("mypoints", mypoints))
    app.add_handler(CommandHandler("vip", vip_status))
    app.add_handler(CommandHandler("leaderboard", leaderboard))
    app.add_handler(CommandHandler("viplist", viplist))
    app.add_handler(CallbackQueryHandler(verify_btn, pattern="verify"))
    app.add_handler(MessageHandler(filters.ATTACHMENT | filters.TEXT & ~filters.COMMAND, admin_upload))
    print("RH FILE STORES Bot Running...")
    app.run_polling()
if __name__ == "__main__": main()
