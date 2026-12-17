#!/usr/bin/env python3
"""BotBox — раннер ботов для Termux.
secrets.env заполняет только владелец. Ассистент видит лишь ИМЕНА ключей.
Значения подставляются в окружение бота при запуске, в логах маскируются."""
import json, os, subprocess, threading, time, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOME = Path(os.environ.get("BOTBOX_HOME", Path.home() / "botbox"))
BOTS = HOME / "bots"
SECRETS = HOME / "secrets.env"
PORT = 8787
procs, logs = {}, {}

def load_secrets():
    d = {}
    if SECRETS.exists():
        for line in SECRETS.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                d[k.strip()] = v.strip()
    return d

def save_secret(k, v):
    if not re.fullmatch(r"[A-Z0-9_]+", k):
        raise ValueError("имя ключа: A-Z 0-9 _")
    d = load_secrets(); d[k] = v
    SECRETS.write_text("".join(f"{a}={b}\n" for a, b in d.items()))
    os.chmod(SECRETS, 0o600)

def mask(text):
    for v in load_secrets().values():
        if len(v) >= 4:
            text = text.replace(v, "***")
    return text

def read_cfg(name):
    # bot.json: {"cmd": "python main.py", "env": ["TG_TOKEN"], "restart": true}
    return json.loads((BOTS / name / "bot.json").read_text())

def list_bots():
    out = []
    if BOTS.exists():
        for p in sorted(BOTS.iterdir()):
            if (p / "bot.json").exists():
                pr = procs.get(p.name)
                out.append({"name": p.name, "running": bool(pr and pr.poll() is None)})
    return out

def pump(name, pr):
    buf = logs.setdefault(name, [])
    for line in pr.stdout:
        buf.append(mask(line.rstrip()))
        del buf[:-500]

def start(name):
    if name in procs and procs[name].poll() is None:
        return
    cfg, sec = read_cfg(name), load_secrets()
    env = dict(os.environ)
    missing = [k for k in cfg.get("env", []) if k not in sec]
    if missing:
        raise ValueError("нет ключей: " + ", ".join(missing))
    for k in cfg.get("env", []):
        env[k] = sec[k]
    pr = subprocess.Popen(cfg["cmd"], shell=True, cwd=BOTS / name, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    procs[name] = pr
    threading.Thread(target=pump, args=(name, pr), daemon=True).start()

def stop(name):
    pr = procs.get(name)
    if pr and pr.poll() is None:
        pr.terminate()
        try: pr.wait(5)
        except subprocess.TimeoutExpired: pr.kill()

def watchdog():
    while True:
        time.sleep(10)
        for name, pr in list(procs.items()):
            try:
                if pr.poll() is not None and read_cfg(name).get("restart"):
                    logs.setdefault(name, []).append("[botbox] перезапуск")
                    start(name)
            except Exception:
                pass

PAGE = (Path(__file__).parent / "panel.html")

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, obj, ctype="application/json"):
        body = obj if isinstance(obj, bytes) else json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path == "/":
            return self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/bots": return self.send(200, list_bots())
        if self.path == "/api/keys":  # только имена!
            return self.send(200, sorted(load_secrets().keys()))
        if self.path.startswith("/api/logs/"):
            return self.send(200, logs.get(self.path[10:], [])[-200:])
        self.send(404, {"err": "нет"})
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(n) or b"{}")
        try:
            act = self.path.rsplit("/", 1)[-1]
            if act == "secret": save_secret(data["key"], data["value"])
            elif act == "start": start(data["name"])
            elif act == "stop": stop(data["name"])
            elif act == "restart": stop(data["name"]); start(data["name"])
            else: return self.send(404, {"err": "нет"})
            self.send(200, {"ok": True})
        except Exception as e:
            self.send(400, {"err": mask(str(e))})

if __name__ == "__main__":
    BOTS.mkdir(parents=True, exist_ok=True)
    SECRETS.touch(mode=0o600, exist_ok=True)
    threading.Thread(target=watchdog, daemon=True).start()
    print(f"BotBox: http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
