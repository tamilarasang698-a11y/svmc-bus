import os
from flask import Flask
app = Flask(__name__)

BUSES = [
    {"id": "1", "route": "Mannargudi - Thanjavur", "driver": "Ramesh", "status": "Running"},
    {"id": "2", "route": "Mannargudi - Kumbakonam", "driver": "Suresh", "status": "Running"},
]

@app.route("/")
def home():
    cards = ""
    for b in BUSES:
        cards += f"<div style='background:white;padding:15px;border-radius:10px;margin:10px;box-shadow:0 2px 5px #ccc'><h3>Bus {b['id']} - {b['driver']}</h3><p>{b['route']}</p><p>Status: {b['status']}</p></div>"
    html = f"""
    <body style="background:#f0f2f5;font-family:Arial;margin:0">
    <div style="background:#1a237e;color:white;padding:20px;text-align:center"><h1>🚌 SVMC Bus Tracker</h1><p>Mannargudi - Live</p></div>
    <div style="max-width:500px;margin:auto">{cards}</div>
    <p style="text-align:center"><a href="/admin">Admin</a> | <a href="/driver">Driver</a></p>
    </body>
    """
    return html

@app.route("/admin")
def admin():
    return "<h2 style='text-align:center'>Admin Panel</h2><a href='/'>Back</a>"

@app.route("/driver")
def driver():
    return "<h2 style='text-align:center'>Driver Page - GPS Soon</h2><a href='/'>Back</a>"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)