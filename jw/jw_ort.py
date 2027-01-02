# Mum verisi + motoru calistirma. Spot varsa spot, yoksa vadeli mumlari kullanilir (grafikteki gibi).
from bisect import bisect_left
import json, time, urllib.request, urllib.error, os
from pine_rt import veri, tfbilgi, GUN
import jw_motor as M
SPOT = "https://data-api.binance.vision/api/v3/"
FAPI = ["https://www.binance.com/fapi/v1/", "https://fapi.binance.com/fapi/v1/"]
ARA = {"240": "4h", "D": "1d", "1D": "1d", "W": "1w", "1W": "1w", "M": "1M"}
SURE = {"240": 4*3600000, "D": GUN, "1D": GUN, "W": 7*GUN, "1W": 7*GUN, "M": None}
PIYASA = ["BITSTAMP:BTCUSD", "BITSTAMP:ETHUSD", "CRYPTOCAP:USDT.D", "CRYPTOCAP:OTHERS", "CRYPTOCAP:TOTAL3", "TVC:DXY"]


def al(u):
    for d in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (418, 429): time.sleep(15*(d+1)); continue
            if e.code in (400, 404): raise
            time.sleep(1+d)
        except Exception: time.sleep(1+d)
    raise IOError("indirilemedi: "+u.split("?")[0])


def fapi(yol):
    h = None
    for k in FAPI:
        try: return al(k+yol)
        except Exception as e: h = e
    raise h


def mum_cek(ad, vadeli, tf, adet, simdi, bas=None):
    """kapanmis mumlar (acik mum dahil degil); bas verilirse o zamandan itibaren"""
    L = []; son = simdi-1; lim = min(1000, max(adet+1, 50))
    while len(L) < adet:
        q = "klines?symbol=%s&interval=%s&limit=%d&endTime=%d" % (ad, ARA[tf], lim, son); p = fapi(q) if vadeli else al(SPOT+q)
        if not p: break
        L = [[int(x[0])]+[float(y) for y in x[1:6]]+[int(x[6])] for x in p]+L; son = L[0][0]-1
        if len(p) < lim or (bas and L[0][0] <= bas): break
    L = [x for x in L if not bas or x[0] >= bas][-adet:] if bas or len(L) > adet else L
    return [x[:6] for x in L], (L[-1][6] < simdi if L else True)


class Ort:
    """ortam: bir coin + ortak piyasa verisi"""
    onbellek = {}; piyasa = {}; ozel = {"prog_sec1", "prog_sec2"}; vmum = 300    # vmum: 4S yesil isik icin okunan vadeli mum sayisi
    def __init__(s, ad, vadeli, simdi): s.ad, s.vadeli, s.simdi, s.tid, s.D, s.bas = ad, vadeli, simdi, "BINANCE:"+ad+(".P" if vadeli else ""), {}, 0
    def koy(s, tf, m): s.D["D" if tf == "1D" else tf] = veri(m, SURE[tf])
    def veri(s, sym, tf):
        tf = {"1D": "D", "1W": "W", "1M": "M"}.get(tf, tf)
        if sym == s.tid:
            if tf not in s.D: s.koy(tf, mum_cek(s.ad, s.vadeli, tf, 2000, s.simdi)[0])
            return s.D[tf]
        if tf == "240" and not s.vadeli and sym.endswith("USDT.P"):
            if sym not in s.D:
                try: m, k = mum_cek(sym[8:-2], True, tf, s.vmum, s.simdi); m = m if k else m[:-1]; s.D[sym] = veri(m, SURE[tf]) if m else None
                except urllib.error.HTTPError as e:
                    if e.code not in (400, 404): raise
                    s.D[sym] = None                                          # vadelisi yok
            return s.D[sym]
        if tf != "D" or sym not in s.piyasa: return None
        D = s.piyasa[sym]; k = bisect_left(D[5], s.bas//GUN*GUN)            # TradingView ortak veriyi grafigin 2000 mumluk araliginin basindan verir
        return tuple(x[k:] for x in D)


def piyasa_cek(simdi, n=5000):
    import sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    from tv_ws import mumlar
    for k in PIYASA:
        for d in range(4):
            try: m = mumlar(k, "1D", n)
            except Exception: m = None
            if m: break
            time.sleep(3)
        if not m: raise IOError("piyasa verisi gelmedi: "+k)
        Ort.piyasa[k] = veri([x[:6] for x in m], GUN)


def calistir(ad, vadeli, tf, m, simdi, bas=0):
    """m: grafikteki kapanmis mumlar -> [(alarm1..21), ...] (bas'tan itibaren)"""
    o = Ort(ad, vadeli, simdi); D = veri(m, SURE[tf]); o.bas = min(m[0][0], m[-1][0]-1998*SURE[tf]); o.D["D" if tf == "1D" else tf] = D if tf != "1D" else None
    if tf == "1D": o.koy("1D", m)
    taban = ad[:-4]; SI = dict(type="crypto", prefix="BINANCE", basecurrency=taban, currency="USDT", tickerid=o.tid, ticker=ad+(".P" if vadeli else ""), mintick=min(1e-6, m[-1][4]*1e-5), volumetype="base")
    return M.prog_ana(o, D, SI, tfbilgi(tf), bas)
