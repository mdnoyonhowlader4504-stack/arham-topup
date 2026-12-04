import urllib.request, threading

NTFY_TOPIC = "arham_topup_admin_9988"

def send_admin_notify(title, msg):
    def _send():
        try:
            req = urllib.request.Request(
                f"https://ntfy.sh/{NTFY_TOPIC}",
                data=msg.encode("utf-8"),
                headers={
                    "Title": title,
                    "Priority": "high",
                    "Click": "https://arham-topup.onrender.com/agent"
                },
                method="POST"
            )
            urllib.request.urlopen(req, timeout=10)
        except Exception:
            pass
    threading.Thread(target=_send, daemon=True).start()

import os, sqlite3, random
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_socketio import SocketIO, emit, join_room
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'arham_topup_secret_key_2026'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
socketio = SocketIO(app, cors_allowed_origins="*")

AGENT_PASSWORD = os.environ.get("AGENT_PASS", "arham2026")
SUPPORT_WHATSAPP = "8801908951470"

CATALOG = {
    "uid_bd": {
        "title": "UID TOPUP (BD)", "subtitle": "গেম / টপ আপ", "badge": "🇧🇩",
        "packages": [
            {"name": "25 Diamond", "price": 25}, {"name": "50 Diamond", "price": 40},
            {"name": "115 Diamond", "price": 83}, {"name": "240 Diamond", "price": 160},
            {"name": "355 Diamond", "price": 240}, {"name": "480 Diamond", "price": 315},
            {"name": "505 Diamond", "price": 335}, {"name": "610 Diamond", "price": 400},
            {"name": "1090 Diamond", "price": 710}, {"name": "1240 Diamond", "price": 795},
            {"name": "1530 Diamond", "price": 960}, {"name": "1720 Diamond", "price": 1160},
            {"name": "2090 Diamond", "price": 1340}, {"name": "2530 Diamond", "price": 1590},
            {"name": "3140 Diamond", "price": 2055}, {"name": "4010 Diamond", "price": 2635},
            {"name": "5060 Diamond", "price": 3205}, {"name": "10120 Diamond", "price": 6405}
        ]
    },
    "new_event": {
        "title": "New Event Offer 🔥", "subtitle": "গেম / টপ আপ", "badge": "🔥",
        "packages": [
            {"name": "Weekly", "price": 160}, {"name": "Monthly", "price": 785},
            {"name": "405 Diamond", "price": 275}, {"name": "595 Diamond", "price": 395},
            {"name": "725 Diamond", "price": 480}, {"name": "965 Diamond", "price": 630},
            {"name": "1330 Diamond", "price": 865}, {"name": "1850 Diamond", "price": 1185},
            {"name": "2480 Diamond", "price": 1565}, {"name": "3090 Diamond", "price": 1985},
            {"name": "4380 Diamond", "price": 2765}, {"name": "6910 Diamond", "price": 4345}
        ]
    },
    "weekly_monthly": {
        "title": "Weekly/Monthly", "subtitle": "কম্বো অফার", "badge": "👑",
        "packages": [
            {"name": "Weekly", "price": 160}, {"name": "Monthly", "price": 785},
            {"name": "2X Weekly", "price": 315}, {"name": "3X Weekly", "price": 473},
            {"name": "5X Weekly", "price": 795}, {"name": "10X Weekly", "price": 1565},
            {"name": "2X Monthly", "price": 1565}, {"name": "3X Monthly", "price": 2345},
            {"name": "5X Monthly", "price": 3905}, {"name": "10X Monthly", "price": 7805},
            {"name": "1X Weekly + 1X Monthly", "price": 940}, {"name": "2X Weekly + 1X Monthly", "price": 1100},
            {"name": "4X Weekly + 1X Monthly", "price": 1415}, {"name": "5X Weekly + 2X Monthly", "price": 2345}
        ]
    },
    "weekly_lite": {
        "title": "Weekly Lite", "subtitle": "গেম / টপ আপ", "badge": "⚡",
        "packages": [
            {"name": "Weekly Lite", "price": 50}, {"name": "2X Weekly Lite", "price": 90},
            {"name": "3X Weekly Lite", "price": 135}, {"name": "5X Weekly Lite", "price": 215},
            {"name": "10X Weekly Lite", "price": 415}, {"name": "20X Weekly Lite", "price": 825}
        ]
    },
    "level_up": {
        "title": "Level Up Pass (BD)", "subtitle": "গেম / টপ আপ", "badge": "🚀",
        "packages": [
            {"name": "Level 6 - 120 Diamond", "price": 47}, {"name": "Level 10 - 200 Diamond", "price": 80},
            {"name": "Level 15 - 200 Diamond", "price": 80}, {"name": "Level 20 - 200 Diamond", "price": 80},
            {"name": "Level 25 - 200 Diamond", "price": 80}, {"name": "Level 30 - 350 Diamond", "price": 105}
        ]
    },
    "ff_like": {
        "title": "FF ID LIKE", "subtitle": "দৈনিক একবার", "badge": "👍",
        "packages": [
            {"name": "100 LIKE - Instant Delivery", "price": 20},
            {"name": "200 LIKE - Instant Delivery", "price": 30}
        ]
    },
    "indo_uid": {
        "title": "Indonesia Server (UID)", "subtitle": "ইন্দোনেশিয়া টপআপ", "badge": "🇮🇩",
        "packages": [
            {"name": "50 Diamond Indo", "price": 80}, {"name": "70 Diamond Indo", "price": 100},
            {"name": "140 Diamond Indo", "price": 195}, {"name": "355 Diamond Indo", "price": 470},
            {"name": "720 Diamond Indo", "price": 930}, {"name": "Indo Weekly", "price": 270},
            {"name": "Indo Monthly", "price": 800}
        ]
    }
}

