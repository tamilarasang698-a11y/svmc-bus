from flask import Flask, render_template_string, request, jsonify
import datetime, csv, io
app = Flask(__name__)
app.secret_key="svmc-2026"

BUSES={
 "SVMC-01 Mannargudi":{"driver":"Ramesh Kumar","phone":"9876543210","support":"9789012345","stages":[("MNG-01 Mannargudi","07:30"),("NDM-01 Needamangalam","07:50"),("TVR-01 Thiruvarur","08:15"),("SVMC-01 College","08:45")],"lat":10.666,"lng":79.44,"status":"On Time","delay":"0 min","map":"https://www.google.com/maps?q=10.666,79.44"},
 "SVMC-02 Thiruvarur":{"driver":"Suresh","phone":"9876501234","support":"9789012345","stages":[("TVR-01 Thiruvarur","07:20"),("KRD-01 Koradachery","07:40"),("NDM-01 Needamangalam","08:00"),("SVMC-01 College","08:45")],"lat":10.77,"lng":79.63,"status":"Delayed","delay":"10 min Late","map":"https://www.google.com/maps?q=10.77,79.63"},
}
TRIPS=[]

HOME="""
<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'><title>SVMC BUS TRACKER</title>
<style>*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',sans-serif}body{background:#0f172a;color:#fff}.header{background:linear-gradient(90deg,#facc15,#f97316);color:#000;padding:14px;text-align:center;font-weight:900;font-size:22px;position:sticky;top:0;z-index:10}.anim{height:180px;position:relative;overflow:hidden;background:linear-gradient(#38bdf8,#0f172a)}.road{position:absolute;bottom:25px;width:100%;height:8px;background:#fff;border-top:3px dashed #facc15}.bus{position:absolute;bottom:28px;font-size:65px;animation:drive 4s ease-in-out forwards}@keyframes drive{0%{left:-180px}70%{left:45%}100%{left:38%}}.search-box{padding:18px;text-align:center}.search-box input{width:92%;max-width:480px;padding:14px;border-radius:25px;border:none;outline:none;font-size:16px}.card{background:#1e293b;margin:12px;border-radius:16px;padding:16px}.card h3{color:#facc15}.tag{padding:4px 10px;border-radius:20px;font-size:12px;font-weight:700}.on{background:#22c55e}.late{background:#ef4444}.stage{margin:8px 0;padding-left:14px;border-left:3px solid #facc15}.btn{display:block;text-align:center;background:#facc15;color:#000;padding:12px;border-radius:12px;font-weight:800;text-decoration:none;margin-top:12px}.topbtn{display:flex;gap:10px;justify-content:center;padding:10px;flex-wrap:wrap}.topbtn a{background:#334155;color:#fff;padding:8px 14px;border-radius:20px;text-decoration:none;font-size:13px}</style></head><body>
<div class='header'>🚌 SVMC BUS TRACKER</div>
<div class='anim'><div class='bus'>🚌💨</div><div class='road'></div><div style='text-align:center;padding-top:10px;font-weight:800'>Welcome to SVMC College Bus Tracking</div></div>
<div class='topbtn'><a href='/admin'>🔐 Admin Login</a><a href='/driver'>🧑‍✈️ Driver Login</a><a href='/excel'>📊 Excel Download</a></div>
<div class='search-box'><input id='s' onkeyup='filter()' placeholder='🔍 Search Bus / Unique Stage... Ex: MNG-01 / Mannargudi'></div>
<div id='list'>{% for name,b in buses.items() %}<div class='card' data-name='{{name.lower()}} {{b.stages}}'>
<h3>{{name}}</h3><span class='tag {{"late" if b.status=="Delayed" else "on"}}'>{{b.status}} - {{b.delay}}</span>
<p style='margin-top:8px'>📍 {{b.stages[0][0]}} ➡️ {{b.stages[-1][0]}}</p>
{% for st,t in b.stages %}<div class='stage'><b>{{st}}</b> - Expected: {{t}}</div>{% endfor %}
<p>🧑‍✈️ Driver: {{b.driver}} | 📞 {{b.phone}}</p><p>🆘 Support: {{b.support}}</p>
<a class='btn' href='{{b.map}}' target='_blank'>📍 LIVE MAP LA PAARU</a></div>{% endfor %}</div>
<script>function filter(){let v=document.getElementById('s').value.toLowerCase();document.querySelectorAll('.card').forEach(c=>{c.style.display=c.dataset.name.toLowerCase().includes(v)?'block':'none'})}</script></body></html>
"""

ADMIN_PAGE="""
<h2 style='text-align:center;font-family:sans-serif'>🔐 Admin Panel - SVMC</h2>
<div style='max-width:500px;margin:auto;font-family:sans-serif;padding:15px'>
<form method='POST' action='/admin/add'>
<h3>➕ Puthu Bus Add Pannu</h3>
<input name='busname' placeholder='Bus Name Ex: SVMC-04' required style='width:100%;padding:12px;margin:6px'><br>
<input name='driver' placeholder='Driver Name' required style='width:100%;padding:12px;margin:6px'><br>
<input name='phone' placeholder='Driver Contact Number' required style='width:100%;padding:12px;margin:6px'><br>
<input name='support' placeholder='Support Number' style='width:100%;padding:12px;margin:6px'><br>
<input name='map' placeholder='Google Map Route Link' style='width:100%;padding:12px;margin:6px'><br>
<textarea name='stages' placeholder='Stages - Oru line ku oru stage: MNG-01 Mannargudi,07:30' required style='width:100%;height:100px;padding:12px;margin:6px'></textarea><br>
<button style='width:100%;padding:14px;background:#facc15;border:none;border-radius:10px;font-weight:800'>✅ BUS SAVE PANNU</button>
</form><p style='text-align:center;color:green'>{{msg}}</p>
<h3>Current Buses:</h3>{% for k in buses %}<p>🚌 {{k}}</p>{% endfor %}
<div style='text-align:center;margin-top:15px'><a href='/'>⬅ Home ku po</a></div></div>
"""

