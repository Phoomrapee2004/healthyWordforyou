import http.server
import socketserver
import webbrowser
import threading
import time

# ==========================================
# ตั้งค่ารูปภาพของคุณตรงนี้
# ==========================================
PHOTO_URL = "https://scontent.fbkk5-6.fna.fbcdn.net/v/t1.15752-9/628171969_1240478694928116_6474645836058703054_n.png?_nc_cat=102&ccb=1-7&_nc_sid=0024fc&_nc_eui2=AeFltkJPRYLllBy6WOYYw9w37bRFqbWbVP_ttEWptZtU_y84Yc9ltz_trKpNYYmofGws4uQa0t7KZ8sEnfn0tXgL&_nc_ohc=hbe6QpnYrngQ7kNvwHhAZJa&_nc_oc=AdmF9GOdqEzfO0jgUH_CwIU7YyUnbSpC_kOBP6vfqIcxwN7GRHVclDaZ0TfcTXTKKos&_nc_ad=z-m&_nc_cid=0&_nc_zt=23&_nc_ht=scontent.fbkk5-6.fna&oh=03_Q7cD4gGhHG-XUN8XZDjgcmqeV8-xWwVkm1YtNMg6amxfoHYa_g&oe=69B52669" 

# ==========================================
# ส่วนของหน้าตาจดหมาย (HTML/CSS/JS)
# ==========================================
GIFT_HTML = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>A Special Letter for You 🤍 Korya </title>
    <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;700&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.5.1/dist/confetti.browser.min.js"></script>
    <style>
        :root {{
            --accent: #ffb7d9;
            --deep-accent: #ff4d94;
            --soft-bg: #fff5f8;
            --final-gold: #ffd700;
        }}

        body {{
            margin: 0; padding: 0;
            display: flex; justify-content: center; align-items: center;
            min-height: 100vh; background: var(--soft-bg);
            font-family: 'Sarabun', sans-serif; overflow: hidden;
            touch-action: manipulation;
        }}

        .envelope-wrapper {{
            position: relative; width: 320px; height: 220px;
            background: var(--accent); border-radius: 0 0 15px 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            cursor: pointer; transition: 0.4s; z-index: 10;
        }}

        .envelope-wrapper::before {{
            content: ""; position: absolute; top: 0; z-index: 10;
            border-top: 130px solid #ffcae3;
            border-left: 160px solid transparent; border-right: 160px solid transparent;
            transform-origin: top; transition: 0.6s cubic-bezier(0.4, 0, 0.2, 1);
        }}

        .polaroid {{
            position: absolute; top: 10px; left: 50%;
            width: 160px; background: white; padding: 8px 8px 20px 8px;
            transform: translateX(-50%) scale(0.5);
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            transition: 0.8s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            z-index: 1; opacity: 0;
        }}

        .polaroid img {{ width: 100%; height: 160px; object-fit: cover; border-radius: 2px; }}

        .letter {{
            position: absolute; bottom: 10px; left: 10px;
            width: 300px; height: 180px; background: #fff;
            padding: 20px; box-sizing: border-box; text-align: center;
            border-radius: 8px; transition: 0.6s; z-index: 5;
            display: flex; flex-direction: column; align-items: center;
            box-shadow: 0 0 10px rgba(0,0,0,0.05);
            overflow-y: auto;
        }}

        .open.envelope-wrapper::before {{ transform: rotateX(180deg); z-index: 2; }}
        
        .open .polaroid {{ 
            transform: translateX(10%) translateY(-320px) rotate(8deg) scale(1.1); 
            opacity: 1; 
            z-index: 15; 
        }}
        
        .open .letter {{ 
            transform: translateY(-80px); 
            height: 320px; 
            z-index: 12; 
            box-shadow: 0 10px 30px rgba(0,0,0,0.15); 
            justify-content: flex-start;
            padding-top: 20px;
        }}

        #msg-text {{
            font-size: 15px; color: #444; line-height: 1.6;
            margin-top: 10px; min-height: 60px;
            padding: 0 5px; font-weight: 400;
            white-space: pre-line; /* รองรับการขึ้นบรรทัดใหม่ */
        }}

        .heart-seal {{
            position: absolute; top: 100px; left: 135px;
            width: 50px; height: 50px; background: var(--deep-accent);
            border-radius: 50%; color: white; display: flex;
            justify-content: center; align-items: center; font-size: 24px;
            z-index: 11; transition: 0.4s; box-shadow: 0 5px 15px rgba(255,77,148,0.4);
        }}

        .open .heart-seal {{ opacity: 0; transform: scale(0); }}

        #btn-action {{
            margin-top: auto; padding: 10px 20px;
            background: linear-gradient(45deg, var(--accent), var(--deep-accent));
            color: white; border: none; border-radius: 25px;
            font-weight: bold; cursor: pointer; display: none;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            font-family: 'Sarabun';
            transition: 0.3s;
            width: 90%;
            font-size: 14px;
        }}

        #btn-action.final-btn {{
            background: linear-gradient(45deg, #FF512F, #DD2476);
            animation: pulse 1.5s infinite;
        }}

        @keyframes pulse {{
            0% {{ transform: scale(1); }}
            50% {{ transform: scale(1.05); }}
            100% {{ transform: scale(1); }}
        }}

        .open #btn-action {{ display: block; animation: fadeIn 1s; }}

        @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    </style>
