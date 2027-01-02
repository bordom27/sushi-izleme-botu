# TradingView veri akışından (oturumsuz) mum çekme — yalnız Python standart kütüphanesi.
# Kullanım: from tv_ws import mumlar; mumlar("CRYPTOCAP:USDT.D", "1D", 500) → [[t_ms, o, h, l, c, v], ...]
import socket, ssl, os, base64, json, random, string, struct, re, time
HOST = "data.tradingview.com"
def _rs(n=12): return "".join(random.choice(string.ascii_lowercase) for _ in range(n))
class _WS:
    def __init__(self):
        raw = socket.create_connection((HOST, 443), timeout=20)
        self.s = ssl.create_default_context().wrap_socket(raw, server_hostname=HOST)
        key = base64.b64encode(os.urandom(16)).decode()
        req = ("GET /socket.io/websocket?from=chart%2F&type=chart HTTP/1.1\r\nHost: " + HOST + "\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               "Sec-WebSocket-Key: " + key + "\r\nSec-WebSocket-Version: 13\r\nOrigin: https://www.tradingview.com\r\nUser-Agent: Mozilla/5.0\r\n\r\n")
        self.s.sendall(req.encode()); hdr = b""
        while b"\r\n\r\n" not in hdr: hdr += self.s.recv(1)
        if b" 101 " not in hdr.split(b"\r\n")[0]: raise RuntimeError(hdr[:200])
        self.buf = b""
    def send(self, txt):
        d = txt.encode(); m = os.urandom(4); n = len(d)
        h = bytes([0x81]) + (bytes([0x80 | n]) if n < 126 else bytes([0x80 | 126]) + struct.pack(">H", n) if n < 65536 else bytes([0x80 | 127]) + struct.pack(">Q", n))
        self.s.sendall(h + m + bytes(b ^ m[i % 4] for i, b in enumerate(d)))
    def _need(self, n):
        while len(self.buf) < n:
            c = self.s.recv(65536)
            if not c: raise RuntimeError("bağlantı kapandı")
            self.buf += c
    def recv(self):
        out = b""
        while True:
            self._need(2); b0, b1 = self.buf[0], self.buf[1]; n = b1 & 0x7F; p = 2
            if n == 126: self._need(4); n = struct.unpack(">H", self.buf[2:4])[0]; p = 4
            elif n == 127: self._need(10); n = struct.unpack(">Q", self.buf[2:10])[0]; p = 10
            self._need(p + n); out += self.buf[p:p + n]; self.buf = self.buf[p + n:]
            if b0 & 0x80: return out.decode("utf-8", "replace")
def _paket(f, p): m = json.dumps({"m": f, "p": p}, separators=(",", ":")); return "~m~%d~m~%s" % (len(m), m)
def mumlar(sym, tf="1D", n=500, deneme=3):
    for k in range(deneme):
        try:
            ws = _WS(); cs = "cs_" + _rs()
            ws.send(_paket("set_auth_token", ["unauthorized_user_token"])); ws.send(_paket("chart_create_session", [cs, ""]))
            ws.send(_paket("resolve_symbol", [cs, "sds_sym_1", "=" + json.dumps({"symbol": sym, "adjustment": "splits"})]))
            ws.send(_paket("create_series", [cs, "sds_1", "s1", "sds_sym_1", tf, n, ""]))
            rows = None; t0 = time.time()
            while time.time() - t0 < 25:
                msg = ws.recv()
                for hb in re.findall(r"~m~\d+~m~(~h~\d+)", msg): ws.send("~m~%d~m~%s" % (len(hb), hb))
                for part in re.split(r"~m~\d+~m~", msg):
                    if not part.startswith("{"): continue
                    try: j = json.loads(part)
                    except Exception: continue
                    if j.get("m") in ("timescale_update", "du"):
                        s = j["p"][1].get("sds_1", {}).get("s")
                        if s: rows = [[int(x["v"][0] * 1000)] + list(x["v"][1:6]) + ([0] * (6 - len(x["v"][:6]))) for x in s]
                    if j.get("m") == "series_completed" and rows is not None:
                        ws.s.close(); return [r[:6] for r in rows]
                    if j.get("m") in ("symbol_error", "series_error", "critical_error"): raise RuntimeError(str(j)[:200])
            ws.s.close()
            if rows: return [r[:6] for r in rows]
        except Exception as e:
            if k == deneme - 1: raise
            time.sleep(2)
    return []
if __name__ == "__main__":
    import sys
    r = mumlar(sys.argv[1] if len(sys.argv) > 1 else "CRYPTOCAP:USDT.D", "1D", 400)
    print(len(r), r[0], r[-1])
