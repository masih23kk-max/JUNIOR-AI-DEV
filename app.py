"""Junior AI Dev local web MVP. Uses only Python standard library."""
import json, os, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
PORT = int(os.getenv("JUNIOR_PORT", "8080"))
PROVIDERS = {
    "groq": {"base_url": "https://api.groq.com/openai/v1", "model_env": "JUNIOR_GROQ_MODEL", "key_env": "JUNIOR_GROQ_API_KEY", "default_model": "openai/gpt-oss-20b"},
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "model_env": "JUNIOR_OPENROUTER_MODEL", "key_env": "JUNIOR_OPENROUTER_API_KEY", "default_model": "openrouter/free"},
    "clod": {"base_url": "https://api.clod.io/v1", "model_env": "JUNIOR_CLOD_MODEL", "key_env": "JUNIOR_CLOD_API_KEY", "default_model": "clod/trinity-mini"},
    "gemini": {"base_url": "https://generativelanguage.googleapis.com/v1beta/openai", "model_env": "JUNIOR_GEMINI_MODEL", "key_env": "JUNIOR_GEMINI_API_KEY", "default_model": "gemini-2.5-flash-lite"},
}

class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/status":
            states = {name: {"configured": bool(os.getenv(p["key_env"])), "model": os.getenv(p["model_env"], p["default_model"])} for name,p in PROVIDERS.items()}
            return self.send_json(200, {"providers": states})
        if self.path in ("/", "/index.html"):
            data = (ROOT / "web" / "index.html").read_bytes()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
        if self.path == "/style.css":
            data=(ROOT/"web"/"style.css").read_bytes()
            self.send_response(200); self.send_header("Content-Type","text/css; charset=utf-8"); self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data); return
        return self.send_json(404, {"error":"Not found"})

    def do_POST(self):
        if self.path != "/api/chat": return self.send_json(404, {"error":"Not found"})
        try:
            length=int(self.headers.get("Content-Length","0")); data=json.loads(self.rfile.read(length))
            messages=data.get("messages", []); preferred=data.get("provider","auto")
            order=([preferred] if preferred in PROVIDERS else []) + [x for x in ("groq","clod","openrouter","gemini") if x != preferred]
            failures=[]
            for name in order:
                p=PROVIDERS[name]; key=os.getenv(p["key_env"])
                if not key: continue
                payload={"model":os.getenv(p["model_env"],p["default_model"]),"messages":messages,"temperature":0.2}
                req=urllib.request.Request(p["base_url"]+"/chat/completions",data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"},method="POST")
                try:
                    with urllib.request.urlopen(req,timeout=60) as resp: result=json.loads(resp.read())
                    answer=result["choices"][0]["message"]["content"]
                    return self.send_json(200,{"answer":answer,"provider":name,"model":payload["model"]})
                except urllib.error.HTTPError as e:
                    failures.append(name+": HTTP "+str(e.code))
                except Exception as e: failures.append(name+": "+str(e)[:160])
            return self.send_json(503,{"error":"No configured provider succeeded. Set at least one API key in environment variables.","details":failures})
        except Exception as e: return self.send_json(400,{"error":str(e)})

    def log_message(self, fmt, *args): print("[Junior]", fmt % args)

if __name__ == "__main__":
    print("Junior AI Dev running at http://localhost:%s" % PORT)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
