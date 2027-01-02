# Gostergenin kurallari depoda acik durmasin diye motoru sifreler.
# kilit.py uret  : (GitHub'da bir kez) anahtar cifti; gizli anahtar TELEGRAM_BOT_TOKEN gizli degeriyle sifrelenir
# kilit.py kapat jw_motor.py : (bilgisayarda) acik anahtarla motor.kilit uretir
# kilit.py ac    : (GitHub'da) motor.kilit -> jw_motor.py
import sys, os
from cryptography.hazmat.primitives import serialization as S, hashes as H
from cryptography.hazmat.primitives.asymmetric import rsa, padding as P
from cryptography.fernet import Fernet
B = os.path.dirname(os.path.abspath(__file__)); y = lambda a: os.path.join(B, a)
DOLGU = P.OAEP(mgf=P.MGF1(H.SHA256()), algorithm=H.SHA256(), label=None)
m = sys.argv[1]
if m == "uret":
    if os.path.exists(y("anahtar_acik.pem")): raise SystemExit("anahtar zaten var")
    k = rsa.generate_private_key(65537, 3072); p = os.environ["TELEGRAM_BOT_TOKEN"].encode()
    open(y("anahtar_gizli.pem"), "wb").write(k.private_bytes(S.Encoding.PEM, S.PrivateFormat.PKCS8, S.BestAvailableEncryption(p)))
    open(y("anahtar_acik.pem"), "wb").write(k.public_key().public_bytes(S.Encoding.PEM, S.PublicFormat.SubjectPublicKeyInfo)); print("anahtar uretildi")
elif m == "kapat":
    a = S.load_pem_public_key(open(y("anahtar_acik.pem"), "rb").read()); f = Fernet.generate_key()
    open(y("motor.kilit"), "wb").write(a.encrypt(f, DOLGU).hex().encode()+b"\n"+Fernet(f).encrypt(open(sys.argv[2], "rb").read())); print("motor.kilit yazildi")
elif m == "ac":
    g = S.load_pem_private_key(open(y("anahtar_gizli.pem"), "rb").read(), os.environ["TELEGRAM_BOT_TOKEN"].encode()); a, v = open(y("motor.kilit"), "rb").read().split(b"\n", 1)
    open(y("jw_motor.py"), "wb").write(Fernet(g.decrypt(bytes.fromhex(a.decode()), DOLGU)).decrypt(v)); print("motor acildi")
