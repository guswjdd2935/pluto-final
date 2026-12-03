"""Serve the slides on localhost and let slide buttons start the fixed demo programs.

Only the three launchers below can be started. The server listens on 127.0.0.1 only,
and launch requests must carry the X-Pluto-Demo header, which other websites cannot
send cross-origin, so a random web page cannot trigger a launch.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import subprocess
import webbrowser

ROOT = Path(__file__).resolve().parent
PORT = 8765
LAUNCHERS = {
    "live": ROOT / "OFDM_distance_dataset" / "Live_Distance.bat",   # 사람 유무 실시간 판별
    "ofdm": ROOT / "OFDM_demo" / "Live_OFDM.bat",                  # 실시간 사각 스펙트럼만
    "gui": ROOT / "pluto-rf-localization" / "PLUTO_RF_SENSING" / "demo" / "run_demo.bat",  # 저장 신호 재생 GUI
}


class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        name = self.path.removeprefix("/launch/")
        target = LAUNCHERS.get(name)
        if not self.path.startswith("/launch/") or target is None:
            return self.reply(404, {"ok": False, "error": "unknown launcher"})
        if self.headers.get("X-Pluto-Demo") != "1":
            return self.reply(403, {"ok": False, "error": "missing header"})
        if not target.exists():
            return self.reply(500, {"ok": False, "error": f"not found: {target.name}"})
        # Open in its own console window so its output and errors stay visible.
        subprocess.Popen(["cmd", "/c", "start", "", str(target)], cwd=target.parent)
        print(f"launched {name}: {target}")
        return self.reply(200, {"ok": True, "launched": name})

    def reply(self, code, body):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def end_headers(self):
        # Always serve the latest slides; never let the browser reuse an old copy.
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def log_message(self, fmt, *args):
        if self.command == "POST":
            super().log_message(fmt, *args)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler, directory=str(ROOT)))
    url = f"http://127.0.0.1:{PORT}/index.html"
    print(f"슬라이드: {url}\n이 창을 닫으면 슬라이드의 실행 버튼이 동작하지 않습니다.")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
