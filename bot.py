python
import os, random, string, time, requests, re, threading, asyncio, copy
from datetime import datetime, timezone, timedelta
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, ChatPermissions, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID", "")
ADMIN_USERNAME = "rhceorafi"
FACEBOOK_URL = os.getenv("FACEBOOK_URL", "https://www.facebook.com/profile.php?id=61597096690140")
CHANNELS = [os.getenv("CHANNEL_1", "@rhlikebot"), os.getenv("CHANNEL_2", "-1005916948342"), os.getenv("CHANNEL_3", "@rhregionhacker")]
BIN_ID = "6b2c298220bef432c7420024"
API_KEY = "$2a$10$9.bMPtTAbLy6HAnOZ7lqJuwify6WCy39bBnO4ONCShfD5JuTFIdba"
HEADERS = {"X-Master-Key": API_KEY, "Content-Type": "application/json", "X-Bin-Versioning": "false"}
DB_OK = False
LAST_REFRESH = 0
BOT_USERNAME = ""
FLAG_LOCK = threading.Lock()
SAVE_RUNNING = False
SAVE_AGAIN = False
db = {"users":{}, "refs":{}, "files":{}, "setup_videos":{}, "passwords":{}, "_v":0}
PENDING = {}
LAST_GALI = {}
PINNED_TEXT = "📌 যা লাগবে, সব পিন করা আছে! 📌\n\n🎬 সেটাপ ভিডিও, 📁 ফাইল, 🔑 পাসওয়ার্ড / Key\nযেইটাই লাগুক, সবকিছু ᎡНܔরি্ঁজঁন্ঁ᚛হ্যা্ঁকা্ঁর্ঁ মেইন চ্যানেলে পিন করা আছে।\n\n👉 চ্যানেলে গিয়ে পিন করা পোস্টে যেইটা লাগবে, ওইটায় চাপ দিন\n👉 বটে গিয়ে সবগুলো চ্যানেলে জয়েন করুন\n👉 ফেসবুক পেজটা ফলো করুন\n👉 তারপর ✅ Verify বাটনে চাপ দিন\n\n🎉 তাহলেই আপনার কাঙ্ক্ষিত জিনিসটা পেয়ে যাবেন ইনশাআল্লাহ!\n\n📢 মেইন চ্যানেল: https://t.me/rhregionhacker\n\nDeveloper by RH CEO RAFI"
VERIFY_TEXT = "✅ ভেরিফাই সফল হইছে! 🎉\n\n🎬 আগে নিচের লিংকে চাপ দিয়ে ছোট্ট সেটাপ ভিডিওটা পুরা মন দিয়ে দেখে নিন, তাড়াহুড়া কইরেন না।\n👉 ভিডিও: https://t.me/rhregionhacker/1335\n\n📌 তারপর ভিডিওতে যেইভাবে দেখানো হইছে, ঠিক ওইভাবেই একটা একটা করে করেন।\n📁 এরপর মেইন চ্যানেলের উপরেই পিন করা সব লিস্ট আছে, ওইখান থেকে আপনার যেইটা দরকার, ওইটা নিয়ে নিন।\n❓ কোনো জায়গায় আটকায় গেলে গ্রুপে জিজ্ঞেস করেন, সাহায্য করা হবে ইনশাআল্লাহ।\n\n📢 মেইন চ্যানেল: https://t.me/rhregionhacker\n\nDeveloper by RH CEO RAFI"

async def get_username(context):
    global BOT_USERNAME
    if BOT_USERNAME:
        return BOT_USERNAME
    try:
        BOT_USERNAME = (await context.bot.get_me()).username
    except:
        BOT_USERNAME = "rh_file_store_bot"
    return BOT_USERNAME

def refresh_db(force=False):
    global DB_OK, db, LAST_REFRESH
    if DB_OK and not force:
        return True
    for i in range(3):
        try:
            r = requests.get(f"https://api.jsonbin.io/v3/b/{BIN_ID}/latest", headers={"X-Master-Key": API_KEY, "X-Bin-Meta": "false", "Cache-Control": "no-cache"}, params={"v": int(time.time())}, timeout=15)
            print("LOAD V5", r.status_code, flush=True)
            if r.status_code == 200:
                data = r.json()
                if "record" in data: data = data["record"]
                if isinstance(data, dict) and "users" in data:
                    data.setdefault("refs", {}); data.setdefault("files", {})
                    data.setdefault("setup_videos", {}); data.setdefault("passwords", {}); data.setdefault("_v", 0)
                    if not isinstance(data["setup_videos"], dict): data["setup_videos"] = {}
                    if "file_id" in data["setup_videos"]:
                        data["setup_videos"] = {}
                    if not isinstance(data["passwords"], dict): data["passwords"] = {}
                    if data.get("_v", 0) < db.get("_v", 0):
                        print("OLD DB IGNORED", data.get("_v"), db.get("_v"), flush=True)
                        DB_OK = True; LAST_REFRESH = time.time(); return True
                    for k, v in db.get("passwords", {}).items(): data["passwords"].setdefault(k, v)
                    for k, v in db.get("setup_videos", {}).items(): data["setup_videos"].setdefault(k, v)
                    for k, v in db.get("files", {}).items(): data["files"].setdefault(k, v)
                    db = data; DB_OK = True; LAST_REFRESH = time.time(); return True
        except Exception as e: print("LOAD ERR", e, flush=True)
        time.sleep(1)
    if db.get("users"):
        DB_OK = True
        return True
    DB_OK = False
    return False

def save_db():
    global LAST_REFRESH
    if not DB_OK: return False
    try:
        db["_v"] = db.get("_v", 0) + 1
        snapshot = copy.deepcopy(db)
    except Exception as e:
        print("SNAPSHOT ERR", e, flush=True)
        return False
    for i in range(3):
        try:
            r = requests.put(f"https://api.jsonbin.io/v3/b/{BIN_ID}", headers=HEADERS, json=snapshot, timeout=15)
            print("SAVE", r.status_code, snapshot["_v"], flush=True)
            if r.status_code == 200:
                LAST_REFRESH = time.time(); return True
        except Exception as e: print("SAVE ERR", e, flush=True)
        time.sleep(1)
    return False