</head>
<body>

    <div class="envelope-wrapper" id="env" onclick="openEnvelope()">
        <div class="polaroid">
            <img src="{PHOTO_URL}" alt="Memory">
            <p style="margin: 8px 0 0 0; font-size: 11px; color: #888; text-align: center;">Best Memory ✨</p>
        </div>
        <div class="letter">
            <h3 style="margin:0; color:var(--deep-accent); font-size: 18px;">To My Bestie</h3>
            <p id="msg-text"></p>
            <button id="btn-action" onclick="changeQuote(event)">รับกำลังใจจากนายภูมิรพี 💖</button>
        </div>
        <div class="heart-seal">❤️</div>
    </div>

    <script>
        const MESSAGES = [
            "ขอบคุณที่โลกนี้มีกออยู่ข้างๆ นะ ยิ้มเยอะๆ นะ 😊",
            "เหนื่อยก็พักนะ แต่อย่ายอมแพ้ กอยังมีชั้นอยู่ตรงนี้เสมอ 🤝",
            "วันนี้กอทำเต็มที่แล้วนะ พรุ่งนี้ค่อยเริ่มต้นใหม่ด้วยกัน 🌈",
            "ความสุขไม่ได้อยู่ไกล ลองเริ่มจากการรักตัวเองดูนะ ✨",
            "กอคือคนโปรดของเราเสมอ ไม่ว่าโลกจะเป็นยังไงก็ตาม 💖",
            "ไม่ว่ากอจะผิดหวังอะไรมาก็ขอให้รู้ว่าชั้นยังอยู่ตรงนี้นะ 🌿"
        ];

        const FINAL_MESSAGE = "ความในใจจากชั้นนะ...\\n\\nขอบคุณมากจริงๆ ที่กอดีต่อเค้ามาตลอด ไม่ว่ากอจะเจอเรื่องที่ยากแค่ไหน หรือเรื่องที่กออึดอัดในใจ ก้าอยากบอกว่ากอไม่ได้เดินคนเดียวหรอกนะ\\n\\nกอเก่งกว่าที่ตัวเองคิด และเข้มแข็งกว่าที่ตัวเองรู้เยอะเลย พักผ่อนให้เต็มที่แล้วกลับมาสดใสในแบบของกอนะ ก้าคอยซัพพอร์ตอยู่ตรงนี้เสมอ! ✌️🌟";

        let isOpened = false;
        let msgIndex = 0;
        let showFinal = false;

        function openEnvelope() {{
            if(!isOpened) {{
                isOpened = true;
                document.getElementById('env').classList.add('open');
                setTimeout(() => {{
                    typeWriter(MESSAGES[0]);
                    fireConfetti();
                }}, 600);
            }}
        }}

        function typeWriter(text) {{
            let i = 0;
            const target = document.getElementById('msg-text');
            target.innerHTML = "";
            function typing() {{
                if (i < text.length) {{
                    target.innerHTML += text.charAt(i);
                    i++;
                    setTimeout(typing, 40);
                }}
            }}
            typing();
        }}

        function changeQuote(e) {{
            e.stopPropagation();
            const btn = document.getElementById('btn-action');

            if (showFinal) {{
                // เมื่อกดปุ่มสุดท้าย
                typeWriter(FINAL_MESSAGE);
                btn.style.display = "none"; // ซ่อนปุ่มไปเลยหลังจากกดอันสุดท้าย
                fireFinalConfetti();
                return;
            }}

            msgIndex++;
            
            if (msgIndex < MESSAGES.length) {{
                typeWriter(MESSAGES[msgIndex]);
                fireConfetti();
            }} else {{
                // เมื่อวนกลับมาอันแรก
                msgIndex = 0;
                typeWriter(MESSAGES[msgIndex]);
                btn.innerText = "สุดท้ายนี้ลองกดดูนะ ✨";
                btn.classList.add('final-btn');
                showFinal = true;
                fireConfetti();
            }}
        }}

        function fireConfetti() {{
            confetti({{
                particleCount: 100,
                spread: 70,
                origin: {{ y: 0.7 }},
                colors: ['#ffb7d9', '#ff4d94', '#ffffff']
            }});
        }}

        function fireFinalConfetti() {{
            var duration = 3 * 1000;
            var end = Date.now() + duration;

            (function frame() {{
              confetti({{
                particleCount: 5,
                angle: 60,
                spread: 55,
                origin: {{ x: 0 }},
                colors: ['#ff4d94', '#ffd700']
              }});
              confetti({{
                particleCount: 5,
                angle: 120,
                spread: 55,
                origin: {{ x: 1 }},
                colors: ['#ff4d94', '#ffd700']
              }});

              if (Date.now() < end) {{
                requestAnimationFrame(frame);
              }}
            }}());
        }}
    </script>
</body>
</html>
"""

class SimpleHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(GIFT_HTML.encode('utf-8'))
    def log_message(self, format, *args): return

def run_server():
    PORT = 8000
    socketserver.TCPServer.allow_reuse_address = True
    try:
        with socketserver.TCPServer(("", PORT), SimpleHandler) as httpd:
            print(f"Server started at http://localhost:{PORT}")
            httpd.serve_forever()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    threading.Thread(target=run_server, daemon=True).start()
    time.sleep(1.5)
    webbrowser.open(f"http://localhost:8000")
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt: pass