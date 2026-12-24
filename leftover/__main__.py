"""Start the loopback dashboard; no telemetry and no external assets."""
import argparse, json, os, secrets, threading, time, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from dataclasses import asdict
from .core import Monitor, History

def main():
    parser=argparse.ArgumentParser(description="Leftover local process dashboard")
    parser.add_argument("--no-browser",action="store_true")
    parser.add_argument("--demo",action="store_true",help="Illustrative data only; no scanning or process actions")
    args=parser.parse_args()
    base=Path(os.environ.get("LOCALAPPDATA") or Path.home()/".local/share")/"Leftover"
    if not args.demo: base.mkdir(parents=True,exist_ok=True)
    guard=threading.Lock()
    token=secrets.token_urlsafe(32)
    state={"rows":[],"history":[],"demo":args.demo,"port_error":False,"error":None}
    mon=Monitor() if not args.demo else None
    stop_event=threading.Event()
    def work():
        history=History(base/"history.sqlite3"); last=0
        while not stop_event.is_set():
            try:
                with guard:
                    rows=mon.scan()
                    if time.monotonic()-last>30:
                        history.sample(rows); last=time.monotonic()
                    state.update(rows=[asdict(r) for r in rows], history=history.read(),port_error=mon.port_error,error=None)
            except Exception:
                with guard: state["error"]="Scan failed. Try restarting Leftover."
            stop_event.wait(4)
    if args.demo:
        now=int(time.time())
        for project,memory,n in (("Website",1400,7),("Telegram Bot",620,3),("AI Assistant",3200,12)):
            for i in range(n):
                state["rows"].append(dict(pid=1000+len(state["rows"]),ppid=900,name=["node","python","codex"][i%3],rss=int(memory*1024*1024/n),cpu=round(1.2+i*.4,1),born=now-300,user="demo",cwd=None,project="C:/Projects/"+project,evidence="runtime",ports=[3000+i] if i==0 else [],candidate=i==1,can_stop=False))
            state["history"].extend(dict(t=now-60*(20-i),project="C:/Projects/"+project,rss=int(memory*1024*1024*(0.62+0.38*i/20)),cpu=4+i/2,count=n) for i in range(21))
    else: threading.Thread(target=work,daemon=True).start()
    static=Path(__file__).parent/"static"
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def headers_ok(self):
            return self.headers.get("Host")==f"127.0.0.1:{server.server_port}"
        def send_data(self,body,content_type,code=200):
            self.send_response(code)
            self.send_header("Content-Type",content_type)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Security-Policy","default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers(); self.wfile.write(body)
        def json(self,obj,code=200): self.send_data(json.dumps(obj).encode(),"application/json",code)
        def authorized(self):
            return self.headers_ok() and secrets.compare_digest(self.headers.get("X-Leftover-Token",""),token)
        def do_GET(self):
            if not self.headers_ok(): return self.send_error(403)
            if self.path=="/api/state":
                if not self.authorized(): return self.send_error(403)
                with guard: return self.json(state)
            mapping={"/":("index.html","text/html"),"/app.js":("app.js","text/javascript"),"/style.css":("style.css","text/css")}
            if self.path not in mapping: return self.send_error(404)
            file,kind=mapping[self.path]; self.send_data((static/file).read_bytes(),kind+"; charset=utf-8")
        def do_POST(self):
            if self.path!="/api/stop" or not self.authorized() or self.headers.get("Origin")!=f"http://127.0.0.1:{server.server_port}" or args.demo: return self.send_error(403)
            try:
                length=int(self.headers.get("Content-Length","0"))
                if not 0<length<512 or self.headers.get("Content-Type")!="application/json": return self.send_error(400)
                data=json.loads(self.rfile.read(length))
                with guard: mon.stop(int(data["pid"]),float(data["born"]))
                self.json({"ok":True})
            except (ValueError,TypeError,KeyError): self.json({"ok":False,"error":"Process not eligible or no longer running."},409)
    server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
    url=f"http://127.0.0.1:{server.server_port}/#{token}"
    print(url,flush=True)
    if not args.no_browser: webbrowser.open(url)
    tray=None
    if os.name=="nt" and not args.no_browser:
        try:
            import pystray
            from PIL import Image,ImageDraw
            icon=Image.new("RGBA",(64,64),"#111b24"); draw=ImageDraw.Draw(icon)
            draw.rounded_rectangle((10,12,53,52),radius=10,outline="#8ee5bc",width=5)
            draw.line((22,33,30,41,43,24),fill="#8ee5bc",width=5)
            tray=pystray.Icon("Leftover",icon,"Leftover",menu=pystray.Menu(pystray.MenuItem("Open dashboard",lambda: webbrowser.open(url),default=True),pystray.MenuItem("Quit",lambda: threading.Thread(target=server.shutdown,daemon=True).start())))
            tray.run_detached()
        except ImportError: pass
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        stop_event.set(); server.server_close()
        if tray: tray.stop()
if __name__=="__main__": main()