def _save_worker():
    global SAVE_RUNNING, SAVE_AGAIN
    while True:
        save_db()
        with FLAG_LOCK:
            if SAVE_AGAIN:
                SAVE_AGAIN = False
                continue
            SAVE_RUNNING = False
            return

def queue_save():
    global SAVE_RUNNING, SAVE_AGAIN
    with FLAG_LOCK:
        if SAVE_RUNNING:
            SAVE_AGAIN = True
            return
        SAVE_RUNNING = True
    threading.Thread(target=_save_worker, daemon=True).start()

try:
    vr = requests.get(f"https://api.jsonbin.io/v3/b/{BIN_ID}/versions", headers={"X-Master-Key": API_KEY}, timeout=15)
    print("VERSIONS CHECK", vr.status_code, vr.text[:3000], flush=True)
except Exception as e:
    print("VERSIONS ERR", e, flush=True)

if not refresh_db(force=True):
    print("DB LOAD FAIL, BOT STOPPED TO PROTECT DATA", flush=True)
    raise SystemExit(1)
print("DB LOADED users=", len(db.get("users", {})), "files=", len(db.get("files", {})), flush=True)
RESTORE = {"rhceorafi": (11, 4), "rhzonepusher": (0, 0), "maraj1122": (0, 0), "itsrakib975": (0, 0)}
RESTORE_BY_NAME = {"Md": (2, 2)}

def get_user(uid):
    if uid not in db["users"]:
        db["users"][uid] = {"points":0, "refs":0, "vip_until":0, "name":"", "username":"", "restored":False, "pending_file":None, "verified_once":False, "ff_uid":"", "waiting_uid":False}
    u = db["users"][uid]
    for k, v in [("points",0),("refs",0),("vip_until",0),("name",""),("username",""),("restored",False),("pending_file",None),("verified_once",False),("ff_uid",""),("waiting_uid",False)]:
        u.setdefault(k, v)
    return u

def try_restore(uid):
    u = get_user(uid)
    if u.get("restored"): return
    username = (u.get("username") or "").lower(); name = u.get("name") or ""
    if username in RESTORE:
        u["refs"], u["points"] = RESTORE[username]
        if username == "rhceorafi" and u.get("vip_until",0) < int(time.time()):
            u["vip_until"] = int(time.time()) + 3*24*3600
        u["restored"] = True; db["refs"][uid] = u["refs"]
    elif name in RESTORE_BY_NAME:
        u["refs"], u["points"] = RESTORE_BY_NAME[name]
        u["restored"] = True; db["refs"][uid] = u["refs"]

def display_name(uid, d):
    name = d.get("name","") or ""; username = d.get("username","") or ""
    return f"{name} (@{username})" if username and name else f"@{username}" if username else name or uid

def is_admin(user):
    return user and ((user.username or "").lower() == ADMIN_USERNAME or (ADMIN_ID and str(user.id) == ADMIN_ID))

def fmt_date(ts):
    if not ts: return "নাই"
    dt = datetime.fromtimestamp(ts, timezone(timedelta(hours=6)))
    return dt.strftime("%d/%m/%Y %I:%M %p")

def vip_status(d):
    now = int(time.time())
    if d.get("vip_until",0) > now:
        left = d["vip_until"] - now
        return f"👑 VIP আছে, বাকি {left//86400} দিন {(left%86400)//3600} ঘন্টা, মেয়াদ শেষ: {fmt_date(d['vip_until'])}"
    return "❌ VIP নাই"

BOTTOM = ReplyKeyboardMarkup([[KeyboardButton("🔗 রেফার"), KeyboardButton("🏆 টপ রেফার")]], resize_keyboard=True, is_persistent=True)

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👍 ফেসবুক পেজ ফলো করুন", url=FACEBOOK_URL)],
        [InlineKeyboardButton("📢 চ্যানেল ১ জয়েন করুন", url="https://t.me/rhlikebot")],
        [InlineKeyboardButton("📢 চ্যানেল ২ জয়েন করুন", url="https://t.me/+Nxo5iQ_neM5jYTQ1")],
        [InlineKeyboardButton("📢 চ্যানেল ৩ জয়েন করুন", url="https://t.me/rhregionhacker")],
        [InlineKeyboardButton("✅ Verify করুন", callback_data="verify")],
        [InlineKeyboardButton("🔗 রেফার", callback_data="refer"), InlineKeyboardButton("🏆 টপ রেফার", callback_data="top")],
    ])

def admin_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 মোট হিসাব", callback_data="admin_stats")],
        [InlineKeyboardButton("👥 কে কত রেফার করছে", callback_data="admin_users")],
        [InlineKeyboardButton("👑 VIP লিস্ট ও মেয়াদ", callback_data="admin_vips")],
        [InlineKeyboardButton("➕ VIP চালু করুন", callback_data="admin_give")],
        [InlineKeyboardButton("➖ VIP বন্ধ করুন", callback_data="admin_remove")],
    ])

def stats_text():
    total_refs = sum(d.get("refs",0) for d in db["users"].values())
    vip_count = sum(1 for d in db["users"].values() if d.get("vip_until",0) > int(time.time()))
    return f"📊 Admin Panel\n\n👤 মোট ইউজার: {len(db['users'])} জন\n📁 মোট ফাইল: {len(db['files'])} টা\n🔗 মোট রেফার: {total_refs} টা\n👑 VIP চালু আছে: {vip_count} জনের"

def users_text():
    users = sorted(db["users"].items(), key=lambda x: x[1].get("refs",0), reverse=True)
    if not users: return "👥 এখনো কোনো ইউজার নাই।"
    txt = "👥 কে কত রেফার করছে:\n\n"
    for i, (u_id, d) in enumerate(users[:30], 1):
        txt += f"{i}. {display_name(u_id, d)}\n   🔗 রেফার: {d.get('refs',0)} টা | ⭐ পয়েন্ট: {d.get('points',0)}\n   {vip_status(d)}\n   🎮 ফ্রি ফায়ার UID: {d.get('ff_uid') or 'দেওয়া হয় নাই'}\n   🆔 ID: {u_id}\n\n"
    if len(users) > 30: txt += f"...আরো {len(users)-30} জন আছে"
    return txt

