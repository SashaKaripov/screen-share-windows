import threading, time, os, io, hashlib, sys, re, socket, select, ctypes
from http.server import HTTPServer, BaseHTTPRequestHandler
from mss import MSS
from PIL import Image
import paramiko

QUALITY = 70
SCALE = 0.5
INTERVAL = 6.0
PASSWORD = "exam2026"
PORT = 8765

frame_data = b""
frame_hash = ""
lock = threading.Lock()

def set_idle_priority():
    try:
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x00000040)
    except:
        pass

def capture_loop():
    global frame_data, frame_hash
    sct = MSS()
    mon = sct.monitors[1]
    while True:
        try:
            raw = sct.grab(mon)
            img = Image.frombytes("RGB", raw.size, raw.rgb)
            w, h = int(img.width * SCALE), int(img.height * SCALE)
            img = img.resize((w, h), Image.NEAREST)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=QUALITY)
            data = buf.getvalue()
            h2 = hashlib.md5(data).hexdigest()[:16]
            with lock:
                frame_data = data
                frame_hash = h2
            del img, raw, buf
        except:
            pass
        time.sleep(INTERVAL)

VIEWER = r"""<!DOCTYPE html><html><head><meta charset=utf-8>
<style>*{margin:0;padding:0}body{background:#111;overflow:hidden}
img{width:100vw;height:100vh;object-fit:contain;display:block}
#s{position:fixed;top:8px;right:12px;color:#0f0;font:12px monospace;opacity:.7}</style>
</head><body><img id=f><span id=s></span><script>
(function(){
var img=document.getElementById("f"),st=document.getElementById("s");
var pw="__PW__",etag="",n=0;
function poll(){
var h={};
if(etag)h["If-None-Match"]=etag;
fetch("/f/"+pw,{headers:h}).then(function(r){
if(r.status===304){st.textContent="\u2022";setTimeout(poll,3000);return}
if(!r.ok)throw new Error(r.status);
etag=r.headers.get("ETag")||"";
return r.blob()
}).then(function(b){
if(!b)return;
var u=URL.createObjectURL(b);
img.onload=function(){URL.revokeObjectURL(u);n++;st.textContent=n;setTimeout(poll,3000)};
img.onerror=function(){URL.revokeObjectURL(u);setTimeout(poll,4000)};
img.src=u
}).catch(function(){st.textContent="x";setTimeout(poll,5000)})}
poll()})();
</script></body></html>""".replace("__PW__", PASSWORD)

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path
        if p == "/" + PASSWORD:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(VIEWER.encode())
        elif p == "/f/" + PASSWORD:
            with lock:
                data = frame_data
                etag = frame_hash
            if not data:
                self.send_response(503); self.end_headers(); return
            if self.headers.get("If-None-Match", "") == etag:
                self.send_response(304); self.end_headers(); return
            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Cache-Control", "no-store")
            self.send_header("ETag", etag)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            self.send_response(403); self.end_headers()

def _relay(chan):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect(("127.0.0.1", PORT))
    except:
        chan.close(); return
    try:
        while True:
            r, _, _ = select.select([s, chan], [], [], 30)
            if s in r:
                d = s.recv(32768)
                if not d: break
                chan.sendall(d)
            if chan in r:
                d = chan.recv(32768)
                if not d: break
                s.sendall(d)
    except:
        pass
    finally:
        chan.close(); s.close()

def tunnel_loop():
    d = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
    uf = os.path.join(d, "url.txt")
    while True:
        tr = None
        try:
            sock = socket.create_connection(("localhost.run", 22), timeout=30)
            tr = paramiko.Transport(sock)
            tr.start_client()
            tr.auth_none("nokey")
            tr.set_keepalive(30)
            tr.request_port_forward("", 80)
            ch = tr.open_session(); ch.get_pty(); ch.invoke_shell()
            time.sleep(3)
            buf = b""
            for _ in range(10):
                while ch.recv_ready(): buf += ch.recv(65536)
                m = re.search(r'https://[a-z0-9]+\.lhr\.life', buf.decode("utf-8", errors="replace"))
                if m:
                    with open(uf, "w") as f: f.write(m.group(0) + "/" + PASSWORD)
                    break
                time.sleep(1)
            while tr.is_active():
                inc = tr.accept(60)
                if inc: threading.Thread(target=_relay, args=(inc,), daemon=True).start()
        except:
            pass
        finally:
            try:
                if tr: tr.close()
            except:
                pass
        time.sleep(5)

def main():
    set_idle_priority()
    threading.Thread(target=capture_loop, daemon=True).start()
    threading.Thread(target=tunnel_loop, daemon=True).start()
    time.sleep(1)
    while True:
        try:
            HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
        except:
            time.sleep(3)

if __name__ == "__main__":
    main()
