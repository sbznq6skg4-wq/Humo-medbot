const LANG_NAMES={'uz':'O‘zbekcha (lotin)','uz-Cyrl':'Ўзбекча (кирилл)','en':'English','ru':'Русский','kk':'Қазақша','ky':'Кыргызча','tg':'Тоҷикӣ','tr':'Türkçe'};
function uzCyr(s){const m={a:'а',b:'б',c:'с',d:'д',e:'е',f:'ф',g:'г',h:'ҳ',i:'и',j:'ж',k:'к',l:'л',m:'м',n:'н',o:'о',p:'п',q:'қ',r:'р',s:'с',t:'т',u:'у',v:'в',w:'в',x:'х',y:'й',z:'з',"o‘":'ў',"g‘":'ғ',sh:'ш',ch:'ч',ng:'нг',yo:'ё',yu:'ю',ya:'я',ye:'е',ts:'ц','‘':'ъ'};return s.replace(/https?:\/\/[^\s<>]+|[A-Za-zʻ’‘'ʼ]+/g,w=>{if(w.startsWith('http')||['Humo','Med','AI','Wi','Fi','Support','Telegram','WebApp','Click','Payme','PIN','CVV','SMS','UZS'].includes(w))return w;w=w.replace(/[ʻ’'ʼ]/g,'‘');let r='';for(let i=0;i<w.length;){let k=w.slice(i,i+2).toLowerCase();if(!(k in m))k=w[i].toLowerCase();let v=m[k]??w[i];if(i===0&&k==='e')v='э';if(w[i]!==w[i].toLowerCase())v=v.toUpperCase();r+=v;i+=k.length;}return r;});}
const rows=`home|Басты бет|Башкы бет|Асосӣ|Ana sayfa
docs|Дәрігерлер|Дарыгерлер|Табибон|Doktorlar
wards|Палаталар|Палаталар|Ҳуҷраҳо|Odalar
ai|ЖИ|ЖИ|AI|Yapay zekâ
more|Клиника|Клиника|Клиника|Klinik
adm|Әкімші|Админ|Маъмур|Yönetici
ht|Проктология клиникасы|Проктология клиникасы|Клиникаи проктология|Proktoloji kliniği
hs|Тәулік бойы, демалыссыз. 8 жыл тәжірибе, лазер кабинеті және жайлы палаталар.|Күнү-түнү, дем алышсыз. 8 жылдык тажрыйба, лазер кабинети жана ыңгайлуу палаталар.|Шабонарӯзӣ, бе рӯзҳои истироҳат. 8 соли таҷриба, ҳуҷраи лазерӣ ва ҳуҷраҳои бароҳат.|7/24 açık. 8 yıllık deneyim, lazer odası ve konforlu odalar.
book|Қабылдауға жазылу|Кабыл алууга жазылуу|Ба қабул сабт шудан|Randevu al
call|Маған қоңырау шалыңыз|Мага чалыңыз|Ба ман занг занед|Beni arayın
p1|Кеңес|Кеңеш|Машварат|Muayene
p2|Бот арқылы (бір рет)|Бот аркылуу (бир жолу)|Тавассути бот (як бор)|Bot üzerinden (bir kez)
u|сум|сум|сӯм|UZS
f1|⏰ 24/7 қабылдау|⏰ 24/7 кабыл алуу|⏰ Қабул 24/7|⏰ 7/24 açık
f2|🔬 Лазер кабинеті|🔬 Лазер кабинети|🔬 Ҳуҷраи лазерӣ|🔬 Lazer odası
f3|🍽 3 мезгіл тамақ|🍽 3 маал тамак|🍽 3 бор хӯрок|🍽 Günde 3 öğün
f4|🏅 8 жыл тәжірибе|🏅 8 жылдык тажрыйба|🏅 8 соли таҷриба|🏅 8 yıllık deneyim
dt|Дәрігерлер|Дарыгерлер|Табибон|Doktorlar
d1|Проктолог, 1992 ж. Лазерлік хирургияда 8 жыл, проктологияда 7 жыл тәжірибе. Ресей, Түркия, Әзербайжан және Қазақстанда біліктілігін арттырған.|Проктолог, 1992-ж. Лазердик хирургияда 8 жыл, проктологияда 7 жыл тажрыйба. Россия, Түркия, Азербайжан жана Казакстанда квалификациясын жогорулаткан.|Проктолог, соли 1992. 8 сол таҷрибаи ҷарроҳии лазерӣ ва 7 сол проктология. Дар Русия, Туркия, Озарбойҷон ва Қазоқистон такмили ихтисос кардааст.|Proktolog, 1992 doğumlu. Lazer cerrahisinde 8, proktolojide 7 yıl deneyim. Rusya, Türkiye, Azerbaycan ve Kazakistan’da eğitim aldı.
d2|1995 ж. 4 жыл тәжірибе.|1995-ж. 4 жыл тажрыйба.|Соли 1995. 4 соли таҷриба.|1995 doğumlu. 4 yıl deneyim.
wt|Палаталар|Палаталар|Ҳуҷраҳо|Odalar
w1|Кәдімгі палата|Кадимки палата|Ҳуҷраи оддӣ|Standart oda
w1d|2–4 орын. Wi-Fi, теледидар. Күніне 3 мезгіл диеталық тамақ.|2–4 орун. Wi-Fi, сыналгы. Күнүнө 3 маал диеталык тамак.|2–4 ҷой. Wi-Fi, телевизор. Рӯзе 3 бор хӯроки парҳезӣ.|2–4 yatak. Wi-Fi, TV. Günde 3 öğün diyet yemek.
w2|Люкс, 2 орын|Люкс, 2 орун|Люкс, 2 ҷой|Lüks, 2 yatak
w2d|Wi-Fi, теледидар, жеке жуыну бөлмесі. 3 мезгіл диеталық тамақ.|Wi-Fi, сыналгы, жеке жуунучу бөлмө. 3 маал диеталык тамак.|Wi-Fi, телевизор, ҳаммоми шахсӣ. 3 бор хӯроки парҳезӣ.|Wi-Fi, TV, özel banyo. 3 öğün diyet yemek.
w3|Люкс, 3 орын|Люкс, 3 орун|Люкс, 3 ҷой|Lüks, 3 yatak
w3d|Wi-Fi, теледидар, кондиционер, жеке жуыну бөлмесі. 3 мезгіл тамақ.|Wi-Fi, сыналгы, кондиционер, жеке жуунучу бөлмө. 3 маал тамак.|Wi-Fi, телевизор, кондитсионер, ҳаммоми шахсӣ. 3 бор хӯрок.|Wi-Fi, TV, klima, özel banyo. 3 öğün yemek.
at|ЖИ кеңесшісі|ЖИ жардамчысы|Ёвари AI|Yapay zekâ asistanı
ah|Humo Med және геморрой туралы сұраңыз. Жауап диагноз емес.|Humo Med жана геморрой жөнүндө сураңыз. Жооп диагноз эмес.|Дар бораи Humo Med ва бавосир пурсед. Ҷавоб ташхис нест.|Humo Med ve hemoroid hakkında sorun. Yanıtlar tanı değildir.
ap|Сұрағыңызды жазыңыз…|Сурооңузду жазыңыз…|Саволатонро нависед…|Sorunuzu yazın…
lis|🔊 Тыңдау|🔊 Угуу|🔊 Гӯш кардан|🔊 Dinle
ae|Қазір жауап бере алмадым.|Азыр жооп бере алган жокмун.|Ҳоло ҷавоб дода натавонистам.|Şu anda yanıt veremedim.
al|Шек аяқталды, кейінірек көріңіз.|Чек бүттү, кийин аракет кылыңыз.|Маҳдудият ба охир расид, баъдтар кӯшиш кунед.|Limit doldu, sonra tekrar deneyin.
ao|ЖИ өшірулі.|ЖИ өчүрүлгөн.|AI хомӯш аст.|Yapay zekâ kapalı.
rc|Қабылдау бөлмесі|Кабылдама|Қабулгоҳ|Resepsiyon
ab|Біздің клиника|Биздин клиника|Клиникаи мо|Kliniğimiz
wk|Жұмыс барысы|Иш процесси|Раванди кор|Çalışma süreci
pt|Пациент пікірлері|Бейтаптардын пикирлери|Фикри беморон|Hasta yorumları
hm|Геморрой туралы|Геморрой жөнүндө|Дар бораи бавосир|Hemoroid hakkında
ls|Лазер кабинеті|Лазер кабинети|Ҳуҷраи лазерӣ|Lazer odası
rt|Қайта көру|Кайра аракет кылуу|Аз нав кӯшиш кардан|Tekrar dene
net|Сервермен байланыс жоқ.|Сервер менен байланыш жок.|Бо сервер алоқа нест.|Sunucu bağlantısı yok.
loc|Мекенжай|Дарек|Суроға|Adres
map|Картадан ашу|Картадан ачуу|Дар харита кушодан|Haritada aç
gal|Галерея|Галерея|Галерея|Galeri
vid|Бейнелер|Видеолор|Видеоҳо|Videolar
cert|Сертификаттар|Сертификаттар|Шаҳодатномаҳо|Sertifikalar
ref|Дос шақыру|Дос чакыруу|Даъвати дӯст|Arkadaş davet et
refd|Әр досқа 1% жеңілдік. Шақырылғандар:|Ар бир дос үчүн 1% арзандатуу. Чакырылгандар:|Барои ҳар дӯст 1% тахфиф. Даъватшудагон:|Her arkadaş için %1 indirim. Davet edilenler:
copy|Сілтемені көшіру|Шилтемени көчүрүү|Нусхабардории пайванд|Bağlantıyı kopyala
copied|Көшірілді|Көчүрүлдү|Нусха шуд|Kopyalandı
sup|Техникалық қолдау|Техникалык жардам|Дастгирии техникӣ|Teknik destek
sph|Сұрақ, қате немесе ұсыныс…|Суроо, ката же сунуш…|Савол, хато ё пешниҳод…|Soru, hata veya öneri…
send|Жіберу|Жөнөтүү|Фиристодан|Gönder
nm|Атыңыз|Атыңыз|Номи шумо|Adınız
dr|Дәрігер|Дарыгер|Табиб|Doktor
any|Маңызды емес|Айырмасы жок|Фарқ надорад|Fark etmez
st|Жағдайыңыз|Абалыңыз|Ҳолати шумо|Durumunuz
s1|Қан кету бар|Кан кетүү бар|Хунравӣ ҳаст|Kanama var
s2|Жаңа басталды|Жаңы башталды|Нав оғоз шуд|Yeni başladı
s3|Нақты білмеймін|Так билбейм|Аниқ намедонам|Emin değilim
tm|Қолайлы уақыт|Ыңгайлуу убакыт|Вақти мувофиқ|Uygun zaman
ok|Өтініш қабылданды! Жақында растаймыз.|Арыз кабыл алынды! Жакында ырастайбыз.|Дархост қабул шуд! Ба зудӣ тасдиқ мекунем.|Talep alındı! Yakında onaylayacağız.
np|Профильде телефон нөмірін енгізіңіз.|Профилде телефон номерин киргизиңиз.|Дар профил рақами телефонро ворид кунед.|Profilde telefon numaranızı girin.
no|Бас тарту|Жокко чыгаруу|Бекор кардан|İptal
cb|Сұрау қабылданды, қоңырау шаламыз.|Сурам кабыл алынды, чалабыз.|Дархост қабул шуд, занг мезанем.|Talep alındı, sizi arayacağız.
cbd|Сұрау бұрын қабылданған.|Сурам мурда кабыл алынган.|Дархост аллакай қабул шудааст.|Talep zaten alındı.
er|Қате, қайта көріңіз.|Ката, кайра аракет кылыңыз.|Хато, аз нав кӯшиш кунед.|Hata, tekrar deneyin.
sent|Жіберілді ✅|Жөнөтүлдү ✅|Фиристода шуд ✅|Gönderildi ✅
need|Telegram ішінде ашыңыз.|Telegram ичинде ачыңыз.|Дар Telegram кушоед.|Telegram içinde açın.`;
function extendLanguages(T){for(const l of ['kk','ky','tg','tr'])T[l]={};for(const line of rows.split('\n')){const [k,...v]=line.split('|');['kk','ky','tg','tr'].forEach((l,i)=>T[l][k]=v[i]);}T['uz-Cyrl']=Object.fromEntries(Object.entries(T.uz).map(([k,v])=>[k,uzCyr(v)]));}
const uiRows=`Humo Med haqida|About Humo Med|О Humo Med|Humo Med туралы|Humo Med жөнүндө|Дар бораи Humo Med|Humo Med hakkında
Xavfsizlik / Malaka|Safety / Qualifications|Безопасность / Квалификация|Қауіпсіздік / Біліктілік|Коопсуздук / Квалификация|Бехатарӣ / Ихтисос|Güvenlik / Uzmanlık
Support yozish|Contact support|Написать в поддержку|Қолдауға жазу|Жардамга жазуу|Ба дастгирӣ навиштан|Desteğe yaz
Profil|Profile|Профиль|Профиль|Профиль|Профил|Profil
Hamyon|Wallet|Кошелёк|Әмиян|Капчык|Ҳамён|Cüzdan
Ichki hamyon|Internal wallet|Внутренний кошелёк|Ішкі әмиян|Ички капчык|Ҳамёни дохилӣ|Dahili cüzdan
Mening arizalarim|My requests|Мои заявки|Менің өтініштерім|Менин арыздарым|Дархостҳои ман|Taleplerim
Palata bron qilish|Reserve a ward|Бронировать палату|Палатаны брондау|Палатаны брондоо|Брон кардани ҳуҷра|Oda ayırt
Menyuni yopish|Close menu|Закрыть меню|Мәзірді жабу|Менюну жабуу|Бастани меню|Menüyü kapat
Xush kelibsiz!|Welcome!|Добро пожаловать!|Қош келдіңіз!|Кош келиңиз!|Хуш омадед!|Hoş geldiniz!
Davom etish uchun anketani to‘ldiring.|Complete the form to continue.|Заполните анкету для продолжения.|Жалғастыру үшін сауалнаманы толтырыңыз.|Улантуу үчүн анкетаны толтуруңуз.|Барои идома пурсишномаро пур кунед.|Devam etmek için formu doldurun.
Ism|Name|Имя|Аты|Аты|Ном|Ad
Jins|Gender|Пол|Жынысы|Жынысы|Ҷинс|Cinsiyet
Yosh|Age|Возраст|Жасы|Жашы|Синну сол|Yaş
Tanlang|Select|Выберите|Таңдаңыз|Тандаңыз|Интихоб кунед|Seçin
Erkak|Male|Мужской|Ер|Эркек|Мард|Erkek
Ayol|Female|Женский|Әйел|Аял|Зан|Kadın
Boshqa|Other|Другое|Басқа|Башка|Дигар|Diğer
Aytishni istamayman|Prefer not to say|Не хочу указывать|Айтқым келмейді|Айткым келбейт|Гуфтан намехоҳам|Belirtmek istemiyorum
Telefon (qabul uchun, ixtiyoriy)|Phone (optional, for appointments)|Телефон (необязательно, для приёма)|Телефон (қабылдауға, міндетті емес)|Телефон (кабыл алуу үчүн, милдеттүү эмес)|Телефон (барои қабул, ихтиёрӣ)|Telefon (randevu için, isteğe bağlı)
Saqlash va davom etish|Save and continue|Сохранить и продолжить|Сақтау және жалғастыру|Сактоо жана улантуу|Сабт ва идома|Kaydet ve devam et
Ma’lumotlarni xizmat uchun saqlashga roziman.|I consent to storing data for the service.|Согласен на хранение данных для обслуживания.|Қызмет үшін деректерді сақтауға келісемін.|Кызмат үчүн маалыматтарды сактоого макулмун.|Ба нигоҳдории маълумот барои хизмат розӣ ҳастам.|Hizmet için verilerin saklanmasına onay veriyorum.
Yangilanish ketyapti, kuting|Update in progress, please wait|Идёт обновление, подождите|Жаңарту жүріп жатыр, күтіңіз|Жаңыртуу жүрүүдө, күтүңүз|Навсозӣ идома дорад, интизор шавед|Güncelleme sürüyor, bekleyin
Ilova yangilanish tugagach qayta ochiladi.|The app will reopen after the update.|Приложение откроется после обновления.|Қосымша жаңартудан кейін ашылады.|Тиркеме жаңыртуудан кийин ачылат.|Барнома пас аз навсозӣ боз мешавад.|Uygulama güncelleme bitince açılacak.
Tekshirish|Check|Проверить|Тексеру|Текшерүү|Санҷидан|Kontrol et
Yangiliklar|News|Новости|Жаңалықтар|Жаңылыктар|Хабарҳо|Haberler
Batafsil|More details|Подробнее|Толығырақ|Кененирээк|Муфассал|Ayrıntılar
Yuklanmoqda…|Loading…|Загрузка…|Жүктелуде…|Жүктөлүүдө…|Боргирӣ…|Yükleniyor…
Yuborish|Send|Отправить|Жіберу|Жөнөтүү|Фиристодан|Gönder
Xabaringiz|Your message|Ваше сообщение|Хабарыңыз|Билдирүүңүз|Паёми шумо|Mesajınız
Hozircha xabar yo‘q.|No messages yet.|Сообщений пока нет.|Әзірге хабар жоқ.|Азырынча билдирүү жок.|Ҳоло паём нест.|Henüz mesaj yok.
Summa (so‘m)|Amount (UZS)|Сумма (сум)|Сома (сум)|Сумма (сум)|Маблағ (сӯм)|Tutar (UZS)
Usul|Method|Способ|Әдіс|Ыкма|Усул|Yöntem
Karta|Card|Карта|Карта|Карта|Корт|Kart
Tranzaksiya ID|Transaction ID|ID транзакции|Транзакция ID|Транзакция ID|ID амалиёт|İşlem ID
Tekshiruvga yuborish|Submit for review|Отправить на проверку|Тексеруге жіберу|Текшерүүгө жөнөтүү|Ба санҷиш фиристодан|İncelemeye gönder
To‘lovlar tarixi|Payment history|История платежей|Төлем тарихы|Төлөм тарыхы|Таърихи пардохт|Ödeme geçmişi
Palata|Ward|Палата|Палата|Палата|Ҳуҷра|Oda
Kirish kuni|Check-in date|Дата заезда|Кіру күні|Кирүү күнү|Рӯзи воридшавӣ|Giriş tarihi
Chiqish kuni|Check-out date|Дата выезда|Шығу күні|Чыгуу күнү|Рӯзи баромадан|Çıkış tarihi
Bron so‘rovi|Reservation request|Запрос брони|Брондау өтініші|Брондоо сурамы|Дархости брон|Rezervasyon talebi
Eshitish|Listen|Прослушать|Тыңдау|Угуу|Гӯш кардан|Dinle
Telegram orqali oching|Open via Telegram|Откройте через Telegram|Telegram арқылы ашыңыз|Telegram аркылуу ачыңыз|Тавассути Telegram кушоед|Telegram üzerinden açın
Botga o‘tish|Open bot|Открыть бота|Ботты ашу|Ботту ачуу|Кушодани бот|Botu aç
Qayta urinish|Retry|Повторить|Қайта көру|Кайра аракет кылуу|Аз нав кӯшиш|Tekrar dene`;
const UI={};for(const line of uiRows.split('\n')){const [k,...v]=line.split('|');UI[k]=Object.fromEntries(['en','ru','kk','ky','tg','tr'].map((l,i)=>[l,v[i]]));}
function u(s){return L==='uz-Cyrl'?uzCyr(s):UI[s]?.[L]||s;}
const extraRows=`Telefon qo‘ng‘iroq va qabul uchun kerak. Ism, jins, yosh, telefon va arizalar klinika xizmatini tashkil qilish uchun serverda saqlanadi. AIga shaxsiy tibbiy ma’lumot yubormang. Agar voyaga yetmagan bo‘lsangiz, ota-ona yoki vasiy bilan maslahat qiling.|Phone is needed for calls and appointments. Name, gender, age, phone and requests are stored on the server to organize clinic services. Do not send personal medical data to AI. If underage, consult a parent or guardian.|Телефон нужен для звонков и приёма. Имя, пол, возраст, телефон и заявки хранятся на сервере для организации услуг клиники. Не отправляйте личные медицинские данные ИИ. Если вы несовершеннолетний, посоветуйтесь с родителем или опекуном.|Телефон қоңырау мен қабылдауға қажет. Аты, жынысы, жасы, телефон және өтініштер клиника қызметін ұйымдастыру үшін серверде сақталады. ЖИ-ге жеке медициналық деректер жібермеңіз. Кәмелетке толмаған болсаңыз, ата-анаңызбен не қамқоршыңызбен кеңесіңіз.|Телефон чалуу жана кабыл алуу үчүн керек. Аты, жынысы, жашы, телефон жана арыздар клиника кызматын уюштуруу үчүн серверде сакталат. ЖИге жеке медициналык маалымат жибербеңиз. Жашыңыз жете элек болсо, ата-энеңиз же камкорчуңуз менен кеңешиңиз.|Телефон барои занг ва қабул лозим аст. Ном, ҷинс, синну сол, телефон ва дархостҳо барои ташкили хизмат дар сервер нигоҳ дошта мешаванд. Ба AI маълумоти шахсии тиббӣ нафиристед. Агар ноболиғ бошед, бо волидайн ё васӣ машварат кунед.|Telefon arama ve randevu için gereklidir. Ad, cinsiyet, yaş, telefon ve talepler klinik hizmetleri için sunucuda saklanır. Yapay zekâya kişisel tıbbi bilgi göndermeyin. Reşit değilseniz ebeveyn veya vasinize danışın.
AI — tashxis emas. Ism, telefon, tibbiy tarix kabi shaxsiy ma’lumotlarni yubormang. Matn AI provayderiga uzatiladi. Kuchli qon ketishi, hushdan ketish yoki og‘ir holatda 103 ga murojaat qiling.|AI is not a diagnosis. Do not send personal information such as name, phone or medical history. Text is sent to the AI provider. In severe bleeding, fainting or serious illness, call 103.|ИИ не ставит диагноз. Не отправляйте имя, телефон или медицинскую историю. Текст передаётся поставщику ИИ. При сильном кровотечении, обмороке или тяжёлом состоянии звоните 103.|ЖИ диагноз қоймайды. Аты-жөніңізді, телефонды немесе ауру тарихын жібермеңіз. Мәтін ЖИ провайдеріне беріледі. Қатты қан кетсе, есінен танса немесе жағдай ауыр болса, 103 нөміріне хабарласыңыз.|ЖИ диагноз койбойт. Атыңызды, телефонду же медициналык тарыхты жибербеңиз. Текст ЖИ провайдерине берилет. Катуу кан кетсе, эс-учун жоготсо же абал оор болсо, 103кө чалыңыз.|AI ташхис намегузорад. Ном, телефон ё таърихи тиббиро нафиристед. Матн ба провайдери AI дода мешавад. Ҳангоми хунравии сахт, беҳушӣ ё ҳолати вазнин ба 103 занг занед.|Yapay zekâ tanı koymaz. Ad, telefon veya sağlık geçmişi göndermeyin. Metin yapay zekâ sağlayıcısına iletilir. Şiddetli kanama, bayılma veya ciddi durumda 103'ü arayın.
Taklif, g‘oya yoki texnik xatolik haqida yozing. Maxfiy tibbiy hujjatlarni yubormang.|Send suggestions, ideas or technical issues. Do not send confidential medical records.|Пишите предложения, идеи или технические ошибки. Не отправляйте конфиденциальные медицинские документы.|Ұсыныс, идея немесе техникалық қате туралы жазыңыз. Құпия медициналық құжаттарды жібермеңіз.|Сунуш, идея же техникалык ката тууралуу жазыңыз. Купуя медициналык документтерди жибербеңиз.|Пешниҳод, ғоя ё хатои техникиро нависед. Ҳуҷҷатҳои махфии тиббиро нафиристед.|Öneri, fikir veya teknik hata yazın. Gizli tıbbi belgeleri göndermeyin.
To‘lov so‘rovi balansni darhol oshirmaydi. Klinikada haqiqiy tranzaksiya tekshiriladi. PIN/CVV yoki SMS kod bermang.|A payment request does not immediately increase your balance. The clinic checks the actual transaction. Never share PIN/CVV or SMS codes.|Запрос не пополняет баланс сразу. Клиника проверяет фактический платёж. Не сообщайте PIN/CVV или SMS-коды.|Төлем сұрауы балансты бірден арттырмайды. Клиника нақты транзакцияны тексереді. PIN/CVV не SMS кодын бермеңіз.|Төлөм сурамы балансты дароо көбөйтпөйт. Клиника чыныгы транзакцияны текшерет. PIN/CVV же SMS код бербеңиз.|Дархости пардохт бақияро фавран зиёд намекунад. Клиника амалиёти воқеиро месанҷад. PIN/CVV ё рамзи SMS надиҳед.|Ödeme talebi bakiyeyi hemen artırmaz. Klinik gerçek işlemi kontrol eder. PIN/CVV veya SMS kodu paylaşmayın.
Click/Payme avtomatik integratsiyasi ulanmagan. Mavjud tasdiqlangan tranzaksiya bo‘lsa, uning ID sini yuboring. Yangi pul o‘tkazishdan avval klinika bilan tekshiring.|Automatic Click/Payme integration is not connected. If you have a verified transaction, send its ID. Check with the clinic before transferring new funds.|Автоматическая интеграция Click/Payme не подключена. Если есть подтверждённая транзакция, отправьте её ID. Перед новым переводом уточните в клинике.|Click/Payme автоматты интеграциясы қосылмаған. Расталған транзакция болса, ID жіберіңіз. Жаңа аударым алдында клиникадан нақтылаңыз.|Click/Payme автоматтык интеграциясы кошулган эмес. Ырасталган транзакция болсо, ID жибериңиз. Жаңы которуудан мурда клиникадан тактаңыз.|Интегратсияи худкори Click/Payme пайваст нест. Агар амалиёти тасдиқшуда дошта бошед, ID фиристед. Пеш аз интиқоли нав аз клиника пурсед.|Otomatik Click/Payme entegrasyonu bağlı değil. Onaylı işlem varsa ID gönderin. Yeni para transferinden önce klinikle doğrulayın.
Bron klinika tasdig‘idan keyin kuchga kiradi. Narx kunlik.|Reservation takes effect after clinic confirmation. Price is per day.|Бронь вступает в силу после подтверждения клиникой. Цена за сутки.|Брон клиника растағаннан кейін күшіне енеді. Баға тәуліктік.|Брон клиника ырастагандан кийин күчүнө кирет. Баа күндүк.|Брон пас аз тасдиқи клиника эътибор пайдо мекунад. Нарх барои як рӯз.|Rezervasyon klinik onayından sonra geçerlidir. Fiyat günlüktür.
Qabul|Appointment|Приём|Қабылдау|Кабыл алуу|Қабул|Randevu
Tasdiqlash|Confirm|Подтвердить|Растау|Ырастоо|Тасдиқ кардан|Onayla
Vaqt mos emas|Time unsuitable|Время не подходит|Уақыт қолайсыз|Убакыт туура келбейт|Вақт мувофиқ нест|Saat uygun değil
Palata bronlari|Ward reservations|Брони палат|Палата брондары|Палата брондору|Бронҳои ҳуҷра|Oda rezervasyonları
Balans operatsiyalari|Balance transactions|Операции баланса|Баланс операциялары|Баланс операциялары|Амалиёти бақия|Bakiye işlemleri
To‘lov kartasi hali qo‘shilmagan.|No payment card added yet.|Платёжная карта ещё не добавлена.|Төлем картасы әлі қосылмаған.|Төлөм картасы кошула элек.|Корти пардохт ҳоло илова нашудааст.|Ödeme kartı henüz eklenmedi.
Server bilan aloqa yo‘q.|No server connection.|Нет связи с сервером.|Сервермен байланыс жоқ.|Сервер менен байланыш жок.|Бо сервер алоқа нест.|Sunucu bağlantısı yok.
Support|Support|Поддержка|Қолдау|Жардам|Дастгирӣ|Destek`;
for(const line of extraRows.split('\n')){const [k,...v]=line.split('|');UI[k]=Object.fromEntries(['en','ru','kk','ky','tg','tr'].map((l,i)=>[l,v[i]]));}