def vips_text():
    now = int(time.time())
    vips = [(u_id, d) for u_id, d in db["users"].items() if d.get("vip_until",0) > now]
    vips.sort(key=lambda x: x[1].get("vip_until",0))
    if not vips: return "👑 এখন কারো VIP চালু নাই।"
    txt = "👑 VIP লিস্ট ও মেয়াদ:\n\n"
    for i, (u_id, d) in enumerate(vips, 1):
        txt += f"{i}. {display_name(u_id, d)}\n   {vip_status(d)}\n   🎮 ফ্রি ফায়ার UID: {d.get('ff_uid') or 'দেওয়া হয় নাই'}\n   🔗 রেফার: {d.get('refs',0)} টা | 🆔 ID: {u_id}\n\n"
    return txt

def find_user(target):
    target = target.strip().lstrip("@").lower()
    if target.isdigit():
        return target, get_user(target)
    for u_id, d in db["users"].items():
        if (d.get("username") or "").lower() == target:
            return u_id, d
    return None, None

async def is_group_admin(update, context):
    user = update.effective_user
    if not user: return True
    if is_admin(user): return True
    if update.message and update.message.sender_chat: return True
    try:
        m = await context.bot.get_chat_member(update.effective_chat.id, user.id)
        return m.status in ["creator", "administrator"]
    except:
        return False

def has_link(msg):
    text = (msg.text or msg.caption or "").lower()
    if any(x in text for x in ["t.me/", "telegram.me/", "http://", "https://", "www."]):
        return True
    for e in list(msg.entities or []) + list(msg.caption_entities or []):
        if e.type in ["url", "text_link"]:
            return True
    return False

def is_forward(msg):
    return bool(getattr(msg, "forward_origin", None) or getattr(msg, "forward_from", None) or getattr(msg, "forward_from_chat", None))

def is_inbox_call(text):
    cleaned_all = re.sub(r"[^a-z\u0980-\u09ff]", "", text)
    if "inbox" in cleaned_all or "ইনবক্স" in cleaned_all:
        return True
    for token in text.split():
        cleaned = re.sub(r"[^a-z\u0980-\u09ff]", "", token)
        if cleaned in ["ib", "inbox", "ইনবক্স"]:
            return True
    return bool(re.search(r"\bi[^a-z0-9]*b\b", text))

ALIASES = {"guild": ["guild", "গিল্ড", "gild"], "like": ["like", "লাইক", "laik"], "glory": ["glory", "গ্লোরি", "glori"]}

def detect_kind(text):
    text = text.lower()
    for kind, words in ALIASES.items():
        if any(w in text for w in words):
            return kind
    return None

def is_setup_ask(text):
    text = text.lower()
    return any(x in text for x in ["সেটাপ", "সেটআপ", "setup", "set up", "ভিডিও", "video"])

def is_password_ask(text):
    text = text.lower().strip()
    if text in ["key", "কি", "পাসওয়ার্ড", "পাসওয়ার্ড", "password"]:
        return True
    return any(x in text for x in ["পাসওয়ার্ড", "পাসওয়ার্ড", "password", "passward", "পাস ক", "key কই", "key দাও", "key লাগবে", "কি কই", "কি দাও", "কি লাগবে"])

def is_pinned_ask(text):
    text = text.lower()
    if is_password_ask(text) or is_setup_ask(text) or detect_kind(text):
        return True
    return any(x in text for x in ["ফাইল", "file", "গিল্ড", "লাইক", "গ্লোরি", "guild", "like", "glory", "লাইক বট", "গিল্ড বট", "গ্লোরি বট", "like bot", "guild bot", "glory bot"])

SETUP_CAPTION = "🎬 এই নিন {name} এর সেটাপ ভিডিওটা ❤️\n\n👀 ভালোভাবে পুরা ভিডিওটা মন দিয়ে দেখে নিন, তাড়াহুড়া কইরেন না।\n📌 ভিডিওতে যেইভাবে দেখানো হইছে, ঠিক ওইভাবেই একটা একটা করে করেন, তাহলেই হয়ে যাবে ইনশাআল্লাহ।\n\n❓ তারপরও কোথাও আটকায় গেলে গ্রুপে জিজ্ঞেস করেন, Admin সাহায্য করবে।\n\nDeveloper by RH CEO RAFI"
KIND_NAME = {"guild": "গিল্ড বট", "like": "লাইক বট", "glory": "গ্লোরি বট", "default": "সেটাপ"}

def pending_key(update):
    uid = update.effective_user.id if update.effective_user else 0
    return f"{update.effective_chat.id}:{uid}"

async def send_setup_video(update, context, text, force_kind=None):
    refresh_db()
    videos = db.get("setup_videos", {})
    kind = force_kind or detect_kind(text)
    if not kind:
        PENDING[pending_key(update)] = ("setup", int(time.time()))
        try: await update.message.reply_text("🎬 কোন বটের সেটাপ ভিডিও লাগবে ভাই?\n\n👉 গিল্ড বট\n👉 লাইক বট\n\nশুধু গিল্ড অথবা লাইক লিখলেই হবে।")
        except: pass
        return
    data = videos.get(kind)
    if not data:
        try: await update.message.reply_text(f"🎬 {KIND_NAME.get(kind, kind)} এর সেটাপ ভিডিওটা এখনো বটে দেওয়া হয় নাই।\nAdmin কে বলেন বটের ইনবক্সে setup {kind} ক্যাপশন দিয়ে ভিডিওটা পাঠাতে।")
        except: pass
        return
    caption = SETUP_CAPTION.format(name=KIND_NAME.get(kind, kind))
    try:
        if data.get("type") == "document":
            await update.message.reply_document(data["file_id"], caption=caption)
        else:
            await update.message.reply_video(data["file_id"], caption=caption)
    except:
        try: await update.message.reply_text(caption)
        except: pass

