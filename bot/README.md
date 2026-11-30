# Humo Med — WebApp yangilanishi

Bu paket yuborilgan Python/HTML/JS fayllaridan moslashtirildi. Bot foydalanuvchi uchun `/start` va WebApp ochish/Telegram bildirishnomalarini bajaradi; qabul, AI, support, hamyon, palata bronlari va ikkala admin paneli WebAppda. `.env` paketga kiritilmagan va asl nomlar saqlangan.

## Ishga tushirish

1. Ishlab turgan loyihani, SQLite faylini (WAL bilan birga yoki SQLite backup orqali) va media papkasini zaxiralang. Avval alohida sinov bazasi bilan ishga tushiring. Eski baza sxemasi yuborilmagan: `db.py` faqat ma'lum ustunlarni qo'shadi, mos kelmaydigan eski sxemada xato bilan to'xtaydi. Eski bazani o'chirmang.
2. Backend fayllarini server repo ildiziga joylang. Python 3.11 yoki 3.12 muhitida:
   ```sh
   python -m pip install -r requirements.txt
   python -m unittest discover -s tests -v
   python main.py
   ```
   Asl `.env` yoki hosting Environment Variables sozlamalarini saqlang. `BOT_TOKEN`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, `ELEVENLABS_MODEL`, `WEBAPP_URL`, `ALLOWED_ORIGIN`, `PORT`, `DB_PATH`, `MEDIA_DIR` nomlari o'zgarmadi. `CLINIC_ADDRESS`, `CLINIC_OPENED` ixtiyoriy yangi qiymatlar (faqat klinika tasdiqlagan ma'lumot bilan). `STAFF_TELEGRAM_DETAILS=0` tavsiya qilinadi.