def get_db():
    conn = sqlite3.connect('arham_topup.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE, password TEXT, created_at TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, order_code TEXT UNIQUE, user_email TEXT, user_name TEXT, category TEXT, package_name TEXT, price INTEGER, ff_uid TEXT, status TEXT DEFAULT "Pending", created_at TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, room TEXT, sender_role TEXT, sender_name TEXT, msg_type TEXT, content TEXT, created_at TEXT)')
    conn.commit()
    send_admin_notify('ARHAM TOPUP - New Order', 'নতুন ডায়মন্ড অর্ডার এসেছে!')
    conn.close()

init_db()

@app.route('/')
def home():
    conn = get_db()
    recent_orders = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 10").fetchall()
    conn.close()
    return render_template('index.html', catalog=CATALOG, recent_orders=recent_orders, whatsapp=SUPPORT_WHATSAPP)

@app.route('/category/<cat_key>')
def category_page(cat_key):
    cat = CATALOG.get(cat_key)
    if not cat: return redirect(url_for('home'))
    return render_template('category.html', cat_key=cat_key, cat=cat, catalog=CATALOG, whatsapp=SUPPORT_WHATSAPP)

@app.route('/create_order', methods=['POST'])
def create_order():
    if 'user_email' not in session: return jsonify({"status": "login_required"})
    data = request.json
    cat_key, pkg_name, price, ff_uid = data.get('cat_key'), data.get('pkg_name'), int(data.get('price')), data.get('ff_uid', '').strip()
    if not ff_uid: return jsonify({"status": "error", "message": "দয়া করে Free Fire UID দিন!"})
    cat_title = CATALOG.get(cat_key, {}).get('title', 'TopUp')
    order_code = f"ORD-{random.randint(100000, 999999)}"
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")
    conn = get_db()
    conn.execute("INSERT INTO orders (order_code, user_email, user_name, category, package_name, price, ff_uid, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 (order_code, session['user_email'], session['user_name'], cat_title, pkg_name, price, ff_uid, 'Pending', now))
    auto_msg = f"🛒 নতুন অর্ডার রিকোয়েস্ট!\nঅর্ডার আইডি: {order_code}\nপ্যাকেজ: {pkg_name} ({cat_title})\nদাম: {price} TK\nFree Fire UID: {ff_uid}\n\nপেমেন্ট সম্পন্ন করে স্ক্রিনশট অথবা ভয়েস দিন।"
    conn.execute("INSERT INTO messages (room, sender_role, sender_name, msg_type, content, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                 (session['user_email'], 'user', session['user_name'], 'text', auto_msg, now))
    conn.commit(); conn.close()
    send_admin_notify('ARHAM TOPUP - New Order', 'নতুন ডায়মন্ড অর্ডার এসেছে!')
    socketio.emit('new_message', {'room': session['user_email'], 'sender_role': 'user', 'sender_name': session['user_name'], 'msg_type': 'text', 'content': auto_msg, 'created_at': now}, room=session['user_email'])
    send_admin_notify('ARHAM TOPUP - New Message', 'কাস্টমার নতুন মেসেজ পাঠিয়েছে!')
    return jsonify({"status": "ok", "redirect": url_for('chat_page')})

@app.route('/orders')
def my_orders():
    if 'user_email' not in session: return redirect(url_for('login_page'))
    conn = get_db()
    orders = conn.execute("SELECT * FROM orders WHERE user_email = ? ORDER BY id DESC", (session['user_email'],)).fetchall()
    conn.close()
    return render_template('orders.html', orders=orders, whatsapp=SUPPORT_WHATSAPP)

@app.route('/chat')
def chat_page():
    if 'user_email' not in session: return redirect(url_for('login_page'))
    conn = get_db()
    msgs = conn.execute("SELECT * FROM messages WHERE room = ? ORDER BY id ASC", (session['user_email'],)).fetchall()
    conn.close()
    return render_template('chat.html', msgs=msgs, room=session['user_email'], role='user', sender_name=session['user_name'], whatsapp=SUPPORT_WHATSAPP)

@app.route('/upload_media', methods=['POST'])
def upload_media():
    if 'file' not in request.files: return jsonify({"status": "error"})
    file = request.files['file']
    media_type, room, role, sender_name = request.form.get('media_type', 'image'), request.form.get('room'), request.form.get('role', 'user'), request.form.get('sender_name', 'User')
    if file.filename == '': return jsonify({"status": "error"})
    ext = os.path.splitext(file.filename)[1] or ('.webm' if media_type == 'voice' else '.jpg')
    filename = secure_filename(f"{media_type}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}{ext}")
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    file_url = f"/static/uploads/{filename}"
    now = datetime.now().strftime("%I:%M %p")
    conn = get_db()
    conn.execute("INSERT INTO messages (room, sender_role, sender_name, msg_type, content, created_at) VALUES (?, ?, ?, ?, ?, ?)", (room, role, sender_name, media_type, file_url, now))
    conn.commit(); conn.close()
    send_admin_notify('ARHAM TOPUP - New Order', 'নতুন ডায়মন্ড অর্ডার এসেছে!')
    socketio.emit('new_message', {'room': room, 'sender_role': role, 'sender_name': sender_name, 'msg_type': media_type, 'content': file_url, 'created_at': now}, room=room)
    send_admin_notify('ARHAM TOPUP - New Message', 'কাস্টমার নতুন মেসেজ পাঠিয়েছে!')
    return jsonify({"status": "ok", "url": file_url})

@app.route('/profile')
def profile_page():
    if 'user_email' not in session: return redirect(url_for('login_page'))
    conn = get_db()
    total_orders = conn.execute("SELECT COUNT(*) FROM orders WHERE user_email = ?", (session['user_email'],)).fetchone()[0]
    conn.close()
    return render_template('profile.html', total_orders=total_orders, whatsapp=SUPPORT_WHATSAPP)

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST' and request.form.get('action') == 'google_quick':
        email = request.form.get('email', '').strip().lower()
        name = request.form.get('name', '').strip() or email.split('@')[0]
        if not email or '@' not in email:
            return render_template('login.html', error="সঠিক Gmail ঠিকানা দিন!")
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not user:
            conn.execute("INSERT INTO users (name, email, password, created_at) VALUES (?, ?, ?, ?)", (name, email, 'google_auto', datetime.now().strftime("%d %B, %Y")))
            conn.commit()
            send_admin_notify('ARHAM TOPUP - New Order', 'নতুন ডায়মন্ড অর্ডার এসেছে!')
        else:
            name = user['name']
        conn.close()
        session.permanent = True
        session['user_email'], session['user_name'] = email, name
        return redirect(url_for('home'))
    if request.method == 'POST':
        action, email, password, name = request.form.get('action'), request.form.get('email', '').strip().lower(), request.form.get('password', '').strip(), request.form.get('name', '').strip()
        conn = get_db()
        if action == 'register':
            if not name or not email or not password: return render_template('login.html', error="সবগুলো ঘর পূরণ করুন!")
            try:
                conn.execute("INSERT INTO users (name, email, password, created_at) VALUES (?, ?, ?, ?)", (name, email, password, datetime.now().strftime("%d %B, %Y")))
                conn.commit(); session['user_email'], session['user_name'] = email, name; conn.close()
                send_admin_notify('ARHAM TOPUP - New Order', 'নতুন ডায়মন্ড অর্ডার এসেছে!')
                return redirect(url_for('home'))
            except sqlite3.IntegrityError:
                conn.close(); return render_template('login.html', error="এই ইমেইল দিয়ে আগেই অ্যাকাউন্ট খোলা হয়েছে!")
        else:
            user = conn.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, password)).fetchone(); conn.close()
            if user:
                session['user_email'], session['user_name'] = user['email'], user['name']
                return redirect(url_for('home'))
            return render_template('login.html', error="ইমেইল বা পাসওয়ার্ড ভুল হয়েছে!")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_email', None); session.pop('user_name', None)
    return redirect(url_for('login_page'))