async def send_password(update, context, text, force_kind=None):
    refresh_db()
    passwords = db.get("passwords", {})
    kind = force_kind or detect_kind(text)
    found = kind if kind and kind in passwords else None
    if not found and not kind:
        for name in passwords.keys():
            if name.lower() in text.lower():
                found = name; break
    if not found:
        if kind:
            try: await update.message.reply_text(f"🔑 {KIND_NAME.get(kind, kind)} এর পাসওয়ার্ড / key এখনো বটে সেট করা হয় নাই।\nAdmin কে বলেন বটের ইনবক্সে এইভাবে সেট করতে:\npassword {kind}: পাসওয়ার্ড")
            except: pass
            return
        PENDING[pending_key(update)] = ("password", int(time.time()))
        try: await update.message.reply_text("🔑 কোন বটের পাসওয়ার্ড / key লাগবে ভাই?\n\n👉 গিল্ড বট\n👉 লাইক বট\n\nশুধু গিল্ড অথবা লাইক লিখলেই হবে।")
        except: pass
        return
    try:
        await update.message.reply_text(f"🔑 এই নিন {KIND_NAME.get(found, found)} এর পাসওয়ার্ড / key ❤️\n\n👉 `{passwords[found]}`\n\n📌 উপরেরটায় চাপ দিলেই কপি হয়ে যাবে।\nভালোভাবে বসায় নিন, ভুল কইরেন না।\n\nDeveloper by RH CEO RAFI", parse_mode="Markdown")
    except:
        try: await update.message.reply_text(f"🔑 {KIND_NAME.get(found, found)} এর পাসওয়ার্ড / key: {passwords[found]}")
        except: pass

async def check_pending(update, context, text):
    key = pending_key(update)
    if key not in PENDING:
        return False
    kind = detect_kind(text)
    if not kind:
        return False
    mode, ts = PENDING.pop(key)
    if int(time.time()) - ts > 600:
        return False
    if mode == "setup":
        await send_setup_video(update, context, text, force_kind=kind)
    else:
        await send_password(update, context, text, force_kind=kind)
    return True

async def send_verify_success(message, uid=None):
    refresh_db()
    if uid:
        u = get_user(uid)
        if u.get("verified_once"):
            await message.reply_text("✅ ভেরিফাই সফল!", reply_markup=BOTTOM)
            return
        u["verified_once"] = True
        await message.reply_text(VERIFY_TEXT, reply_markup=BOTTOM)
        queue_save()
        return
    await message.reply_text(VERIFY_TEXT, reply_markup=BOTTOM)

GALI_LIST = [
    "তুই একটা আস্ত গাধা, মাথায় গোবর ছাড়া কিচ্ছু নাই 😂",
    "তোর বুদ্ধি দেখে কাকও হাসে, কা কা করে 😂",
    "তুই হইলি গ্রুপের সবচেয়ে বড় আবাল, সার্টিফিকেট দেওয়া উচিত তোরে 😂",
    "তোর মাথা কি হাঁটুতে নাকি, কিছুই বুঝিস না কেন 😂",
    "তুই একটা পাগল ছাগল, ঘাস খা গিয়া যা 😂",
    "তোরে দেখলে মন চায় ওয়াইফাই বন্ধ করে দেই, এত বিরক্তিকর তুই 😂",
    "তুই হইলি সেই লোক, যারে দেখলে বটও অফলাইন হয়ে যাইতে চায় 😂",
    "তোর বুদ্ধি এত কম, ক্যালকুলেটরও তোরে দেখে এরর দেয় 😂",
    "চুপ থাক তুই, তুই কথা কইলেই গ্রুপের মান সম্মান শেষ 😂",
    "তুই একটা জোকার, সার্কাসে চাকরি নে গিয়া, ভালো ইনকাম হবে 😂",
    "তুই কথা কইলেই মনে হয় রেডিওতে ঝিরঝির শব্দ হইতেছে 😂",
    "তোরে বুঝাইতে গেলে বইও লজ্জা পাইয়া বন্ধ হয়ে যাবে 😂",
    "তুই হইলি গ্রুপের অফিসিয়াল মাথাব্যথা, ওষুধেও কাজ হয় না 😂",
    "তোর মাথায় বুদ্ধি খুঁজতে গিয়া গুগলও হাল ছাইড়া দিছে 😂",
    "তুই এত আবাল, আয়নাও তোরে দেখে মুখ ঘুরায় নেয় 😂",
    "তোরে দেখলেই বুঝা যায়, সবাই মানুষ হইলেও তুই এক্সট্রা 😂",
    "তুই হইলি সেই ছাত্র, যারে মাস্টারও দেখলে ছুটি নেয় 😂",
    "তোর কথা শুনলে ঘুমও পালায়, এত বিরক্তিকর তুই 😂",
    "তুই একটা চলন্ত কমেডি, টিকিট কাইটা দেখা উচিত তোরে 😂",
    "তোর বুদ্ধি এত ধীর, কচ্ছপও তোরে ওভারটেক করে 😂",
    "তুই গ্রুপে আসলেই নেটওয়ার্কও ভয় পাইয়া যায় 😂",
    "তোরে কিছু কইলেই উল্টা বুঝিস, মাথা কি উল্টা লাগানো নাকি 😂",
    "তুই হইলি পাড়ার সেই পাগল, যারে সবাই চিনে কিন্তু কেউ ডাকে না 😂",
    "তোর হাসি দেখলে কান্নাও লজ্জা পায় 😂",
    "তুই এত ফালতু, ফালতু শব্দটাও তোরে দেখে অপমান বোধ করে 😂",
    "তোরে বুদ্ধি দিতে গেলে বুদ্ধিও পালায় যাবে 😂",
    "তুই হইলি গ্রুপের লোডশেডিং, আসলেই সব অন্ধকার 😂",
    "তোর মাথা খালি বইলাই এত শব্দ হয়, ঢোলের মতো 😂",
    "তুই কথা কম ক, গ্রুপের শান্তি বাঁচা 😂",
    "তোরে দেখলে মনে হয়, ভুল করে মানুষ বানায় ফেলছে 😂",
]

