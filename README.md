# JW Klon sinyal botu

TradingView'deki JW Klon göstergesi grafikte sinyal verince Telegram'a mesaj yollar.

- **Zaman dilimi:** 4 saatlik ve günlük, mum kapanınca.
- **Coinler:** Binance vadelide işlem gören bütün USDT coinleri (spotu varsa spot grafiği).
- **Çalışma:** `.github/workflows/jw-sinyal.yml`. Bilgisayarın açık olması gerekmez.
- **Deneme:** Actions → *JW Klon sinyal* → *Run workflow* → `deneme`.

`jw/motor.kilit` göstergenin şifreli Python karşılığıdır. Telegram bot anahtarı değişirse yeniden üretilmesi gerekir.

Depoda ayrıca 12 saatte bir çalışan OI arşivi (`oi_kayit.py`, `oi-kayit` dalı) ve bilgisayarda çalışan K69 işlem botunun kaynak dosyaları durur; ikisi de bu botla ilgisizdir.

Eski bildirim sistemleri (Kırılım69 izleme, üçgen tarayıcı, büyük av, aylık doğrulama) 02.01.2027'de kaldırıldı; dosyaları git geçmişinde duruyor.
