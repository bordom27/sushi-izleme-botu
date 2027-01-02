# JW Klon -> Telegram. Kapanan 4 saatlik (ve gunluk) mumlarda grafikte cikan sinyalleri gonderir.
#   python jw_tara.py [--bekle] [--deneme] [--kuru] [--coin BTCUSDT,ETHUSDT]
# --bekle: siradaki 4S kapanisi 100 dakikadan yakinsa bekler. --deneme: son 7 gunun sinyallerini "deneme" basligiyla yollar, durumu degistirmez.
# --kuru: gondermez, ekrana yazar. Ortam: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
import sys, os, json, time, html, urllib.request, urllib.parse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import jw_ort as J
import jw_motor as M
import urllib.error
B = os.path.dirname(os.path.abspath(__file__)); PARCA = [int(x) for x in os.environ.get("JW_PARCA", "0/1").split("/")]; DUR = os.path.join(B, "jw_durum_%d.json" % PARCA[0]); S4 = 14400000; GUN = 86400000
AD = {"JW Sarı": ("🟢", "Sarı çizgi"), "JW P sat": ("🔴", "P sat"), "JW DİP+": ("🟢", "DİP+"), "JW Sarı dip üçgeni": ("🟢", "Sarı üçgen ▲ (dip)"), "JW Up": ("🟢", "Up"), "JW Down": ("🔴", "Down"), "JW P (uyumsuz sat)": ("🔴", "Kırmızı P"),
      "JW Kanal 2 boğa": ("🟢", "Boğa"), "JW Mega Boğa+": ("🟢", "Mega Boğa+"), "JW GÜVENLİ AL": ("🟢", "AL"), "JW GÜVENLİ SAT": ("🔴", "SAT"), "JW NORMAL AL": ("🟢", "al"), "JW NORMAL SAT": ("🔴", "sat"), "JW Sarı üçgen": ("🔴", "Sarı üçgen ▼"),
      "JW Mor": ("🔴", "Mor çizgi"), "JW Sell": ("🔴", "Sell"), "JW SC (satış klimaksı)": ("🟢", "SC"), "JW Buy": ("🟢", "Buy"), "JW P al": ("🟢", "P al"), "JW Yeşil ışık": ("🟢", "Yeşil ışık"), "JW Kırmızı ışık": ("🔴", "Kırmızı ışık")}
RENK = {"JW Sarı üçgen": ("y78Uc", ("m83UcB",)), "JW Sell": ("y78Se", ("m80SeB", "m81SeB")), "JW Buy": ("y78Bu", ("m80BuB",))}
SABIT = {"USDC", "FDUSD", "TUSD", "USDP", "USD1", "RLUSD", "XUSD", "USDE", "BFUSD", "EUR", "DAI", "USDS", "PYUSD"}


def coinler():
    f = [x for x in J.fapi("exchangeInfo")["symbols"] if x["status"] == "TRADING" and x["contractType"] == "PERPETUAL" and x["quoteAsset"] == "USDT" and x.get("underlyingType", "COIN") == "COIN" and x["baseAsset"] not in SABIT and x["symbol"].isascii()]
    s = {x["symbol"] for x in J.al(J.SPOT+"exchangeInfo?permissions=SPOT&symbolStatus=TRADING&showPermissionSets=false")["symbols"] if x["status"] == "TRADING"}; o = []
    for x in f:
        a = x["symbol"]; k = a[4:] if a.startswith("1000") and a not in s else a
        o.append((k, False) if k in s else (a, True))
    return sorted(set(o))


def isle(g):
    ad, vad, tf, ilk, simdi = g
    try:
        m, kapali = J.mum_cek(ad, vad, tf, 2001, simdi); m = (m if kapali else m[:-1])[-2000:]
        k = [q for q, x in enumerate(m) if x[0] >= ilk]
        if len(m) < 30 or not k: return ad, None, []
        R = J.calistir(ad, vad, tf, m, simdi, k[0]); o = []
        for x, r in zip(m[k[0]:], R):
            ek = dict(zip(M.EK, r[len(M.ALARM):]))
            for a, y in zip(M.ALARM, r):
                if y and y == y:
                    n, b = RENK.get(a, (None, ())); o.append((ad, vad, tf, x[0], a, x[4], 2 if any(ek[z] is True for z in b) else 0 if n and ek[n] is not True else 1))
        return ad, None, o
    except Exception as e: return ad, type(e).__name__, []       # ayrinti yazilmaz: kayitlar herkese acik


def kur(yol):
    import pickle
    with open(yol, "rb") as f: J.Ort.piyasa = pickle.load(f)


def tara(tf, ilk, simdi, liste):
    G = [(a, v, tf, ilk, simdi) for a, v in liste]
    import pickle, tempfile; yol = os.path.join(tempfile.gettempdir(), "jw_piyasa.pkl")
    with open(yol, "wb") as f: pickle.dump(J.Ort.piyasa, f)
    with ProcessPoolExecutor(int(os.environ.get("JW_ISCI", 0)) or min(6, (os.cpu_count() or 2)+1), initializer=kur, initargs=(yol,)) as h: R = list(h.map(isle, G, chunksize=2))
    H = [(a, e) for a, e, _ in R if e]; print(tf, "taranan", len(R), "hata", len(H), H[:8], flush=True)
    return [q for _, _, o in R for q in o], H


