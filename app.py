from flask import Flask, render_template_string, request
import pyautogui
import socket

app = Flask(__name__)

# Disable PyAutoGUI safety boundaries
pyautogui.FAILSAFE = False

# Mobile Web UI with Full Trackpad Gestures
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Full Touchpad</title>
    <style>
        body, html {
            margin: 0; padding: 0; width: 100%; height: 100%;
            background: #0d1117; color: #c9d1d9; overflow: hidden;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            display: flex; flex-direction: column;
        }
        #trackpad {
            flex: 1; background: #161b22;
            display: flex; align-items: center; justify-content: center;
            touch-action: none;
            border-bottom: 2px solid #30363d;
        }
        .buttons {
            height: 90px; display: flex; background: #0d1117;
        }
        .btn {
            flex: 1; background: #21262d; color: #c9d1d9;
            border: 1px solid #30363d; font-size: 16px; font-weight: bold;
            outline: none;
        }
        .btn:active { background: #1f6feb; color: #fff; }
    </style>
</head>
<body>
    <div id="trackpad">
        <p style="color: #484f58; pointer-events: none; user-select: none; text-align: center;">
            1 Finger: Move / Tap<br>
            2 Fingers: Scroll / Right-Click
        </p>
    </div>
    <div class="buttons">
        <button class="btn" id="leftBtn">Left Click</button>
        <button class="btn" id="rightBtn">Right Click</button>
    </div>

    <script>
        const trackpad = document.getElementById('trackpad');
        
        let lastX = null, lastY = null;
        let startTime = 0;
        let hasMoved = false;
        let activeTouches = 0;
        
        const moveSensitivity = 1.7;
        const scrollSensitivity = 0.8;

        trackpad.addEventListener('touchstart', (e) => {
            activeTouches = e.touches.length;
            startTime = new Date().getTime();
            hasMoved = false;

            if (activeTouches === 1) {
                lastX = e.touches[0].clientX;
                lastY = e.touches[0].clientY;
            } else if (activeTouches === 2) {
                // Initialize positions for two-finger scroll
                lastX = (e.touches[0].clientX + e.touches[1].clientX) / 2;
                lastY = (e.touches[0].clientY + e.touches[1].clientY) / 2;
            }
        });

        trackpad.addEventListener('touchmove', (e) => {
            if (activeTouches === 1 && lastX !== null && lastY !== null) {
                let currentX = e.touches[0].clientX;
                let currentY = e.touches[0].clientY;
                
                let dx = (currentX - lastX) * moveSensitivity;
                let dy = (currentY - lastY) * moveSensitivity;
                
                if (Math.abs(dx) > 1 || Math.abs(dy) > 1) {
                    hasMoved = true;
                }

                lastX = currentX;
                lastY = currentY;
                fetch(`/move?dx=${dx}&dy=${dy}`);

            } else if (activeTouches === 2 && lastX !== null && lastY !== null) {
                // Two-finger scroll logic
                let currentX = (e.touches[0].clientX + e.touches[1].clientX) / 2;
                let currentY = (e.touches[0].clientY + e.touches[1].clientY) / 2;
                
                let dy = (currentY - lastY) * scrollSensitivity;
                
                if (Math.abs(dy) > 1) {
                    hasMoved = true;
                }

                lastX = currentX;
                lastY = currentY;
                // Negative dy because phone scroll down usually maps to page down or vice versa
                fetch(`/scroll?dy=${-dy}`);
            }
        });

        trackpad.addEventListener('touchend', (e) => {
            let endTime = new Date().getTime();
            
            // If it was a quick touch with no movement
            if (!hasMoved && (endTime - startTime) < 300) {
                if (activeTouches === 1) {
                    fetch('/click'); // Tap to left-click
                } else if (activeTouches >= 2) {
                    fetch('/rightclick'); // Two-finger tap for right-click
                }
            }

            activeTouches = e.touches.length;
            if (activeTouches === 0) {
                lastX = null;
                lastY = null;
            } else if (activeTouches === 1) {
                // Reset tracking to remaining single finger
                lastX = e.touches[0].clientX;
                lastY = e.touches[0].clientY;
            }
        });

        document.getElementById('leftBtn').addEventListener('click', () => {
            fetch('/click');
        });
        
        document.getElementById('rightBtn').addEventListener('click', () => {
            fetch('/rightclick');
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/move')
def move():
    dx = float(request.args.get('dx', 0))
    dy = float(request.args.get('dy', 0))
    pyautogui.moveRel(dx, dy)
    return '', 204

@app.route('/scroll')
def scroll():
    dy = float(request.args.get('dy', 0))
    pyautogui.scroll(int(dy))
    return '', 204

@app.route('/click')
def click():
    pyautogui.click()
    return '', 204

@app.route('/rightclick')
def rightclick():
    pyautogui.rightClick()
    return '', 204

if __name__ == '__main__':
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        local_ip = s.getsockname()[0]
    except Exception:
        local_ip = '127.0.0.1'
    finally:
        s.close()
        
    print(f"\n[+] Full Touchpad Server Running!")
    print(f"[+] Open in your phone browser: http://{local_ip}:5000\n")
    
    app.run(host='0.0.0.0', port=5000)
