import requests
from google_play_scraper import app as gp_app
from flask import Flask, render_template_string
from datetime import datetime

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>V!NOX - Free Fire Version Checker</title>
    <style>
        body {
            background: linear-gradient(135deg, #0a0f0f 0%, #1a2f1a 100%);
            min-height: 100vh;
            margin: 0;
            padding: 20px;
            font-family: 'Segoe UI', 'Cairo', system-ui, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        .container {
            max-width: 800px;
            width: 100%;
            background: rgba(10, 20, 10, 0.8);
            backdrop-filter: blur(10px);
            border: 2px solid #00ff88;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 0 40px rgba(0, 255, 136, 0.3);
        }
        h1 {
            text-align: center;
            font-size: 3.5rem;
            margin: 0 0 10px 0;
            text-shadow: 0 0 20px #00ff88;
            letter-spacing: 5px;
        }
        .v {
            color: #ffffff;
        }
        .inox {
            color: #00ff88;
        }
        .sub {
            text-align: center;
            color: #aaffaa;
            margin-bottom: 30px;
            font-size: 1.1rem;
            border-bottom: 1px solid #00ff8844;
            padding-bottom: 15px;
        }
        .card {
            background: #0d1a0d;
            border: 1px solid #00ff88;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: inset 0 0 15px #00000055;
        }
        .card-title {
            color: #00ff88;
            font-size: 1.4rem;
            margin-top: 0;
            margin-bottom: 20px;
            border-right: 5px solid #00ff88;
            padding-right: 15px;
        }
        .info-row {
            display: flex;
            margin-bottom: 12px;
            border-bottom: 1px dashed #2a4a2a;
            padding-bottom: 8px;
        }
        .label {
            width: 160px;
            color: #88cc88;
            font-weight: bold;
        }
        .value {
            color: #ffffff;
            font-family: 'Courier New', monospace;
            word-break: break-all;
            flex: 1;
        }
        .payload-hex {
            background: #050a05;
            padding: 15px;
            border-radius: 8px;
            border: 1px solid #00ff8866;
            font-family: 'Courier New', monospace;
            color: #aaffaa;
            word-break: break-all;
            font-size: 0.9rem;
            max-height: 200px;
            overflow-y: auto;
        }
        .token {
            background: #050a05;
            padding: 12px;
            border-radius: 8px;
            border: 1px solid #ffaa00;
            font-family: 'Courier New', monospace;
            color: #ffcc88;
            word-break: break-all;
            font-size: 0.9rem;
            margin-top: 10px;
        }
        .footer {
            text-align: center;
            color: #557755;
            margin-top: 20px;
            font-size: 0.85rem;
        }
        .error {
            color: #ff6666;
            background: #2a0a0a;
            border: 1px solid #ff4444;
            padding: 15px;
            border-radius: 8px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>
            <span class="v">V</span><span class="inox">!NOX</span>
        </h1>
        <div class="sub">Free Fire • Version Tracker • بروتوكول مخصص</div>
        
        {% if error %}
        <div class="card error">
            <strong>خطأ:</strong> {{ error }}
        </div>
        {% endif %}
        
        <div class="card">
            <div class="card-title">🔍 معلومات الإصدار</div>
            <div class="info-row">
                <span class="label">رابط السيرفر:</span>
                <span class="value">{{ server_url or '—' }}</span>
            </div>
            <div class="info-row">
                <span class="label">أحدث إصدار (API):</span>
                <span class="value">{{ latest_release or '—' }}</span>
            </div>
            <div class="info-row">
                <span class="label">إصدار المتجر:</span>
                <span class="value">{{ play_version or '—' }}</span>
            </div>
        </div>
        
        <div class="card">
            <div class="card-title">📦 Payload (Hex)</div>
            <div class="payload-hex">{{ payload_hex or '—' }}</div>
        </div>
        
        <div class="card">
            <div class="card-title">🔐 بيانات المصادقة</div>
            <div class="info-row">
                <span class="label">Open ID:</span>
                <span class="value">{{ open_id or '—' }}</span>
            </div>
            <div class="token">
                <strong style="color: #ffaa00;">Access Token:</strong><br>
                {{ access_token or '—' }}
            </div>
        </div>
        
        <div class="footer">
            V!NOX • يعمل على Vercel • {{ timestamp }}
        </div>
    </div>
</body>
</html>
'''

def EnV(n):
    if n < 0: raise ValueError("non-negative only")
    o = []
    while True:
        b = n & 0x7F
        n >>= 7
        o.append(b | 0x80 if n else b)
        if not n: break
    return bytes(o)

def VFi(f, v): 
    return EnV((f << 3) | 0) + EnV(v)

def LFi(f, v):
    b = v.encode() if isinstance(v, str) else v
    return EnV((f << 3) | 2) + EnV(len(b)) + b

def TerGeT(d):
    p = bytearray()
    for k, v in d.items():
        f = int(k)
        if isinstance(v, dict): 
            p += LFi(f, TerGeT(v))
        elif isinstance(v, int): 
            p += VFi(f, v)
        elif isinstance(v, (str, bytes)): 
            p += LFi(f, v)
    return bytes(p)

def AuToUpDaTE():
    try:
        # محاولة جلب الإصدار من Google Play
        result = gp_app(
            'com.dts.freefireth',
            lang='fr',
            country='fr'
        )
        version = result['version']
    except Exception as e:
        # إذا فشل نستخدم إصدار افتراضي
        version = "1.108.1"
    
    try:
        r = requests.get(
            f'https://bdversion.ggbluefox.com/live/ver.php?version={version}&lang=ar&device=android&channel=android&appstore=googleplay&region=ME&whitelist_version=1.3.0&whitelist_sp_version=1.0.0&device_name=google%20G011A&device_CPU=ARMv7%20VFPv3%20NEON%20VMH&device_GPU=Adreno%20(TM)%20640&device_mem=1993',
            timeout=10
        )
        data = r.json()
        return data.get('server_url', ''), data.get('latest_release_version', ''), version
    except:
        return "https://example.com", "1.108.1", version

@app.route('/')
def index():
    try:
        server_url, latest_release, play_version = AuToUpDaTE()
        
        ver = play_version
        fields = {
            3: "2025-11-26 01:51:28", 4: "free fire", 5: 1, 7: ver,
            8: "Android OS 9 / API-28 (PI/rel.cjw.20220518.114133)", 9: "Handheld",
            10: "MTN/Spacetel", 11: "WIFI", 12: 1280, 13: 720, 14: "240",
            15: "x86-64 SSE3 SSE4.1 SSE4.2 AVX AVX2 | 2400 | 4", 16: 3942,
            17: "Adreno (TM) 640", 18: "OpenGL ES 3.2",
            19: "Google|625f716f-91a7-495b-9f16-08fe9d3c6533", 20: "176.28.139.185",
            21: "ar", 22: "4306245793de86da425a52caadf21eed", 23: "4", 24: "Handheld",
            25: "OnePlus A5010", 29: "c69ae208fad72738b674b2847b50a3a1dfa25d1a19fae745fc76ac4a0e414c94",
            30: 1, 41: "MTN/Spacetel", 42: "WIFI", 57: "1ac4b80ecf0478a44203bf8fac6120f5",
            60: 46901, 61: 32794, 62: 2479, 63: 900, 64: 34727, 65: 46901, 66: 34727,
            67: 46901, 70: 4, 73: 1,
            74: "/data/app/com.dts.freefireth-fpXCSphIV6dKC7jL-WOyRA==/lib/arm",
            76: 1, 77: "e62ab9354d8fb5fb081db338acb33491|/data/app/com.dts.freefireth-fpXCSphIV6dKC7jL-WOyRA==/base.apk",
            78: 6, 79: 1, 81: "32", 83: "2019119026", 85: 3, 86: "OpenGLES2", 87: 255,
            88: 4, 92: 16190, 93: "3rd_party",
            94: "KqsHT8W93GdcG3ZozENfFwVHtm7qq1eRUNaIDNgRobozIBtLOiYCc4Y6zvvpcICxzQF2sOE4cbytwLs4xZbRnpRMpmWRQKmeO5vcs8nQYBhwqH7K",
            95: 111207, 97: 1, 98: 1, 99: "4", 100: "4",
            102: "\u0013R\u0011FP\u000eY\u0003IQ\u000eF\t\u0000\u0011XC9_\u0000[Q\u000fh[V\na\u0007Wm\u000f\u0003f"
        }
        
        payload = TerGeT(fields)
        open_id = fields[22]
        access_token = fields[29]
        
        return render_template_string(
            HTML_TEMPLATE,
            server_url=server_url,
            latest_release=latest_release,
            play_version=play_version,
            payload_hex=payload.hex(),
            open_id=open_id,
            access_token=access_token,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            error=None
        )
    except Exception as e:
        return render_template_string(
            HTML_TEMPLATE,
            server_url=None,
            latest_release=None,
            play_version=None,
            payload_hex=None,
            open_id=None,
            access_token=None,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            error=str(e)
        )

# للتوافق مع Vercel
def handler(request, context):
    return app(request.environ, lambda status, headers: None)

if __name__ == '__main__':
    app.run(debug=True)
