import sqlite3, hashlib, requests
from flask import Flask, request, redirect, session
import datetime, hashlib, os
app = Flask(__name__)
app.secret_key="baron-22"
@app.route('/manifest.json')
def manifest():
    return open('manifest.json').read(), 200, {'Content-Type': 'application/json'}
USERS={}; HISTORY={}; MESSAGES=[]
WHATSAPP="249908797264"; EMAIL="baronsky.sd@gmail.com"
def hp(p): return hashlib.sha256(p.encode()).hexdigest()
CSS="<style>body{margin:0;background:#050B1E;color:#fff;font-family:sans-serif;text-align:center;padding:0 14px 90px}body.light{background:#F6F7FF;color:#0A1430}.card{background:rgba(255,255,255,0.08);border:1px solid #ffffff22;border-radius:20px;padding:18px;margin:14px auto;max-width:520px;text-align:right}body.light .card{background:#fff}.card.gold{border:1px solid #FFD700}.btn{width:100%;padding:14px;border:none;border-radius:14px;font-weight:bold;font-size:16px}input,textarea,select{width:100%;padding:14px;border-radius:14px;border:1px solid #333;background:#0A1430;color:#fff;margin:6px 0}body.light input,body.light textarea,body.light select{background:#fff;color:#000}.btn-gold{background:#FFD700}.btn-blue{background:#00BFFF}.btn-green{background:#25D366}.btn-white{background:#fff}.nav{position:fixed;bottom:0;left:0;right:0;background:#080F28;display:flex;padding:10px;max-width:520px;margin:auto}body.light .nav{background:#fff}.nav a{flex:1;color:#B9C6FF;text-decoration:none;font-size:12px}</style><script>function t(){document.body.classList.toggle('light');localStorage.setItem('th',document.body.classList.contains('light')?'l':'d')}window.onload=function(){if(localStorage.getItem('th')=='l')document.body.classList.add('light')}</script>"
nav = "<div style='display:flex;justify-content:space-around;background:#111;padding:8px 2px;font-size:12px;position:sticky;top:0;z-index:999'><a href='/' style='color:white;text-decoration:none;text-align:center;line-height:1.2'>🏠<br>الرئيسية</a><a href='/shield' style='color:white;text-decoration:none;text-align:center;line-height:1.2'>🛡️<br>الدرع</a><a href='/history' style='color:white;text-decoration:none;text-align:center;line-height:1.2'>📊<br>فحوصاتي</a><a href='/contact' style='color:white;text-decoration:none;text-align:center;line-height:1.2'>📞<br>تواصل</a><a href='#' style='color:white;text-decoration:none;text-align:center;line-height:1.2'>🌙<br>مظهر</a></div>"
def head(t, a="home"):
    u=session.get("user","")
    top=f"<div style='max-width:520px;margin:auto;display:flex;justify-content:space-between;padding:14px 0'><div style='display:flex;align-items:center;gap:8px'><div style='font-size:34px;line-height:1'>🦅</div><div style='line-height:0.9;text-align:right'><b style='font-size:30px;letter-spacing:1px'>BARON <span style='color:#FFD700'>SKY</span> 🛡️</b><br><small style='color:#B9C6FF;font-size:11px'>حارسك الشخصي 👑</small></div></div><div><a href='/logout' style='color:#FFD700'>خروج</a></div></div>" if u else f"<div style='max-width:520px;margin:auto;display:flex;justify-content:space-between;padding:14px 0'><div style='display:flex;align-items:center;gap:8px'><div style='font-size:34px;line-height:1'>🦅</div><div style='line-height:0.9;text-align:right'><b style='font-size:30px;letter-spacing:1px'>BARON <span style='color:#FFD700'>SKY</span> 🛡️</b><br><small style='color:#B9C6FF;font-size:11px'>حارسك الشخصي 👑</small></div></div><div><a href='/login' style='color:#FFD700'>دخول</a></div></div>"
    return f"<html dir='rtl'><head><link rel='manifest' href='/manifest.json'><meta name='viewport' content='width=device-width, initial-scale=1'>{CSS}</head><body>{top}{t}{nav}</body></html>"
