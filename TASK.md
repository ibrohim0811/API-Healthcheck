================================================================================
LOYIHA NOMI: Sayt va API Ishonchliligini Kuzatuvchi Backend Servis
             (Uptime & Endpoint Health Monitor — Junior to Middle Edition)
TEXNOLOGIYALAR: Python 3.11+, FastAPI, SQLAlchemy (Async), Alembic,
                PostgreSQL, Redis, Celery (Beat + Worker), Docker Compose
================================================================================

1. REAL MUAMMO VA MAQSAD
--------------------------------------------------------------------------------
Web saytlar va backend API’lar kutilmaganda ishdan chiqishi (5xx xato, timeout,
DNS/ulanish xatosi) mumkin. Muammo qachon boshlangani, qancha davom etgani
(downtime) va o‘rtacha javob berish tezligi (latency) qayd etilmasa, tizim
barqarorligini nazorat qilib bo‘lmaydi.

Maqsad: foydalanuvchilar o‘z sayt/API manzillarini qo‘shib qo‘yadigan,
background scheduler + worker ularni muntazam tekshirib turadigan, har bir
tekshiruv natijasini PostgreSQL’ga yozadigan, sayt o‘chganda "Incident" ochib,
qayta yonganda yopadigan mustaqil backend servis qurish.
Frontend kerak emas — faqat API, Scheduler/Worker va Docker.

2. ASOSIY FUNKSIONAL TALABLAR
--------------------------------------------------------------------------------
a) Foydalanuvchi va Monitorlarni Boshqarish (Auth + CRUD):
   - Oddiy JWT autentifikatsiya (register / login) — har bir foydalanuvchi
     faqat o‘zining monitorlarini ko‘radi va boshqaradi.
   - Monitor (tekshiriladigan manzil) qo‘shish, tahrirlash, pauza qilish va
     o‘chirish (`name`, `url`, `method` — GET/HEAD, `check_interval_sec` —
     masalan 60s yoki 300s, `timeout_sec`, `expected_status` — masalan 200).

b) Avtomatik Tekshiruv (Scheduler + Worker):
   - Celery Beat (yoki scheduler) har 30–60 soniyada tekshirish vaqti kelgan
     faol monitorlarni topib, worker navbatiga tashlaydi.
   - Worker ko‘rsatilgan URL’ga asinxron/HTTP so‘rov yuboradi va quyidagilarni
     o‘lchaydi:
     * HTTP status kodi (yoki timeout/connection error sababi);
     * Javob berish vaqti (`response_time_ms`);
     * Holati: `UP` (expected_status bilan mos) yoki `DOWN`.
   - Natija `check_results` jadvaliga saqlanadi.

c) Incident (Uzilish) Boshqaruvi va Ogohlantirish:
   - Agar monitor `UP` dan `DOWN` ga o‘tsa (soxta signal bo‘lmasligi uchun
     masalan, ketma-ket 2 marta `DOWN` bo‘lganda), bazada yangi `Incident`
     ochiladi (`started_at`, `error_reason`, `status = OPEN`).
   - Monitor yana `UP` bo‘lib qaytganida, ochiq turgan `Incident` avtomatik
     yopiladi (`resolved_at`, `duration_sec`, `status = RESOLVED`).
   - Incident ochilganda yoki yopilganda fon vazifasi orqali ogohlantirish
     yuboriladi (masalan, log/console yoki ixtiyoriy Telegram/webhook xabari).

d) Statistika va Tarix Endpointlari:
   - `GET /monitors/{id}/checks` — oxirgi tekshiruvlar tarixi (pagination).
   - `GET /monitors/{id}/incidents` — barcha uzilishlar (downtime) tarixi.
   - `GET /monitors/{id}/stats` — oxirgi 24 soatlik Uptime foizi (%) va
     o‘rtacha javob tezligi (`avg_response_time_ms`).

3. ARXITEKTURA VA INFRATUZILMA TALABLARI
--------------------------------------------------------------------------------
- Qatlamli tuzilma (Layered Architecture):
  * `api/routers` — endpointlar
  * `schemas` — Pydantic modellari
  * `services` — biznes mantiq (incident ochish/yopish, statistika hisoblash)
  * `repositories` — SQLAlchemy bazaviy so‘rovlari
  * `workers` — scheduler (beat) va tekshiruvchi worker tasklar
- Barcha DB o‘zgarishlari faqat Alembic migratsiyalari orqali.
- `Dockerfile` va `docker-compose.yml` (`api`, `worker`, `beat`, `postgres`,
  `redis`) — bitta `docker compose up` bilan to‘liq ishga tushishi kerak.
- `.env.example` fayli va `/health` endpointi.

4. TESTLAR VA TOPSHIRISH
--------------------------------------------------------------------------------
- `pytest` orqali kamida 4 ta test:
  1. Monitor yaratish va boshqa foydalanuvchi unga kira olmasligini
     tekshirish;
  2. Tekshiruv muvaffaqiyatli (`200 OK`) o‘tganda `UP` yozilishi (HTTP mock);
  3. Ketma-ket `DOWN` bo‘lganda `Incident` ochilishi va `UP` qaytganda
     `RESOLVED` bo‘lib yopilishi;
  4. `/monitors/{id}/stats` uptime foizini to‘g‘ri hisoblashi.
- GitHub’ga toza commitlar va `README.md` bilan yuklash.
================================================================================