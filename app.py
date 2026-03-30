import flask
import requests
import json
import os
import subprocess

app = flask.Flask(__name__)

VLLM_NODES = [
    {"name": "14B Primary", "url": "http://localhost:8000", "key": "vllm-local"},
    {"name": "3B Sub", "url": "http://localhost:8002", "key": "vllm-local"}
]

@app.route('/')
def index():
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Sovereign vLLM Monitor</title>
        <style>
            body { font-family: 'JetBrains Mono', monospace; background: #0a0a0a; color: #00ff88; padding: 40px; }
            .node { border: 1px solid #333; padding: 20px; margin-bottom: 20px; border-radius: 12px; background: #111; box-shadow: 0 4px 20px rgba(0,255,136,0.1); }
            .status-ok { color: #00ff88; }
            .status-err { color: #ff3366; }
            .vram-bar { background: #222; height: 10px; border-radius: 5px; margin-top: 10px; overflow: hidden; }
            .vram-fill { background: #00ff88; height: 100%; transition: width 0.5s; }
            h1 { font-size: 32px; letter-spacing: -1px; margin-bottom: 40px; }
            pre { font-size: 12px; color: #888; }
        </style>
        <script>
            setInterval(() => location.reload(), 5000);
        </script>
    </head>
    <body>
        <h1>Sovereign vLLM Monitor</h1>
        <div id="nodes">
    """
    
    for node in VLLM_NODES:
        status_class = "status-err"
        status_text = "OFFLINE"
        info = ""
        try:
            resp = requests.get(f"{node['url']}/v1/models", headers={"Authorization": f"Bearer {node['key']}"}, timeout=2)
            if resp.status_code == 200:
                status_class = "status-ok"
                status_text = "ONLINE"
                models = resp.json().get('data', [])
                if models:
                    info = models[0].get('id')
        except:
            pass
            
        html += f"""
        <div class="node">
            <h3>{node['name']} <span class="{status_class}">({status_text})</span></h3>
            <p>{node['url']} | <strong>{info}</strong></p>
        </div>
        """

    # Add GPU Status
    try:
        gpu_info = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"]).decode().strip().split(",")
        used = int(gpu_info[0])
        total = int(gpu_info[1])
        percent = (used / total) * 100
        html += f"""
        <div class="node">
            <h3>NVIDIA RTX 3090 Status</h3>
            <p>VRAM: {used}MB / {total}MB ({percent:.1f}%)</p>
            <div class="vram-bar"><div class="vram-fill" style="width: {percent}%"></div></div>
        </div>
        """
    except:
        html += "<div class='node'><p>GPU Monitoring Unavailable</p></div>"

    html += """
        </div>
        <p style="font-size: 10px; color: #333;">Refreshes every 5 seconds. Sovereign Stack v1.0</p>
    </body>
    </html>
    """
    return html

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)