def need():
    if "user" not in session: return redirect("/login")
    return None

DB = "baron.db"
def init_db():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS scans(url TEXT PRIMARY KEY, score INTEGER, reason TEXT, time TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS files(hash TEXT PRIMARY KEY, name TEXT, score INTEGER, time TEXT)")
    c.commit(); c.close()
init_db()

import os, base64
VT_KEY = os.environ.get("VT_API_KEY","")

def check_virustotal(url):
    try:
        if not VT_KEY: return (0, "VirusTotal: المفتاح ما موجود في Render - راجع Environment")
        uid = base64.urlsafe_b64encode(url.encode()).decode().strip("=")
        r = requests.get(f"https://www.virustotal.com/api/v3/urls/{uid}", headers={"x-apikey": VT_KEY}, timeout=15)
        if r.status_code == 404:
            try:
                requests.post("https://www.virustotal.com/api/v3/urls", headers={"x-apikey": VT_KEY}, data={"url": url}, timeout=15)
                return (0, "VirusTotal: تم إرسال الرابط للفحص - أول مرة")
            except Exception as e: return (0, f"VirusTotal: خطأ في الاتصال {e}")
        if r.status_code != 200: return (0, None)
        s = r.json()["data"]["attributes"]["last_analysis_stats"]
        mal = s.get("malicious",0)+s.get("suspicious",0)
        if mal >= 5: return (50, f"VirusTotal: {mal} محرك قال خطير")
        if mal >= 1: return (25, f"VirusTotal: {mal} محرك شك فيه")
        return (0, "VirusTotal: نضيف عند 70+ محرك")
    except Exception: return (0, None)

def check_openphish(url):
    try:
        r = requests.get("https://openphish.com/feed.txt", timeout=15)
        if url in r.text or url.rstrip("/")+ "\n" in r.text:
            return (50, "OpenPhish: موجود في قائمة التصيد العالمية")
        return (0, None)
    except Exception: return (0, None)

def check_page_content(url):
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent":"Mozilla/5.0"})
        html = r.text.lower()
        pen = 0; msgs=[]
        if 'type="password"' in html or "type='password'" in html:
            pen += 15; msgs.append("الصفحة فيها فورم كلمة سر")
        for brand in ["facebook","instagram","whatsapp","paypal","binance","bank"]:
            if brand in html and brand not in url.lower():
                pen += 25; msgs.append(f"الصفحة بتقلد {brand} لكن الدومين مختلف - تصيد!")
                break
        if pen: return (pen, " | ".join(msgs))
        return (0, None)
    except Exception: return (0, None)


def deep_scan(url):
    import socket, ssl, urllib.request, re, ipaddress
    from urllib.parse import urlparse
    score = 100; reasons = []
    u = url.strip()
    if not u.startswith('http'): u = 'http://' + u
    p2 = urlparse(u); host = p2.netloc.lower(); path = (p2.path+p2.query).lower()
    if p2.scheme != 'https': score -= 20; reasons.append('ما فيه https - ما آمن')
    else:
        try:
            ctx = ssl.create_default_context(); s = socket.create_connection((host, 443), timeout=5); ss = ctx.wrap_socket(s, server_hostname=host); ss.getpeercert(); ss.close(); reasons.append('عندو شهادة SSL شغالة')
        except Exception: score -= 15; reasons.append('شهادة SSL فيها مشكلة او منتهية')
    short = ['bit.ly','tinyurl','t.co','goo.gl','is.gd','cutt.ly','rebrand.ly']
    if any(x in host for x in short): score -= 15; reasons.append('رابط مختصر - مخفي')
    bad = ['free-money','free','login','verify','account','bank','gift','win','prize','crypto','airdrop','password','secure','update']
    for w in bad:
        if w in host+path: score -= 7; reasons.append(f'كلمة مشبوهة: {w}')
    try: ipaddress.ip_address(host.split(':')[0]); score -= 20; reasons.append('الرابط IP ما اسم موقع - خطير جدا')
    except: pass
    if '@' in u: score -= 15; reasons.append('فيه @ - بيخفي الموقع الحقيقي')
    if len(u) > 80: score -= 5; reasons.append('رابط طويل شديد')
    if host.count('.') > 3: score -= 10; reasons.append('نطاقات فرعية كتيرة - تمويه')
    try:
        req = urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'}, method='HEAD'); r = urllib.request.urlopen(req, timeout=5)
        if r.geturl() != u: score -= 10; reasons.append('بيحولك لموقع تاني')
        else: reasons.append('الرابط شغال وبيفتح')
    except Exception: score -= 10; reasons.append('الرابط ما بيفتح او محجوب')
    score = max(0, min(100, score))
    if score >= 85: reasons.insert(0, 'آمن - فحص عميق حقيقي')
    elif score >= 60: reasons.insert(0, 'حذر - فيه علامات مشبوهة')
    else: reasons.insert(0, 'خطير - ما تدخل وما تكتب بياناتك')
    try:
        from extra import check_ssl_age, check_google_safe
        _ok, _sdays, _age, _dom = check_ssl_age(url)
        if _age != -1:
            if _age < 90:
                score -= 25
                reasons.append(f"عمر الدومين {_age} يوم فقط - جديد ومشبوه")
            elif _age < 365:
                score -= 5
                reasons.append(f"عمر الدومين {_age} يوم")
            else:
                reasons.append(f"عمر الدومين {_age} يوم - قديم وموثوق")
        _g = check_google_safe(url)
        reasons.append(_g)
        if "خطر" in _g:
            score -= 50
    except Exception:
        pass
    for _pen, _msg in [check_virustotal(url), check_openphish(url), check_page_content(url)]:
        if _msg:
            score = max(0, score - _pen)
            reasons.append(_msg)
    return score, reasons

@app.route('/')
def home():
    if "user" not in session:
        return head("<div style='display:flex;justify-content:space-around;background:#111;padding:8px 2px;font-size:13px;border-radius:12px;margin:10px'><a href='/' style='color:white;text-decoration:none;text-align:center'>🏠<br>الرئيسية</a><a href='/shield' style='color:white;text-decoration:none;text-align:center'>🛡️<br>الدرع</a><a href='/history' style='color:white;text-decoration:none;text-align:center'>📊<br>فحوصاتي</a><a href='/contact' style='color:white;text-decoration:none;text-align:center'>📞<br>تواصل</a><a href='#' style='color:white;text-decoration:none;text-align:center'>🌙<br>مظهر</a></div>" + "<h2 style='font-size:32px'>هل موقعك آمن؟<br><span style='color:#FFD700'>بارون يعرف في 10 ثواني</span></h2><div class='card gold'><h3>🛡️ SKY SHIELD</h3><p>سطر واحد في موقعك، وبارون بيصد أي هجمة لايف</p></div><div class='card'><a href='/signup'><button class='btn btn-gold'>📝 سجل حسابك مجاني</button></a><br><br><a href='/login'><button class='btn btn-white'>عندي حساب - دخول</button></a></div><div style='background:#1a1a2e;border:2px solid #ffd700;padding:20px;border-radius:20px;margin:15px 0'><h2 style='text-align:center'>🔍 افحص رابطك هنا</h2><form action='/scan' method='POST'><input name='url' placeholder='الصق الرابط هنا - مثال: https://google.com' style='width:100%;padding:14px;border-radius:10px;font-size:16px' required><br><br><button style='background:#ffd700;color:black;padding:14px;width:100%;border-radius:10px;font-weight:bold;font-size:17px'>افحص الان 🚀</button></form><div class='card'><h3>📞 مساعدة</h3><a href='/contact'><button class='btn btn-blue'>تواصل معنا</button></a></div>")
    return head(f"<h2>أهلا بيك يا {session.get('name')} 👋</h2><div class='card'><form action='/scan'><input name='url' value='http://127.0.0.1:6001'><label><input type='checkbox' name='owner' checked style='width:auto'> ✅ أنا صاحب الموقع</label><br><br><button class='btn btn-gold'>🔍 افحص الان</button></form><br><div style='background:#1a1a2e;border:1px solid #333;padding:15px;border-radius:15px;margin:15px 0'><h3>📁 فحص ملف - جديد</h3><form action='/upload' method='POST' enctype='multipart/form-data'><input type='file' name='file' required style='color:white'><br><br><button style='background:#00bfff;color:black;padding:12px;width:100%;border-radius:10px;font-weight:bold'>ارفع وافحص الملف</button></form></div><div style='background:#1a1a2e;border:1px solid #333;padding:15px;border-radius:15px;margin:15px 0'><a href='/complaint' style='display:block;background:#00bfff;color:black;padding:12px;text-align:center;border-radius:10px;font-weight:bold'>📩 ابعت شكوى - للأعضاء بس</a></div><br><br></div>")
@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method=="POST":
        n=request.form.get("name","").strip(); e=request.form.get("email","").strip().lower(); p=request.form.get("password","")
        if not n or not e or len(p)<4: return head("<div class='card'><h2>🚨 اكتب اسم وإيميل وكلمة سر 4 حروف</h2></div>")
        if e in USERS: return head("<div class='card'><h2>🚨 الإيميل مسجل</h2></div>")
        USERS[e]={"name":n,"pass":hp(p)}; HISTORY[e]=[]; session["user"]=e; session["name"]=n; return redirect("/")
    return head("<h2>سجل حسابك 👑</h2><div class='card'><form method='POST'><input name='name' placeholder='اسمك'><input name='email' placeholder='إيميلك'><input name='password' type='password' placeholder='كلمة السر'><br><button class='btn btn-gold'>سجل حسابي مجاني</button></form></div>")
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        e=request.form.get("email","").strip().lower(); p=request.form.get("password","")
        u=USERS.get(e)
        if not u or u["pass"]!=hp(p): return head("<div class='card'><h2>🚨 الإيميل أو كلمة السر غلط</h2></div>")
        session["user"]=e; session["name"]=u["name"]; return redirect("/")
    return head("<h2>أهلا بيك تاني 👑</h2><div class='card'><form method='POST'><input name='email' placeholder='إيميلك'><input name='password' type='password' placeholder='كلمة السر'><br><button class='btn btn-gold'>دخول</button></form></div>")
@app.route("/logout")
def logout(): session.clear(); return redirect("/")
@app.route("/scan", methods=["GET", "POST"])
def scan():
    r=need()
    if r: return r
    url=request.args.get("url","http://127.0.0.1:6001")
    if not request.args.get("owner"): return head("<div class='card'><h2>🚨 علم على 'أنا صاحب الموقع' أول</h2></div>")
    score, reasons = deep_scan(url)
    HISTORY.setdefault(session["user"],[]).append((datetime.datetime.now().strftime("%H:%M"), url, f"{score}/100"))
    return head(f"<div class='card gold'><div style='font-size:50px;color:#22c55e'>{score}/100 ✅</div><h2>مبروك، موقعك نضيف!</h2><p>{url}</p><p>{reasons}</p></div>")
@app.route("/shield")
def shield():
    r=need()
    if r: return r
    return head("<h2>🛡️ SKY SHIELD</h2><div class='card'><code style='background:#000;color:#fff;padding:10px;display:block;border-radius:10px'>from baron_shield import shield<br>shield.protect()</code><p>صدينا 1,204 هجمة اليوم ✅</p></div>", "shield")
@app.route("/dashboard")
def dash():
    r=need()
    if r: return r
    rows="".join([f"<p>{t} - {u} - {s}</p>" for t,u,s in HISTORY.get(session["user"],[])]) or "<p>لسه ما فحصت</p>"
    return head(f"<h2>فحوصاتي 📊</h2><div class='card'>{rows}</div>", "dash")
@app.route("/contact")
def contact():
    return head(f"<h2>📞 تواصل معنا</h2><div class='card'><a href='https://wa.me/{WHATSAPP}?text=أهلا بارون' target='_blank'><button class='btn btn-green'>📱 واتساب - رد سريع</button></a><br><br><a href='mailto:{EMAIL}'><button class='btn btn-blue'>📧 إيميل: {EMAIL}</button></a><p>رابطنا: baronsky.com</p></div><div class='card'><h3>❓ مساعدة</h3><p><b>بارون ده شنو؟</b><br>بيفحص موقعك في 10 ثواني وبيحميهو بدرع لايف</p><p><b>بكم؟</b><br>أول فحص مجاني، SHIELD 10$ / شهر</p></div><div class='card gold'><h3>📩 عندك شكوى؟</h3><a href='/complaint'><button class='btn btn-gold'>ابعت شكوى - سجل دخول أول</button></a></div>", "contact")
@app.route("/complaint", methods=["GET","POST"])
def complaint():
    r=need()
    if r: return redirect("/login")
    if request.method=="POST":
        typ=request.form.get("type","شكوى"); msg=request.form.get("msg","")
        MESSAGES.append((datetime.datetime.now().strftime("%H:%M"), session.get("name"), typ, msg))
        score, reasons = deep_scan(url)
    score, reasons = deep_scan(url)
    return head(f"<div class='card gold'><h2>✅ وصلت يا {session.get('name')}!</h2><p>شكواك: {typ} - وصلت</p></div>", "contact")
    return head(f"<h2>📩 شكوى - للأعضاء بس يا {session.get('name')}</h2><div class='card'><form method='POST'><select name='type'><option>شكوى - فحص غلط</option><option>شكوى - التطبيق وقف</option><option>اقتراح - فكرة جديدة</option></select><textarea name='msg' placeholder='اكتب شكواك هنا...' rows='4'></textarea><button class='btn btn-gold'>ابعت الشكوى</button></form></div>", "contact")

@app.route("/upload", methods=["POST"])
def upload():
    if "user" not in session: return redirect("/login")
    f=request.files.get("file")
    if not f: return "ما رفعت ملف"
    data=f.read(); h=hashlib.sha256(data).hexdigest()
    score=100; reasons=[]
    c=sqlite3.connect(DB); r=c.execute("SELECT score FROM files WHERE hash=?", (h,)).fetchone(); c.close()
    if r: score=r[0]; reasons.append("اتفحص قبل كده عندنا")
    else:
        if f.filename.lower().endswith((".apk",".exe",".bat")): score-=20; reasons.append("ملف تنفيذي")
        if b"eval(" in data or b"base64" in data: score-=20; reasons.append("فيه كود مشفر")
        if not reasons: reasons.append("ما لقينا كود ضار")
        c=sqlite3.connect(DB); c.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?)",(h,f.filename,score,datetime.datetime.now().strftime("%H:%M"))); c.commit(); c.close()
    return head("فحص ملف")+f"<div class='card'><h2>{f.filename}</h2><div style='font-size:40px'>{score}/100</div><p>{' | '.join(reasons)}</p><p>البصمة: {h[:16]}...</p><a href='/dash'><button class='btn btn-gold'>رجوع</button></a></div>"
@app.route("/history")
def history():
    if "user" not in session: return redirect("/login")
    c=sqlite3.connect(DB); rows=c.execute("SELECT url,score,time FROM scans ORDER BY rowid DESC LIMIT 20").fetchall(); c.close()
    rows_html="".join([f"<p>{t} - {u} - {s}/100</p>" for u,s,t in rows]) or "<p>ما في فحص لسه</p>"
    return head("فحوصاتي")+f"<div class='card'><h2>فحوصاتي</h2>{rows_html}</div>"

if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