3. Render: build command `pip install -r requirements.txt`, start command `python main.py`. Bitta bot poller va bitta backend jarayoni. `DB_PATH=/data/humo.db`, `MEDIA_DIR=/data/media` faqat persistent disk ulanganda. TTS kesh DB yonidagi `tts/` papkasida saqlanadi. Disk bo'lmasa qayta deployda baza va uploadlar yo'qolishi mumkin.
4. GitHub Pages uchun loyiha rootidagi `index.html`, `app.js`, `i18n.js`, `config.js`, `media.json` fayllarini va `img/`, `video/` papkalarini publish qiling (yoki WEBAPP_URL qayerga qarasa o'sha joyga). Asl saytdagi media fayllari saqlangan. `config.js` dagi `HUMO_API` Render URL bo'lishi kerak. `ALLOWED_ORIGIN` esa frontendning faqat protokol va domeni.
5. BotFather konfiguratsiyasida HTTPS WebApp domenini tekshiring; `/start` bosing. Telefon anketa ichida ixtiyoriy, lekin qabul/qo'ng'iroq uchun zarur. Raqam qo'lda yozilsa tasdiqlangan Telegram kontakti hisoblanmaydi; klinika telefon orqali tekshirishi kerak.
6. Super Admin: 8196942761. Klinik admin: 8046672592, 5597701502, 663593026; owner ham klinika paneliga kira oladi. Hamma avval anketani to'ldiradi. Admin tugmasini yashirish bilan cheklanilmagan: API Telegram initData HMAC tekshiradi.

## Super Admin qo'llanma

- **Sozlamalar**: /start matni, video Telegram file_id yoki yuklangan `/media/...mp4` yo'li, banner, yangiliklar, footer, galochka, 13 matn bloki, klinika qabul qiluvchi kartalari. Save atomik saqlaydi. Yangilanish rejimini o'chirib Save bosilsa foydalanuvchi WebApp 15 soniyalik tekshiruvdan keyin yangi ma'lumotni oladi; server shu vaqtgacha bloklaydi. Media upload/delete darhol e'lon qilinadi; yashirin tahrir uchun avval maintenance yoqing. UI statik manbalardagi o'zgarish uchun brauzer keshini yangilash yoki versiya almashtirish talab qilinishi mumkin.
- **Media**: jpg/png/webp, mp4/webm, mp3/ogg/wav. 200 MB maksimal; hostingning real request/time limitlari bundan past bo'lishi mumkin. Telegramga /start videosi yuborish limiti alohida. Brauzerga mos MP4 H.264/AAC tavsiya qilinadi. Avtomatik 720p konvertatsiya yo'q. Faqat ommaviy materiallarni yuklang; bemor fotosi/ovozini roziliksiz joylamang. Oldingi statik `media.json` elementlarini repo orqali o'zgartirish kerak; panel serverga yangi yuklanganlarni boshqaradi.
- **Ovozlar**: 13 ta matnni alohida Tayyorlash/Eshitish bosib ElevenLabs orqali yaratish. Ovoz, model va matn hashiga bog'liq kesh; oddiy foydalanuvchi tayyorlanmagan matn uchun API xarajatini boshlamaydi. Media → audio bo'limiga blok kaliti (`about`, `safety`, `hasan`, `zuh`, `consult`, `normal`, `lux`, `food`, `laser`, `location`, `phone`, `booking`, `support`) bilan MP3 yuklasangiz, o'sha audio ustuvor. Matn tahrirlansa qo'lda yuklangan audioni ham moslab almashtiring. Asl audio fayllar va ElevenLabs kaliti berilmagan, shuning uchun tayyor MP3lar paketda yo'q.
- **Galochka**: Telegram Bot API `getCustomEmojiStickers` orqali 5350722806281676158 olinadi; statik WebP va video WebM serverdan ko'rsatiladi. TGS/Lottie animatsiyasi bo'lsa PNG/WebM shaklida qo'lda yuklash talab qilinadi. Bot tokeni brauzerga berilmaydi. Bu ilovaning dekorativ belgisi, Telegram rasmiy tasdiqlangan akkaunti belgisi emas.
- **Support**: alohida chatlar, tarix va javob. Yangi xabarlar 15 s oralig'ida tekshiriladi (WebSocket emas). Telegram orqali faqat bildirishnoma; foydalanuvchi WebAppga qaytadi.
- **To'lovlar**: ID asosida yuborilgan tranzaksiya so'rovi `pending`. Owner bank hisobotida haqiqiy to'lovni, summa va tranzaksiya IDni tekshiradi, keyin tasdiqlaydi. Bir tranzaksiya takroriy tasdiqlanmaydi; balans va ledger bir transactionda. Qabul oldindan to'lansa balansdan yechiladi, rad etilganda qaytariladi. Balansdan naqd chiqarish yo'q. Click/Payme merchant shartnomasi, merchant/service ID, imzo tekshirish va callback hisob-kitob protokoli mavjud emas: avtomatik to'lov yoki providerga faol link qo'shilmagan. Avtomatlashtirish uchun klinikaning rasmiy merchant integratsiyasi, test muhitida tekshirilgan webhook va buxgalteriya talab qilinadi. Real pul qabul qilishdan oldin klinika mas'ul xodimi bilan tekshiring.
- **Rassilka**: faqat owner; yuborish fon vazifasi, yakuniy Telegram hisoboti keladi. AI yoqish/o'chirish ham ownerda.

## Klinika admin

Arizalarni qabul qilish/rad etish, vaqt va shifokorni almashtirish, xabar jo'natish, callback so'rovlari, oy bo'yicha ariza va noyob bemorlar soni, palata yaratish va bronni tasdiqlash/rad etish. Palata sig'imi har kun kesimida tekshiriladi. Palata narxi kunlik; kelish va ketish sanalari orasidagi tunlar uchun. `pending` ham vaqtincha joyni band qiladi; xodim rad etishi kerak. Klinikadagi haqiqiy xonalar va sig'imlar yuborilmagani uchun avtomatik xonalar yaratilmadi. Qabul narxlari eski 50/70 ming va referral qoidalari bilan; foydalanuvchi yangi vaqtni WebAppda tasdiqlaydi. Xodim yuborgan xabar Support tarixiga ham yoziladi. 

## Fayllar

| Fayl | Vazifa |
|---|---|
| main.py | polling, aiohttp API, eslatmalar |
| config.py | eski env nomlari, rollar, yangi xarita, ixtiyoriy manzil/sana |
| db.py | SQLite sxemasi, tranzaksiyalar, balans, ledger, support, palatalar, eski amallar |
| api.py | HMAC, anketa, maintenance, role guard, barcha WebApp API yo'llari; asl `return apps` xatosi tuzatildi |
| actions.py | eski qabul amallari, atomik oldindan to'lov va refund, Support |
| services.py | Gemini, ElevenLabs, eslatma, xodim bildirishnomalari; Gemini xatosi yashirilmaydi |
| ai_prompt.py | klinika faktlari, tibbiy xavfsizlik, qabul yo'naltirishi |
| content.py | 13 statik matn |
| media_store.py | oldin yetishmagan upload moduli, format va hajm tekshiruvi |
| handlers_user.py | faqat WebApp onboarding, eski bot chat olib tashlangan |
| handlers_admin.py | klinika WebApp paneliga kirish |
| owner.py | /status, /aitest, /ttstest |
| gate.py, keyboards.py, texts.py | oldingi yordamchi kod va matnlar; bot subscription gate endi ulanmagan |
| ../index.html, ../app.js, ../i18n.js | eski klinika ko'rinishlari, yangi yuqori drawer, anketa, hamyon, admin, support |
| ../config.js, ../media.json | oldingi backend manzili va media katalogi |
| tests/ | SQLite testlari va soxta Telegram/AI modullari bilan API auth/role/maintenance testi |

## Hali tekshirilishi shart

- Bu real klinikada productionga tayyor deb sertifikatlangan tizim emas. Aiogram paketi ushbu test muhitida yo'q, bot polling real token bilan sinovdan o'tmagan. Telegram, Gemini, ElevenLabs, GitHub Pages/Render va to'liq WebView sinovlari o'tkazilmagan. Eski statik rasmlar/videolar va bazaning nusxasi berilmagan. TGS render, Click/Payme merchant integratsiyasi, to'liq yangi rus/ingliz tarjimalari, xona bekor qilish/muddat avtomatik tugashi, pulli palata bronlari va eski obuna gate yangi WebAppga ko'chirilmagan.
- Anketa/shaxsiy ma'lumotlar real bemorlar uchun saqlanadigan bo'lsa, klinikaning maxfiylik siyosati, ma'lumotga kirish auditi, saqlash/o'chirish muddatlari, zaxira, HTTPS, tegishli mahalliy talablar va xodim rollarini klinika mas'ullari tekshirishi kerak. SQLite fayl darajasida shifrlash kiritilmagan. AIga identifikatsion yoki tibbiy tarix yubormaslik haqida ogohlantirish bor, regex to'liq DLP emas. AI tashxis yoki retsept bermasligi kerak. Gemini javoblari real shifokor nazoratini almashtirmaydi. Qabul narxlari va klinika da'volari foydalanuvchi bergan ma'lumotlardan olingan; ochilish sanasi/ko'cha nomi to'qilmagan.
- Telegram video file_id faqat asl bot tokenida ishlashi mumkin. Video yuklanmasa bot WebApp tugmasini baribir yuboradi va server logiga xato chiqadi.
- `tests/` ichidagi 7 test sinov bazasi va mock APIga tegishli, tashqi xizmatlar emas. `python -m compileall -q .` va `node --check ../app.js` + inline script syntax check o'tgan.

## V3 — 8 til, admin ruxsatlari, dizayn muharriri

- `uz`, `uz-Cyrl`, `en`, `ru`, `kk`, `ky`, `tg`, `tr`: til tanlash yuqori sarlavhada, birinchi anketadan oldin ham ochiq. Tanlov SQLite `users.lang` maydonida va brauzerda saqlanadi. Asosiy 70 kalit barcha 8 variantda to‘ldirilgan; qo‘shimcha anketa, menyu, Support, hamyon, bron va maxfiylik matnlari ham tarjima qilindi. Eski admin, status, ayrim modal/xato va bot bildirishnomalari, media sarlavhalari hamda kontent matnlari to‘liq sakkiz tilga tarjima qilinmagan. Tarjimalar tibbiy nashrdan oldin ona tili mutaxassisi tomonidan ko‘rib chiqilishi kerak. Kirill matnlarining bir qismi avtomatik transliteratsiya: imlo tekshiruvi kerak. AI tanlangan tilda javob berishga yo‘naltirilgan, natija provayderga bog‘liq. O‘zgartirilmagan klinika matnlari kirillga avtomatik o‘giriladi; boshqa tillardagi klinika kontenti va admin kiritgan matnlar avtomatik tarjima qilinmaydi.
- `Super Admin → Dizayn`: asosiy rang, yorug‘ va qorong‘i fon/karta/matn ranglari, avtomatik/yorug‘/qorong‘i rejim, radius, shisha shaffofligi, blur, fon qoplamasi, matn o‘lchami, fon rasmi, rasm joylashuvi, animatsiyalar. Preview faqat egada; Save bosilganda `settings.theme` JSON va `version` saqlanadi. Faol mijozlar 15 soniyali polling orqali yangilanadi. Rasm yuklash media diskiga bog‘liq; faqat PNG/JPEG/WebP rasmlar fon sifatida tanlanadi. Standartga qaytarish ham Save talab qiladi. Yomon rang kontrastidan ehtiyot bo‘ling, real ekranlarda tekshiring. Butun sahifa tartibini drag-and-drop o‘zgartirish kiritilmagan.
- `api.py` server HMAC tekshiruvini saqlaydi, `/api/owner/theme` GET/POST faqat OWNER_ID uchun; klinika adminlarida Super Admin menyusi yo‘q, `go()` ham ruxsatsiz panelga kirishni to‘sadi. Frontend kodi ommaviy, ammo maxfiy sozlamalar va server amallari egaga cheklangan. `config.ADMINS` va `OWNER_ID` o‘zgarmagan.
- `theme.py`, `localization.py`, `../i18n.js` — yangi. `api.py`, `handlers_user.py`, `services.py`, `texts.py`, `media_store.py`, `../index.html`, `../app.js`, testlar yangilandi. `.env` o‘zgarmadi; yangi kalit talab etilmaydi. Eski SQLite zaxirasini oling. Render persistent disk zarur. GitHub Pages ga `i18n.js` faylini ham joylang.
- Ovoz: o‘zbek lotin audiosi uchun eski blok kaliti, boshqa til uchun `about@uz-Cyrl`, `about@ru` kabi `blok@til` sarlavhasi. Kirilldagi kesh uchun owner o‘sha tilni tanlab ovoz tayyorlashi kerak; boshqa tilga to‘liq klinika matni tarjimalari hali kiritilmagan. Ovoz fayllari paketda yo‘q.
- 8 ta Python avtomatik test, 8 tilda 70 bazaviy kalit tekshiruvi, JS sintaksisi tekshiruvi o‘tdi. Real Telegram WebView, Gemini, ElevenLabs, Render va bank xizmatlarida jonli test qilinmagan. V2 dagi boshqa cheklovlar o‘z kuchida.