LOGIN="""
<h2 style='text-align:center;font-family:sans-serif'>🔐 Admin Login</h2>
<form method='POST' style='max-width:350px;margin:20px auto;text-align:center'>
<input name='u' placeholder='Admin ID' style='padding:12px;width:100%;margin:8px'><br>
<input name='p' type='password' placeholder='Password' style='padding:12px;width:100%;margin:8px'><br>
<button style='padding:12px 30px;background:#facc15;border:none;border-radius:10px;font-weight:800'>LOGIN</button><p>Demo: admin / admin123</p><p style='color:red'>{{msg}}</p></form>
"""

DRIVER_PAGE="""
<h2 style='text-align:center;font-family:sans-serif'>🧑‍✈️ Driver Login</h2>
<form method='POST' style='max-width:350px;margin:20px auto;text-align:center'>
<input name='u' placeholder='Driver ID' style='padding:12px;width:100%;margin:8px'><br>
<input name='p' type='password' placeholder='Password' style='padding:12px;width:100%;margin:8px'><br>
<button style='padding:12px 30px;background:#22c55e;border:none;border-radius:10px;font-weight:800'>LOGIN</button><p>Demo: driver1 / 1234</p><p style='color:red'>{{msg}}</p></form>
{% if ok %}<div style='max-width:400px;margin:auto;text-align:center;font-family:sans-serif'>
<h3>Trip Control</h3>
<button onclick="startTrip()" style='padding:14px;background:#22c55e;border:none;border-radius:10px;margin:5px;font-weight:800'>▶ START TRIP</button>
<button onclick="endTrip()" style='padding:14px;background:#ef4444;color:white;border:none;border-radius:10px;margin:5px;font-weight:800'>⏹ END TRIP - STOP ALARM</button>
<p id='gps'>📍 GPS: Waiting...</p>
<button onclick="shareGPS()" style='padding:12px;background:#3b82f6;color:white;border:none;border-radius:10px'>📍 Share Live GPS</button></div>
<script>
function startTrip(){fetch('/api/trip',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'start',bus:'SVMC-01'})});alert('Trip Started! GPS ON');}
function endTrip(){fetch('/api/trip',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'end',bus:'SVMC-01'})});alert('🔔 ALARM! Destination Reached - STOP');}
function shareGPS(){if(navigator.geolocation){navigator.geolocation.getCurrentPosition(p=>{document.getElementById('gps').innerText='📍 '+p.coords.latitude+','+p.coords.longitude;fetch('/api/gps',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({lat:p.coords.latitude,lng:p.coords.longitude})})})}}
setInterval(shareGPS,15000);</script>{% endif %}<div style='text-align:center;margin-top:20px'><a href='/'>⬅ Back</a></div>
"""

@app.route('/')
def home(): return render_template_string(HOME,buses=BUSES)
@app.route('/admin',methods=['GET','POST'])
def admin():
    if request.method=='POST' and request.form.get('u')=='admin' and request.form.get('p')=='admin123':
        return render_template_string(ADMIN_PAGE,buses=BUSES,msg="")
    if request.method=='POST': return render_template_string(LOGIN,msg="Wrong ID / Password")
    return render_template_string(LOGIN,msg="")
@app.route('/admin/add',methods=['POST'])
def add():
    name=request.form.get('busname'); stages=[]
    for line in request.form.get('stages').splitlines():
        if ',' in line:
            s,t=line.split(',',1); stages.append((s.strip(),t.strip()))
    BUSES[name]={"driver":request.form.get('driver'),"phone":request.form.get('phone'),"support":request.form.get('support'),"stages":stages,"lat":10.66,"lng":79.44,"status":"On Time","delay":"0 min","map":request.form.get('map') or "https://www.google.com/maps"}
    return render_template_string(ADMIN_PAGE,buses=BUSES,msg="✅ Bus Saved! Students ku ippo theriyum!")
@app.route('/driver',methods=['GET','POST'])
def driver():
    ok=False;msg=""
    if request.method=='POST':
        if request.form.get('u')=='driver1' and request.form.get('p')=='1234': ok=True
        else: msg="Wrong ID"
    return render_template_string(DRIVER_PAGE,msg=msg,ok=ok)
@app.route('/api/trip',methods=['POST'])
def trip():
    d=request.get_json(); TRIPS.append({"bus":d.get('bus'),"action":d.get('action'),"time":str(datetime.datetime.now())}); return jsonify({"ok":True})
@app.route('/api/gps',methods=['POST'])
def gps():
    d=request.get_json(); BUSES["SVMC-01 Mannargudi"]["lat"]=d.get('lat'); BUSES["SVMC-01 Mannargudi"]["lng"]=d.get('lng'); return jsonify({"ok":True})
@app.route('/excel')
def excel():
    out=io.StringIO(); w=csv.writer(out); w.writerow(["Bus","Action","Time"])
    for t in TRIPS: w.writerow([t['bus'],t['action'],t['time']])
    return (out.getvalue(),200,{'Content-Type':'text/csv','Content-Disposition':'attachment;filename=svmc_trips.csv'})
if __name__=='__main__': app.run(host='0.0.0.0',port=10000)