def fiyat(x): return ("%.4g" % x if x < 1000 else "%.0f" % x) if x >= 1e-4 else "%.3e" % x


def satir(q):
    ad, vad, tf, t, a, f, g = q; r, n = AD[a]; s = ad+(".P" if vad else ""); ac = t+(S4 if tf == "240" else GUN)+3*3600000
    u = "https://www.tradingview.com/chart/?"+urllib.parse.urlencode({"symbol": "BINANCE:"+s, "interval": "240" if tf == "240" else "1D"})
    return '%s <b>%s</b> · %s · <b>%s</b>%s\n     fiyat %s · mum kapanışı %s · <a href="%s">grafik</a>' % (r, html.escape(s), "4S" if tf == "240" else "1G", html.escape(n), (" ⭐ GÜÇLÜ (büyük işaret)", "", " (gri, zayıf)")[{2: 0, 1: 1, 0: 2}[g]], fiyat(f), time.strftime("%d.%m %H:%M", time.gmtime(ac/1000)), html.escape(u))


def gonder(metin, kuru):
    if kuru: print(metin); return
    d = urllib.parse.urlencode({"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": metin, "parse_mode": "HTML", "disable_web_page_preview": "true"}).encode()
    for k in range(5):
        try:
            with urllib.request.urlopen("https://api.telegram.org/bot%s/sendMessage" % os.environ["TELEGRAM_BOT_TOKEN"], d, timeout=25) as r:
                if json.loads(r.read()).get("ok"): print("telegram: gonderildi", flush=True); return
        except urllib.error.HTTPError as e: print("telegram hata kodu", e.code, flush=True)
        except Exception as e: print("telegram", type(e).__name__, flush=True)
        time.sleep(3*(k+1))
    raise SystemExit("Telegram'a gonderilemedi")


def yolla(Q, bas, kuru):
    Q = sorted(Q, key=lambda q: (-q[6], q[2] == "240", q[0])); P, p = [], bas
    for q in Q:
        s = satir(q)
        if len(p)+len(s) > 3800: P.append(p); p = bas
        p += "\n\n"+s
    for p in P+[p]: gonder(p, kuru)


def main():
    A = sys.argv[1:]; kuru, deneme = "--kuru" in A, "--deneme" in A; simdi = int(time.time()*1000)
    try: D = json.load(open(DUR, encoding="utf-8"))
    except FileNotFoundError: D = {}
    if "--bekle" in A:
        kal = (S4-simdi % S4)/1000
        if kal <= 6000 and D.get("240", 0) >= simdi//S4*S4-S4: print("kapanisa %.0f dk, bekleniyor" % (kal/60), flush=True); time.sleep(kal+15); simdi = int(time.time()*1000)
    liste = coinler()[PARCA[0]::PARCA[1]]                         # is akisi coinleri parcalara bolup ayni anda tarar
    if "--coin" in A: s = set(A[A.index("--coin")+1].split(",")); liste = [x for x in liste if x[0] in s]
    IS = {}                                                       # tf -> (taranacak ilk mum, son kapanan mum)
    for tf, sr in (("240", S4), ("1D", GUN)):
        son = simdi//sr*sr-sr; once = D.get(tf)
        ilk = max(once+sr, son-2*sr) if once is not None else son
        if deneme: ilk = son-7*GUN+sr
        if ilk <= son: IS[tf] = (ilk, son)
    if not IS: print("yeni kapanan mum yok"); return
    print(len(liste), "coin", IS, flush=True); J.piyasa_cek(simdi); T = []
    for tf, (ilk, son) in IS.items():                             # her zaman dilimi biter bitmez gonderilir
        t0 = time.time(); Q, H = tara(tf, ilk, simdi, liste)
        if H:
            time.sleep(5); o2, H2 = tara(tf, ilk, simdi, [x for x in liste if x[0] in {a for a, _ in H}]); Q += o2
            if len(H2) > len(liste)*.1: raise SystemExit("cok fazla coin okunamadi: %d" % len(H2))
        print(tf, "sinyal", len(Q), "sure %.0f sn" % (time.time()-t0), flush=True)
        if deneme: T += Q; continue
        gg = D.get("giden", []); k = lambda q: "%s|%s|%d|%s" % (q[0], q[2], q[3], q[4]); Q = [q for q in Q if k(q) not in gg]
        if Q: yolla(Q, "📊 <b>JW Klon — yeni sinyal</b>", kuru)
        if kuru: continue
        D[tf] = son; D["giden"] = (gg+[k(q) for q in Q])[-400:]; json.dump(D, open(DUR, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    if deneme and (T or PARCA[0] == 0): yolla(T, "🧪 <b>JW Klon deneme mesajı</b> — bağlantı çalışıyor.\nSon 7 günde grafiklerde çıkan sinyaller (bölüm %d/%d):" % (PARCA[0]+1, PARCA[1])+("" if T else "\n\nYok."), kuru)

if __name__ == "__main__":
    import faulthandler; faulthandler.dump_traceback_later(int(os.environ.get("JW_SINIR", 0)) or 7200, exit=True); main()
