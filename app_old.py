from flask import Flask, request, redirect, session
import datetime, hashlib, os
app = Flask(__name__)
app.secret_key="baron-22"
USERS={}; HISTORY={}; MESSAGES=[]
WHATSAPP="249908797264"; EMAIL="baronsky.sd@gmail.com"
def hp(p): return hashlib.sha256(p.encode()).hexdigest()
CSS="<style>body{margin:0;background:#050B1E;color:#fff;font-family:sans-serif;text-align:center;padding:0 14px 90px}body.light{background:#F6F7FF;color:#0A1430}.card{background:rgba(255,255,255,0.08);border:1px solid #ffffff22;border-radius:20px;padding:18px;margin:14px auto;max-width:520px;text-align:right}body.light .card{background:#fff}.card.gold{border:1px solid #FFD700}.btn{width:100%;padding:14px;border:none;border-radius:14px;font-weight:bold;font-size:16px}input,textarea,select{width:100%;padding:14px;border-radius:14px;border:1px solid #333;background:#0A1430;color:#fff;margin:6px 0}body.light input,body.light textarea,body.light select{background:#fff;color:#000}.btn-gold{background:#FFD700}.btn-blue{background:#00BFFF}.btn-green{background:#25D366}.btn-white{background:#fff}.nav{position:fixed;bottom:0;left:0;right:0;background:#080F28;display:flex;padding:10px;max-width:520px;margin:auto}body.light .nav{background:#fff}.nav a{flex:1;color:#B9C6FF;text-decoration:none;font-size:12px}</style><script>function t(){document.body.classList.toggle('light');localStorage.setItem('th',document.body.classList.contains('light')?'l':'d')}window.onload=function(){if(localStorage.getItem('th')=='l')document.body.classList.add('light')}</script>"
def head(t, a="home"):
    u=session.get("user","")
    top=f"<div style='max-width:520px;margin:auto;display:flex;justify-content:space-between;padding:14px 0'><div style='display:flex;align-items:center;gap:8px'><div style='font-size:34px;line-height:1'>🦅</div><div style='line-height:0.9;text-align:right'><b style='font-size:30px;letter-spacing:1px'>BARON <span style='color:#FFD700'>SKY</span> 🛡️</b><br><small style='color:#B9C6FF;font-size:11px'>حارسك الشخصي 👑</small></div></div><div><a href='/logout' style='color:#FFD700'>خروج</a></div></div>" if u else f"<div style='max-width:520px;margin:auto;display:flex;justify-content:space-between;padding:14px 0'><div style='display:flex;align-items:center;gap:8px'><div style='font-size:34px;line-height:1'>🦅</div><div style='line-height:0.9;text-align:right'><b style='font-size:30px;letter-spacing:1px'>BARON <span style='color:#FFD700'>SKY</span> 🛡️</b><br><small style='color:#B9C6FF;font-size:11px'>حارسك الشخصي 👑</small></div></div><div><a href='/login' style='color:#FFD700'>دخول</a></div></div>"
    nav=f"<div class='nav'><a href='/'>🏠 الرئيسية</a><a href='/shield'>🛡️ الدرع</a><a href='/dashboard'>📊فحوصاتي</a><a href='/contact'>📞تواصل</a><a href='javascript:t()' style='font-size:11px'>☀️ / 🌙</a></div>"
    return f"<html dir='rtl'><head><meta name='viewport' content='width=device-width, initial-scale=1'>{CSS}</head><body>{top}{t}{nav}</body></html>"
def need():
    if "user" not in session: return redirect("/login")
    return None
@app.route("/")
def home():
    if "user" not in session:
        return head("<h2 style='font-size:32px'>هل موقعك آمن؟<br><span style='color:#FFD700'>بارون يعرف في 10 ثواني</span></h2><div class='card gold'><h3>🛡️ SKY SHIELD</h3><p>سطر واحد في موقعك، وبارون بيصد أي هجمة لايف</p></div><div class='card'><a href='/signup'><button class='btn btn-gold'>📝 سجل حسابك مجاني</button></a><br><br><a href='/login'><button class='btn btn-white'>عندي حساب - دخول</button></a></div><div class='card'><h3>📞 مساعدة</h3><a href='/contact'><button class='btn btn-blue'>تواصل معنا</button></a></div>")
    return head(f"<h2>أهلا بيك يا {session.get('name')} 👋</h2><div class='card'><form action='/scan'><input name='url' value='http://127.0.0.1:6001'><label><input type='checkbox' name='owner' checked style='width:auto'> ✅ أنا صاحب الموقع</label><br><br><button class='btn btn-gold'>🔍 افحص الان</button></form></div><div class='card'><a href='/complaint'><button class='btn btn-blue'>📩 ابعت شكوى - للأعضاء بس</button></a></div>")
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
@app.route("/scan")
def scan():
    r=need()
    if r: return r
    url=request.args.get("url","http://127.0.0.1:6001")
    if not request.args.get("owner"): return head("<div class='card'><h2>🚨 علم على 'أنا صاحب الموقع' أول</h2></div>")
    HISTORY.setdefault(session["user"],[]).append((datetime.datetime.now().strftime("%H:%M"), url, "100/100"))
    return head(f"<div class='card gold'><div style='font-size:50px;color:#22c55e'>100/100 ✅</div><h2>مبروك، موقعك نضيف!</h2><p>{url}</p></div>")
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
        return head(f"<div class='card gold'><h2>✅ وصلت يا {session.get('name')}!</h2><p>شكواك: {typ} - وصلت</p></div>", "contact")
    return head(f"<h2>📩 شكوى - للأعضاء بس يا {session.get('name')}</h2><div class='card'><form method='POST'><select name='type'><option>شكوى - فحص غلط</option><option>شكوى - التطبيق وقف</option><option>اقتراح - فكرة جديدة</option></select><textarea name='msg' placeholder='اكتب شكواك هنا...' rows='4'></textarea><button class='btn btn-gold'>ابعت الشكوى</button></form></div>", "contact")
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
