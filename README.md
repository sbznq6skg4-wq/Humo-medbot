# Humo Med

Loyiha GitHub Pages uchun ildiz papkadan, Python bot/API esa `bot/` papkasidan ishlaydi.

## Tuzilishi

- `index.html`, `app.js`, `config.js`, `i18n.js` va `media.json` — GitHub Pages sayti.
- `img/` va `video/` — saytning mavjud media fayllari.
- `bot/` — backend, uning testlari va ishga tushirish qo‘llanmasi.
- `bot/.env` va `bot/data/` — maxfiy/ishchi fayllar; Git tomonidan kuzatilmaydi.

## Backendni lokal ishga tushirish

Python 3.11 yoki 3.12 dan foydalaning. Mavjud `bot/.env` va bazani joyida qoldiring.

```sh
cd bot
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python main.py
```

Deploy uchun backend xizmati root directory qiymatini `bot` qiling. Environment qiymatlarini hosting sozlamalarida kiriting; `.env` yoki baza fayllarini nashr qilmang. Batafsil ma'lumot: [bot/README.md](bot/README.md).

## GitHub Pages

Pages source sifatida repository ildizini nashr qiling. `config.js` ichida ommaviy backend API manzili bor; backend URL o‘zgarsagina yangilang. Frontend fayllariga token yoki maxfiy kalit qo‘ymang.