@app.route('/agent', methods=['GET', 'POST'])
def agent_panel():
    if request.method == 'POST':
        if request.form.get('password', '') == AGENT_PASSWORD:
            session['is_agent'] = True
            return redirect(url_for('agent_panel'))
        return render_template('agent.html', authenticated=False, error="ভুল এজেন্ট পাসওয়ার্ড!")
    if not session.get('is_agent'): return render_template('agent.html', authenticated=False)
    conn = get_db()
    orders = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('agent.html', authenticated=True, orders=orders)

@app.route('/agent/messages/<room>')
def agent_get_messages(room):
    if not session.get('is_agent'): return jsonify([])
    conn = get_db()
    msgs = conn.execute("SELECT * FROM messages WHERE room = ? ORDER BY id ASC", (room,)).fetchall(); conn.close()
    return jsonify([dict(m) for m in msgs])

@app.route('/agent/complete_order/<int:order_id>', methods=['POST'])
def complete_order(order_id):
    if not session.get('is_agent'): return jsonify({"status": "unauthorized"})
    conn = get_db()
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order:
        conn.execute("UPDATE orders SET status = 'সম্পন্ন' WHERE id = ?", (order_id,))
        now = datetime.now().strftime("%I:%M %p")
        done_msg = f"✅ আপনার অর্ডার ({order['order_code']} - {order['package_name']}) সফলভাবে সম্পন্ন (Complete) করা হয়েছে! ধন্যবাদ।"
        conn.execute("INSERT INTO messages (room, sender_role, sender_name, msg_type, content, created_at) VALUES (?, ?, ?, ?, ?, ?)", (order['user_email'], 'agent', 'ARHAM Agent', 'text', done_msg, now))
        conn.commit()
        send_admin_notify('ARHAM TOPUP - New Order', 'নতুন ডায়মন্ড অর্ডার এসেছে!')
        socketio.emit('new_message', {'room': order['user_email'], 'sender_role': 'agent', 'sender_name': 'ARHAM Agent', 'msg_type': 'text', 'content': done_msg, 'created_at': now}, room=order['user_email'])
        send_admin_notify('ARHAM TOPUP - New Message', 'কাস্টমার নতুন মেসেজ পাঠিয়েছে!')
    conn.close()
    return jsonify({"status": "ok"})

@socketio.on('join')
def on_join(data): join_room(data['room'])

@socketio.on('send_text')
def handle_text(data):
    room, role, name, text = data['room'], data['sender_role'], data['sender_name'], data['content'].strip()
    if not text: return
    now = datetime.now().strftime("%I:%M %p")
    conn = get_db()
    conn.execute("INSERT INTO messages (room, sender_role, sender_name, msg_type, content, created_at) VALUES (?, ?, ?, ?, ?, ?)", (room, role, name, 'text', text, now))
    conn.commit(); conn.close()
    send_admin_notify('ARHAM TOPUP - New Order', 'নতুন ডায়মন্ড অর্ডার এসেছে!')
    emit('new_message', {'room': room, 'sender_role': role, 'sender_name': name, 'msg_type': 'text', 'content': text, 'created_at': now}, room=room)
    send_admin_notify('ARHAM TOPUP - New Message', 'কাস্টমার নতুন মেসেজ পাঠিয়েছে!')

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)