async def gali_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type not in ["group", "supergroup"]: return
    if not is_admin(update.effective_user) and not (update.message and update.message.sender_chat): return
    args = list(context.args or [])
    if not args and update.message.text:
        args = update.message.text.split()[1:]
    target_name = None
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        tu = update.message.reply_to_message.from_user
        target_name = f"@{tu.username}" if tu.username else tu.first_name
    elif args:
        target_name = args[0] if args[0].startswith("@") else "@" + args[0]
    if not target_name:
        await update.message.reply_text("😂 কাকে গালি দিবো ভাই?\nকারো মেসেজে রিপ্লাই দিয়ে /gali লিখেন, অথবা /gali @username লিখেন।")
        return
    try: await update.message.delete()
    except: pass
    chat_id = update.effective_chat.id
    choices = [g for g in GALI_LIST if g != LAST_GALI.get(chat_id)]
    gali = random.choice(choices)
    LAST_GALI[chat_id] = gali
    await context.bot.send_message(chat_id, f"🤬 {target_name}\n{gali}")

async def welcome_new(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.new_chat_members: return
    group_name = update.effective_chat.title or "আমাদের"
    refresh_db()
    for member in msg.new_chat_members:
        if member.is_bot: continue
        u = get_user(str(member.id))
        u["name"] = member.first_name or ""; u["username"] = member.username or ""
        name = f"@{member.username}" if member.username else member.first_name
        try:
            await context.bot.send_message(update.effective_chat.id, f"👋 ওয়েলকাম {name} ❤️\n\n🎉 ᎡНܔ CEO᚛RAFI এর {group_name} গ্রুপে স্বাগতম!\n\n📌 গ্রুপের নিয়ম:\n🚫 লিংক / ফরওয়ার্ড করা যাবে না\n🎤 ভয়েসে প্রচার করা যাবে না\n🤝 সবাই মিলে সুন্দর করে আড্ডা দেন\n\nDeveloper by RH CEO RAFI")
        except: pass
    queue_save()

async def group_moderation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or update.effective_chat.type not in ["group", "supergroup"]: return
    user = update.effective_user
    text = (msg.text or msg.caption or "").lower()
    if text and not has_link(msg):
        if is_pinned_ask(text):
            try: await msg.reply_text(PINNED_TEXT)
            except: pass
            return
    if user and not user.is_bot:
        if refresh_db():
            uid = str(user.id)
            is_new = uid not in db["users"]
            u = get_user(uid)
            changed = is_new or u.get("name") != (user.first_name or "") or u.get("username") != (user.username or "")
            u["name"] = user.first_name or ""; u["username"] = user.username or ""
            if changed: queue_save()
    if await is_group_admin(update, context): return
    name = f"@{user.username}" if user and user.username else (user.first_name if user else "ভাই")
    if msg.voice or msg.video_note:
        try: await msg.delete()
        except: pass
        try: await context.bot.send_message(update.effective_chat.id, f"🚫 {name}\nভয়েসে প্রচার করিস কেন,,??\nগ্রুপ কি তোর বাপের,,,,?? 😂")
        except: pass
        return
    if has_link(msg) or is_forward(msg):
        try: await msg.delete()
        except: pass
        try: await context.bot.send_message(update.effective_chat.id, f"🚫 {name}\nগ্রুপে লিংক দিলি কেন,,??\nগ্রুপ কি তোর বাপের,,,,?? 😂")
        except: pass
        return
    if is_inbox_call(text):
        try: await msg.reply_text("⚠️ সাবধান! কেউ কাউকে ইনবক্সে ডাকলে, চিপায় নিয়ে সহবাস করে দিলে অ্যাডমিন দায়ী থাকবে না! তাই সাবধান 😂")
        except: pass

def resolve_target(update, context):
    args = list(context.args or [])
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        tu = update.message.reply_to_message.from_user
        return tu.id, (f"@{tu.username}" if tu.username else tu.first_name), args
    if args:
        found_id, found = find_user(args[0])
        if found_id:
            return int(found_id), display_name(found_id, found), args[1:]
    return None, "", args

async def ban_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type not in ["group", "supergroup"]:
        await update.message.reply_text("❌ /ban গ্রুপের ভিতরে লিখতে হবে।"); return
    if not await is_group_admin(update, context):
        await update.message.reply_text("❌ এইটা শুধু Admin এর জন্য।"); return
    refresh_db()
    target_id, target_name, _ = resolve_target(update, context)
    if not target_id:
        await update.message.reply_text("❌ এই ইউজারকে পাওয়া যায় নাই।\nওর মেসেজে রিপ্লাই দিয়ে /ban লিখেন, তাহলেই হবে।"); return
    try:
        await context.bot.ban_chat_member(update.effective_chat.id, target_id)
        await update.message.reply_text(f"🚫 ব্যান করা হইছে: {target_name}")
    except Exception as e:
        await update.message.reply_text("❌ ব্যান করা যায় নাই। বটকে গ্রুপে Admin করে Ban users পারমিশনটা চালু করেন।")

async def unban_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type not in ["group", "supergroup"]:
        await update.message.reply_text("❌ /unban গ্রুপের ভিতরে লিখতে হবে।"); return
    if not await is_group_admin(update, context):
        await update.message.reply_text("❌ এইটা শুধু Admin এর জন্য।"); return
    refresh_db()
    target_id, target_name, _ = resolve_target(update, context)
    if not target_id:
        await update.message.reply_text("❌ এই ইউজারকে পাওয়া যায় নাই। ID দিয়ে লিখেন: /unban 123456789"); return
    try:
        await context.bot.unban_chat_member(update.effective_chat.id, target_id, only_if_banned=True)
        await update.message.reply_text(f"✅ ব্যান খোলা হইছে: {target_name}")
    except:
        await update.message.reply_text("❌ ব্যান খোলা যায় নাই। বটের Admin পারমিশন চেক করেন।")

async def mute_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type not in ["group", "supergroup"]:
        await update.message.reply_text("❌ /mute গ্রুপের ভিতরে লিখতে হবে।"); return
    if not await is_group_admin(update, context):
        await update.message.reply_text("❌ এইটা শুধু Admin এর জন্য।"); return
    refresh_db()
    args = [a.lower() for a in (context.args or [])]
    off = "off" in args
    seconds = 60
    for a in args:
        if a.isdigit() and len(a) < 10:
            seconds = int(a)
    target_id, target_name, _ = resolve_target(update, context)
    if not target_id:
        await update.message.reply_text("❌ এই ইউজারকে পাওয়া যায় নাই।\nএইভাবে লিখেন: /mute @username 60\nঅথবা ওর মেসেজে রিপ্লাই দিয়ে: /mute 60"); return
    try:
        if off:
            await context.bot.restrict_chat_member(update.effective_chat.id, target_id, permissions=ChatPermissions(can_send_messages=True, can_send_audios=True, can_send_documents=True, can_send_photos=True, can_send_videos=True, can_send_video_notes=True, can_send_voice_notes=True, can_send_polls=True, can_send_other_messages=True, can_add_web_page_previews=True))
            await update.message.reply_text(f"🔊 মিউট ছেড়ে দেওয়া হইছে: {target_name}")
        else:
            if seconds < 30: seconds = 30
            await context.bot.restrict_chat_member(update.effective_chat.id, target_id, permissions=ChatPermissions(can_send_messages=False), until_date=int(time.time()) + seconds)
            await update.message.reply_text(f"🔇 মিউট করা হইছে: {target_name}\n⏰ {seconds} সেকেন্ডের জন্য চুপ থাকবে 😂")
    except:
        await update.message.reply_text("❌ মিউট করা যায় নাই। বটকে গ্রুপে Admin করে Ban users পারমিশনটা চালু করেন।")

async def check_all(update, context):
    async def one(ch):
        try:
            m = await context.bot.get_chat_member(ch, update.effective_user.id)
            return m.status not in ["left", "kicked"]
        except:
            return False
    return all(await asyncio.gather(*[one(ch) for ch in CHANNELS]))

def gen_code():
    while True:
        c = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        if c not in db["files"]: return c

def vip_text(u):
    now = int(time.time())
    if u.get("vip_until",0) > now:
        left = u["vip_until"] - now
        return f"👑 VIP চালু আছে - বাকি: {left//86400} দিন {(left%86400)//3600} ঘন্টা\n📅 মেয়াদ শেষ: {fmt_date(u['vip_until'])}\n🎮 ফ্রি ফায়ার UID: {u.get('ff_uid') or 'দেওয়া হয় নাই'}"
    return "❌ VIP চালু নাই"

def refer_text(username, uid):
    u = get_user(uid)
    return f"🔗 আপনার রেফার লিংক:\nhttps://t.me/{username}?start=ref_{uid}\n\n👤 আপনার রেফার: {u['refs']} টা\n⭐ আপনার পয়েন্ট: {u['points']} পয়েন্ট\n\n{vip_text(u)}\n\n📌 নিয়ম:\n• ১ রেফার = ১ পয়েন্ট\n• ২ পয়েন্ট হইলেই ১ দিনের VIP লাইক অটো চালু হবে\n\nDeveloper by RH CEO RAFI"

def top_text():
    all_users = dict(db["users"])
    for uname, (refs, points) in RESTORE.items():
        if not any((d.get("username") or "").lower() == uname for d in all_users.values()):
            all_users[f"restore_{uname}"] = {"name": uname, "username": uname, "refs": refs, "points": points}
    if not any((d.get("name") or "") == "Md" for d in all_users.values()):
        all_users["restore_Md"] = {"name": "Md", "username": "", "refs": 2, "points": 2}
    users = sorted(all_users.items(), key=lambda x: x[1].get("refs",0), reverse=True)[:10]
    txt = "🏆 টপ রেফার - প্রতিযোগিতা চলতেছে:\n\n"
    for i, (u_id, d) in enumerate(users, 1):
        medal = "🥇" if i==1 else "🥈" if i==2 else "🥉" if i==3 else f"{i}."
        txt += f"{medal} {display_name(u_id, d)} - {d.get('refs',0)} রেফার | {d.get('points',0)} পয়েন্ট\n"
    return txt + "\n\n🔥 সবচেয়ে বেশি রেফার করলেই ১ নাম্বারে থাকবেন!"

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    if not is_admin(update.effective_user):
        await update.message.reply_text("❌ এইটা শুধু Admin এর জন্য।"); return
    refresh_db()
    await update.message.reply_text(stats_text(), reply_markup=admin_menu())

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    refresh_db()
    msg = update.message; file_id = None; file_type = "file"
    if msg.document: file_id, file_type = msg.document.file_id, "document"
    elif msg.photo: file_id, file_type = msg.photo[-1].file_id, "photo"
    elif msg.video: file_id, file_type = msg.video.file_id, "video"
    elif msg.audio: file_id, file_type = msg.audio.file_id, "audio"
    if not file_id: return
    caption = (msg.caption or "").strip().lower()
    if is_admin(update.effective_user) and any(x in caption for x in ["setup", "সেটাপ", "সেটআপ"]):
        kind = detect_kind(caption) or "default"
        if "setup_videos" not in db or not isinstance(db["setup_videos"], dict) or "file_id" in db["setup_videos"]:
            db["setup_videos"] = {}
        db["setup_videos"] = {"file_id": file_id, "type": file_type}
        queue_save()
        await msg.reply_text(f"✅ {KIND_NAME.get(kind, kind)} এর সেটাপ ভিডিও সেভ হইতেছে!", reply_markup=BOTTOM)
        return
    code = gen_code()
    db["files"][code] = {"file_id": file_id, "type": file_type, "caption": msg.caption or ""}
    queue_save()
    username = await get_username(context)
    await msg.reply_text(f"✅ ফাইল সেভ হইতেছে!\n\n🔗 আপনার লিংক:\nhttps://t.me/{username}?start=file_{code}\n\nDeveloper by RH CEO RAFI", reply_markup=BOTTOM)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    refresh_db()
    uid = str(update.effective_user.id)
    is_new = uid not in db["users"]
    u = get_user(uid)
    u["name"] = update.effective_user.first_name or ""; u["username"] = update.effective_user.username or ""
    try_restore(uid)
    arg = context.args[0] if context.args else ""
    print("START V5", uid, arg, flush=True)
    if not arg.startswith("file_"):
        u["verified_once"] = False
    if arg.startswith("ref_"):
        ref_id = arg.replace("ref_", "")
        if ref_id != uid and not u.get("counted"):
            u["ref_by"] = ref_id; u["counted"] = True
            ru = get_user(ref_id); ru["refs"] += 1; ru["points"] += 1; db["refs"][ref_id] = ru["refs"]
            while ru["points"] >= 2:
                ru["points"] -= 2; now = int(time.time())
                ru["vip_until"] = ru["vip_until"] + 1*24*3600 if ru.get("vip_until",0) > now else now + 1*24*3600
                ru["waiting_uid"] = True
                try: await context.bot.send_message(ref_id, f"🎉 অভিনন্দন! ২ রেফার সম্পূর্ণ\n👑 আপনার ১ দিনের অটো VIP লাইক চালু হইছে!\n{vip_text(ru)}\n⭐ বাকি পয়েন্ট: {ru['points']}\n\n🎮 দয়া করে এখানে আপনার ফ্রি ফায়ার UID টা দেন।\nশুধু UID নাম্বারটা লিখে পাঠাইলেই হবে।", reply_markup=BOTTOM)
                except: pass
            if ru["points"] > 0:
                try: await context.bot.send_message(ref_id, f"🎉 নতুন রেফার! +১ পয়েন্ট\n👤 মোট রেফার: {ru['refs']} টা\n⭐ মোট পয়েন্ট: {ru['points']} / ২\n{vip_text(ru)}", reply_markup=BOTTOM)
                except: pass
    u["pending_file"] = arg.replace("file_", "") if arg.startswith("file_") else None
    if is_new:
        name = f"@{update.effective_user.username}" if update.effective_user.username else update.effective_user.first_name
        await update.message.reply_text(f"👋 ওয়েলকাম {name} ❤️\n\n🎉 ᎡНܔ CEO᚛RAFI এর RH FiLE STORE বটে স্বাগতম!", reply_markup=BOTTOM)
    await update.message.reply_text("নিচে 🔗 রেফার / 🏆 টপ রেফার বাটন চলে আসছে।", reply_markup=BOTTOM)
    await update.message.reply_text("👋 স্বাগতম RH FiLE STORE এ! V5\n\nফাইল পাইতে প্রথমে নিচের সবগুলোতে জয়েন করুন, তারপর ✅ Verify করুন বাটনে চাপ দিন।\n\nDeveloper by RH CEO RAFI", reply_markup=main_menu())
    queue_save()

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    text = (update.message.text or "").strip()
    if is_admin(update.effective_user):
        m = re.match(r"^(?:password|key|পাসওয়ার্ড|পাসওয়ার্ড)\s+(.+?)\s*[:：]\s*(.+)$", text, re.IGNORECASE)
        if m:
            refresh_db()
            name = m.group(1).strip()
            kind = detect_kind(name) or name.lower()
            if "passwords" not in db or not isinstance(db["passwords"], dict): db["passwords"] = {}
            db["passwords"] = m.group(2).strip()
            queue_save()
            await update.message.reply_text(f"✅ {KIND_NAME.get(kind, name)} এর পাসওয়ার্ড / key সেভ হইতেছে!\n\nএখন গ্রুপে কেউ {KIND_NAME.get(kind, name)} এর পাসওয়ার্ড চাইলেই বট দিয়ে দিবে 🔑", reply_markup=BOTTOM)
            return
    if is_admin(update.effective_user) and context.user_data.get("admin_wait"):
        mode = context.user_data.pop("admin_wait")
        refresh_db()
        parts = text.split()
        if mode == "give":
            if len(parts) < 2 or not parts[1].isdigit():
                await update.message.reply_text("❌ এইভাবে লিখেন:\n@username 1\n\nমানে ১ দিনের VIP লাইক", reply_markup=admin_menu()); return
            target_id, target = find_user(parts[0]); days = int(parts[1])
            if not target:
                await update.message.reply_text("❌ এই ইউজারকে পাওয়া যায় নাই।\nওই ইউজারকে আগে বটে /start দিতে বলেন, তারপর আবার চেষ্টা করেন।", reply_markup=admin_menu()); return
            now = int(time.time())
            target["vip_until"] = target["vip_until"] + days*24*3600 if target.get("vip_until",0) > now else now + days*24*3600
            target["waiting_uid"] = True
            queue_save()
            await update.message.reply_text(f"✅ VIP চালু হইছে!\n\n👤 {display_name(target_id, target)}\n👑 {days} দিনের VIP লাইক দেওয়া হইছে\n{vip_status(target)}\n🎮 ফ্রি ফায়ার UID: {target.get('ff_uid') or 'দেওয়া হয় নাই, বট চাইছে'}", reply_markup=admin_menu())
            try: await context.bot.send_message(target_id, f"🎉 অভিনন্দন! Admin আপনাকে {days} দিনের VIP লাইক দিছে!\n{vip_text(target)}\n\n🎮 দয়া করে এখানে আপনার ফ্রি ফায়ার UID টা দেন।\nশুধু UID নাম্বারটা লিখে পাঠাইলেই হবে।", reply_markup=BOTTOM)
            except: pass
            return
        if mode == "remove":
            target_id, target = find_user(parts[0])
            if not target:
                await update.message.reply_text("❌ এই ইউজারকে পাওয়া যায় নাই।", reply_markup=admin_menu()); return
            target["vip_until"] = 0; queue_save()
            await update.message.reply_text(f"✅ VIP বন্ধ হইছে!\n\n👤 {display_name(target_id, target)}\n❌ এখন VIP নাই", reply_markup=admin_menu())
            return
    refresh_db()
    uid = str(update.effective_user.id)
    is_new = uid not in db["users"]
    u = get_user(uid)
    changed = is_new or u.get("name") != (update.effective_user.first_name or "") or u.get("username") != (update.effective_user.username or "")
    u["name"] = update.effective_user.first_name or ""; u["username"] = update.effective_user.username or ""
    try_restore(uid)
    uid_match = re.match(r"^(?:uid\s*[:：]?\s*)?(\d{6,15})$", text, re.IGNORECASE)
    if uid_match:
        old_uid = u.get("ff_uid") or ""
        u["ff_uid"] = uid_match.group(1); u["waiting_uid"] = False
        if old_uid and old_uid != u["ff_uid"]:
            await update.message.reply_text(f"✅ ফ্রি ফায়ার UID বদলে সেভ হইছে!\n\n🎮 আগের UID: {old_uid}\n🎮 নতুন UID: {u['ff_uid']}\n\n{vip_text(u)}", reply_markup=BOTTOM)
        else:
            await update.message.reply_text(f"✅ ফ্রি ফায়ার UID সেভ হইছে!\n\n🎮 আপনার UID: {u['ff_uid']}\n\n{vip_text(u)}\n\nপরে বদলাতে চাইলে নতুন UID নাম্বারটা পাঠায় দিলেই হবে।", reply_markup=BOTTOM)
        queue_save()
        return
    if u.get("waiting_uid") and text not in ["🔗 রেফার", "🏆 টপ রেফার"]:
        await update.message.reply_text("🎮 দয়া করে শুধু আপনার ফ্রি ফায়ার UID নাম্বারটা লিখে পাঠান।\nযেমন: 1234567890", reply_markup=BOTTOM)
        if changed: queue_save()
        return
    if await check_pending(update, context, text.lower()):
        if changed: queue_save()
        return
    if is_pinned_ask(text):
        await update.message.reply_text(PINNED_TEXT)
        if changed: queue_save()
        return
    if text == "🔗 রেফার":
        username = await get_username(context)
        await update.message.reply_text(refer_text(username, uid), reply_markup=BOTTOM)
    elif text == "🏆 টপ রেফার":
        await update.message.reply_text(top_text(), reply_markup=BOTTOM)
    if changed: queue_save()

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    q = update.callback_query; await q.answer()
    refresh_db()
    uid = str(q.from_user.id); u = get_user(uid)
    u["name"] = q.from_user.first_name or ""; u["username"] = q.from_user.username or ""
    try_restore(uid)
    if q.data.startswith("admin_"):
        if not is_admin(q.from_user):
            await q.message.reply_text("❌ এইটা শুধু Admin এর জন্য।"); return
        if q.data == "admin_stats":
            await q.message.reply_text(stats_text(), reply_markup=admin_menu())
        elif q.data == "admin_users":
            await q.message.reply_text(users_text(), reply_markup=admin_menu())
        elif q.data == "admin_vips":
            await q.message.reply_text(vips_text(), reply_markup=admin_menu())
        elif q.data == "admin_give":
            context.user_data["admin_wait"] = "give"
            await q.message.reply_text("➕ কাকে কত দিনের VIP লাইক দিবেন, এইভাবে লিখে পাঠান:\n\n@username 1\n\nমানে ওই ইউজারকে ১ দিনের VIP লাইক\nইউজারের ID দিয়েও হবে: 123456789 1")
        elif q.data == "admin_remove":
            context.user_data["admin_wait"] = "remove"
            await q.message.reply_text("➖ কার VIP বন্ধ করবেন, এইভাবে লিখে পাঠান:\n\n@username")
        return
    if q.data == "verify":
        if not await check_all(update, context):
            await q.message.reply_text("❌ এখনো সব চ্যানেলে জয়েন করেন নাই।\nআবার ৩টা চ্যানেলে জয়েন করে Verify চাপুন।", reply_markup=main_menu()); return
        refresh_db(); u = get_user(uid); code = u.get("pending_file")
        try: await q.message.delete()
        except: pass
        if not code:
            await send_verify_success(q.message, uid); return
        data = db["files"].get(code)
        u["pending_file"] = None
        if not data:
            await q.message.reply_text("❌ এই ফাইলটা পাওয়া যায় নাই।\nলিংকটা পুরানো হইলে নতুন লিংক নিন।", reply_markup=BOTTOM); queue_save(); return
        try:
            if data["type"] == "photo": await q.message.reply_photo(data["file_id"], caption=data.get("caption",""))
            elif data["type"] == "video": await q.message.reply_video(data["file_id"], caption=data.get("caption",""))
            elif data["type"] == "audio": await q.message.reply_audio(data["file_id"], caption=data.get("caption",""))
            else: await q.message.reply_document(data["file_id"], caption=data.get("caption",""))
        except: await q.message.reply_text("ফাইল পাঠাতে সমস্যা হইছে।")
        await send_verify_success(q.message, uid)
        username = await get_username(context)
        await q.message.reply_text(f"🎉 ফাইল পেয়ে গেছেন!\n\n👇 নিচে আপনার রেফার লিংক দেওয়া আছে:\n🔗 https://t.me/{username}?start=ref_{uid}\n\n👆 এই লিংকটা বন্ধুদের পাঠান, রেফার করে VIP নিন!\n📌 ২ রেফার = ১ দিনের VIP লাইক অটো চালু হবে\n\nঅথবা নিচের 🔗 রেফার বাটনে চাপ দিলেও আপনার লিংক পাবেন।\n\nDeveloper by RH CEO RAFI", reply_markup=BOTTOM)
        queue_save()
    elif q.data == "refer":
        username = await get_username(context)
        await q.message.reply_text(refer_text(username, uid), reply_markup=BOTTOM)
    elif q.data == "top":
        await q.message.reply_text(top_text(), reply_markup=BOTTOM)

print("BOT V5 STARTING", flush=True)
app = Application.builder().token(BOT_TOKEN).concurrent_updates(True).build()
app.add_handler(CommandHandler("start", start, filters.ChatType.PRIVATE))
app.add_handler(CommandHandler("admin", admin_cmd, filters.ChatType.PRIVATE))
app.add_handler(CommandHandler("ban", ban_cmd))
app.add_handler(CommandHandler("unban", unban_cmd))
app.add_handler(CommandHandler("mute", mute_cmd))
app.add_handler(CommandHandler("gali", gali_cmd))
app.add_handler(MessageHandler(filters.Regex(r"^/গালি"), gali_cmd))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new))
app.add_handler(MessageHandler(filters.ChatType.GROUPS & ~filters.COMMAND, group_moderation))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, handle_text))
app.add_handler(MessageHandler((filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO) & filters.ChatType.PRIVATE, handle_file))
app.run_polling(drop_pending_updates=True)
