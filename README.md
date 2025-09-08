# Quotex Signals Web Demo

واجهة إشارات تداول بسيطة مبنية بـ Flask تعرض إشارات CALL / PUT لعدة أزواج باستخدام RSI + EMA + MACD.

## تشغيل محليًا
```bash
pip install -r requirements.txt
python web_signals.py
```

## تشغيل على Railway
1. ارفع الملفات على GitHub (web_signals.py, requirements.txt, Procfile, README.md).
2. ادخل Railway → New Project → Deploy from GitHub → اختر الريبو.
3. ادخل Settings → Start Command وتأكد إنه:
   ```
   gunicorn web_signals:app --bind 0.0.0.0:$PORT --workers 1
   ```
4. اعمل Deploy وشغّل الرابط العام.