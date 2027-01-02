# Pine islevlerinin Python karsiligi (mum mum calisir). jw_motor.py bunu kullanir.
import math
from datetime import datetime, timezone
from bisect import bisect_right
from collections import deque
nan = float("nan"); SIFIR = object(); GUN = 86400000


def isna(x): return x != x
def nz(x, y=0.0): return y if x != x else x
def dv(a, b): return a/b if b else nan
def md(a, b): return math.fmod(a, b) if b else nan
def mx(*a):
    for q in a:
        if q != q: return nan
    return max(a)
def mn(*a):
    for q in a:
        if q != q: return nan
    return min(a)
def floor_(x): return nan if x != x else math.floor(x)
def round_(x, n=0): return nan if x != x else (math.floor(x*10**n+.5)/10**n if n else math.floor(x+.5))
def log_(x): return math.log(x) if x > 0 else nan
def log10_(x): return math.log10(x) if x > 0 else nan
def sqrt_(x): return math.sqrt(x) if x >= 0 else nan
def pow_(a, b):
    try: return a**b
    except Exception: return nan
def sign_(x): return nan if x != x else (x > 0)-(x < 0)
def int_(x): return nan if x != x else int(x)
def float_(x): return x
def scon(a, b): return b in a
def ssta(a, b): return a.startswith(b)
def ssto(a, b): return a.endswith(b)
def salt(a, b, e=None): return a[int(b):] if e is None else a[int(b):int(e)]
def sdeg(a, b, c, n=0): return a if b not in a else c.join(a.split(b, n+1)) if n == 0 else a
def supp(a): return a.upper()
def saat_(t, tz="UTC"): return int(t//3600000 % 24)
def dak_(t, tz="UTC"): return int(t//60000 % 60)
def _tr(t): return datetime.fromtimestamp(t/1000, timezone.utc)
def yil_(t, tz="UTC"): return nan if t != t else _tr(t).year
def ay_(t, tz="UTC"): return nan if t != t else _tr(t).month
def gun_(t, tz="UTC"): return nan if t != t else _tr(t).day
def hgun_(t, tz="UTC"): return nan if t != t else _tr(t).isoweekday() % 7+1
def bg(A, i, n):
    if n != n: return nan
    k = i-int(n); return A[k] if k >= 0 else nan
def aralik(a, b):
    if a != a or b != b: return ()
    a, b = int(a), int(b); return range(a, b+1) if a <= b else range(a, b-1, -1)


class Gec:
    """degisken gecmisi; x[n]"""
    __slots__ = ("L",)
    def __init__(s): s.L = []
    def koy(s, i, x):
        L = s.L; k = len(L)
        if k == i: L.append(x)
        elif k > i: L[i] = x
        else: L.extend([None]*(i-k)); L.append(x)
    def al(s, i, n, df, simdi):
        if n == 0: return simdi
        if n != n: return df
        k = i-int(n)
        if k < 0 or k >= len(s.L): return df
        x = s.L[k]; return df if x is None else x
    def koy_al(s, i, x, n, df): s.koy(i, x); return s.al(i, n, df, x)


class Pen:
    """na olmayan son degerler"""
    def __init__(s): s.q = []
    def ekle(s, x):
        if x == x: s.q.append(x)
class Sma:
    def __init__(s): s.q = deque(); s.t = 0.0; s.k = 0; s.r = nan
    def __call__(s, i, x, n):
        if x != x: return s.r if len(s.q) == n else nan
        q = s.q; q.append(x); s.t += x
        if len(q) > n: s.t -= q.popleft()
        s.k += 1
        if s.k % 256 == 0: s.t = math.fsum(q)
        s.r = s.t/n if len(q) == n else nan; return s.r
class Top(Sma):
    def __call__(s, i, x, n): return Sma.__call__(s, i, x, n)*n
class Ema:
    def __init__(s): s.b = []; s.y = nan
    def katsayi(s, n): return 2.0/(n+1)
    def __call__(s, i, x, n):
        if x != x: return s.y
        if s.y != s.y:
            s.b.append(x)
            if len(s.b) >= n: s.y = math.fsum(s.b)/n
        else: a = s.katsayi(n); s.y += a*(x-s.y)
        return s.y
class Rma(Ema):
    def katsayi(s, n): return 1.0/n
class Rsi:
    def __init__(s): s.p = nan; s.u = Rma(); s.d = Rma()
    def __call__(s, i, x, n):
        f = x-s.p; s.p = x; a = s.u(i, max(f, 0.0) if f == f else nan, n); b = s.d(i, max(-f, 0.0) if f == f else nan, n)
        if a != a or b != b: return nan
        return 100.0 if b == 0 else 0.0 if a == 0 else 100-100/(1+a/b)
class Mfi:
    def __init__(s): s.p = nan; s.u = Top(); s.d = Top()
    def __call__(s, i, x, v, n):
        f = x-s.p; s.p = x; q = x*v; a = s.u(i, nan if f != f else q if f > 0 else 0.0, n); b = s.d(i, nan if f != f else q if f < 0 else 0.0, n)
        if a != a or b != b: return nan
        return 100.0 if b <= 0 else 100-100/(1+a/b)
class Enb:
    """kayan en buyuk; isaret=-1 ise en kucuk. Yetersiz mumda na, penceredeki na atlanir."""
    isaret = 1
    def __init__(s): s.q = deque(); s.n = 0; s.L = []; s.ilk = -1
    def bul(s, i, x, n):
        if n != n: return None
        n = int(n); y = x*s.isaret; L = s.L; k = len(L)
        if s.ilk < 0: s.ilk = i
        if k < i: L.extend([nan]*(i-k))
        L.append(y); q = s.q
        if n != s.n:
            s.n = n; q.clear()
            for j in range(max(0, i-n+1), i): s.it(q, j, L[j])
        s.it(q, i, y)
        while q and q[0][0] <= i-n: q.popleft()
        return q[0] if q and i+1 >= n else None
    @staticmethod
    def it(q, j, y):
        if y != y: return
        while q and q[-1][1] <= y: q.pop()
        q.append((j, y))
    def __call__(s, i, x, n): r = s.bul(i, x, n); return nan if r is None else r[1]*s.isaret
class Enk(Enb): isaret = -1
class EnbB(Enb):
    def __call__(s, i, x, n): r = s.bul(i, x, n); return nan if r is None else r[0]-i
class EnkB(EnbB): isaret = -1
class Bars:
    def __init__(s): s.k = None
    def __call__(s, i, x):
        if x: s.k = i
        return nan if s.k is None else i-s.k
class Yuk:
    def __init__(s): s.a = s.b = nan
    def __call__(s, i, a, b): r = a > b and s.a <= s.b; s.a, s.b = a, b; return r
class Asa(Yuk):
    def __call__(s, i, a, b): r = a < b and s.a >= s.b; s.a, s.b = a, b; return r
class Kum:
    def __init__(s): s.t = 0.0
    def __call__(s, i, x): s.t += 0.0 if x != x else x; return s.t
class Tmax:
    def __init__(s): s.y = nan
    def __call__(s, i, x):
        if x == x and not x <= s.y: s.y = x
        return s.y
class Tmin(Tmax):
    def __call__(s, i, x):
        if x == x and not x >= s.y: s.y = x
        return s.y
class Son_:
    def __init__(s): s.q = deque()
    def pen(s, x, n):
        s.q.append(x)
        while len(s.q) > n: s.q.popleft()
        if len(s.q) < n: return None
        return None if any(y != y for y in s.q) else s.q
class Lin(Son_):
    def __call__(s, i, x, n, k=0):
        q = s.pen(x, n)
        if q is None: return nan
        xm = (n-1)/2; ym = math.fsum(q)/n; b = math.fsum((j-xm)*(y-ym) for j, y in enumerate(q))/(n*(n*n-1)/12); return ym+b*(n-1-k-xm)
class Std(Son_):
    def __call__(s, i, x, n):
        q = s.pen(x, n)
        if q is None: return nan
        m = math.fsum(q)/n; return math.sqrt(math.fsum((y-m)**2 for y in q)/n)
class Yuzde(Son_):
    def __call__(s, i, x, n): q = s.pen(x, n+1); return nan if q is None else 100.0*(sum(y <= x for y in q)-1)/n
class Swma(Son_):
    def __call__(s, i, x): q = s.pen(x, 4); return nan if q is None else (q[0]+2*q[1]+2*q[2]+q[3])/6
class Wma(Son_):
    def __call__(s, i, x, n): q = s.pen(x, n); return nan if q is None else math.fsum((j+1)*y for j, y in enumerate(q))/(n*(n+1)/2)
class Vwma:
    def __init__(s): s.a = Sma(); s.b = Sma()
    def __call__(s, i, x, v, n): return dv(s.a(i, x*v, n), s.b(i, v, n))


def dz_size(a): return len(a)
def dz_last(a): return a[-1]
def dz_first(a): return a[0]
def dz_push(a, x): a.append(x)
def dz_pop(a): return a.pop()
def dz_shift(a): return a.pop(0)
def dz_unshift(a, x): a.insert(0, x)
def dz_get(a, k): return a[int(k)]
def dz_set(a, k, x): a[int(k)] = x
def dz_remove(a, k): return a.pop(int(k))
def dz_indexof(a, x): return a.index(x) if x in a else -1
def dz_min(a): return min(a) if a else nan
def dz_max(a): return max(a) if a else nan
def dz_sum(a): return math.fsum(a)
def dz_clear(a): a.clear()

SAN = {"240": 14400, "D": 86400, "1D": 86400, "W": 604800, "1W": 604800, "M": 2628003, "1M": 2628003, "60": 3600}
def tfsan(p): return SAN[p]
def tfbas(t, p):
    if p in ("W", "1W"): return (t-4*GUN)//(7*GUN)*7*GUN+4*GUN
    return t//(SAN[p]*1000)*SAN[p]*1000
def tfdeg(T, i, p): return i > 0 and tfbas(T[i], p) != tfbas(T[i-1], p)
def tfbilgi(p): d, w, m = p in ("D", "1D"), p in ("W", "1W"), p in ("M", "1M"); return dict(period=p, isdaily=d, isweekly=w, ismonthly=m, isintraday=not (d or w or m), isdwm=d or w or m, multiplier=1 if d or w or m else int(p), isminutes=not (d or w or m), isseconds=False)


def veri(m, son=None):
    """[[t,o,h,l,c,v],...] -> program girdisi; son: son mumun kapanisi icin sure (ms)"""
    T, O, H, L, C, V = [list(x) for x in zip(*m)] if len(m) else [[] for _ in range(6)]; n = len(T); T = [int(x) for x in T]; sure = son or (min(T[j+1]-T[j] for j in range(max(0, n-6), n-1)) if n > 1 else GUN)
    TC = [min(T[j]+sure, T[j+1]) if j+1 < n else T[j]+sure for j in range(n)]; TR = [max(H[j]-L[j], abs(H[j]-C[j-1]), abs(L[j]-C[j-1])) if j else nan for j in range(n)]
    return O, H, L, C, V, T, TC, [(a+b)/2 for a, b in zip(H, L)], [(a+b+d)/3 for a, b, d in zip(H, L, C)], [(a+b+d+e)/4 for a, b, d, e in zip(O, H, L, C)], TR, [H[0]-L[0]]+TR[1:] if n else []


class Guv:
    """request.security: gecmis mum davranisi (lookahead_on: mumun icinde bulundugu ust mum; off: kapanmis son ust mum)"""
    def __init__(s, ort, prog, ileri, n, SI, T, TC): s.ort, s.prog, s.ileri, s.SI, s.T, s.TC = ort, prog, ileri, SI, T, TC; s.bos = (nan,)*n if n else nan; s.K = None; s.R = ()
    def __call__(s, i, sym, tf, cb):
        if s.K != (sym, tf):
            s.K = (sym, tf); D = s.ort.veri(sym, tf); s.R = (); s.Z = ()
            if D is not None and len(D[0]):
                k = (sym, tf, s.prog.__name__, D[5][0]); ob = s.ort.onbellek if sym != s.SI["tickerid"] and s.prog.__name__ not in s.ort.ozel else {}
                if k not in ob: ob[k] = s.prog(s.ort, D, s.SI, tfbilgi(tf))
                s.R = ob[k]; s.Z = D[5] if s.ileri else D[6]
        if not s.R: return s.bos
        j = bisect_right(s.Z, s.T[i] if s.ileri else s.TC[i])-1; return s.R[j] if j >= 0 else s.bos
