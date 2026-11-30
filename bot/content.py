import config
DEFAULTS={
'about':('Humo Med haqida','Humo Med proktologiya klinikasi 24/7 ishlaydi. Klinika tajribasi 8 yil. '+('Ochilish sanasi: '+config.CLINIC_OPENED if config.CLINIC_OPENED else 'Ochilish sanasi hali tasdiqlanmagan.')),
'safety':('Xavfsizlik va malaka','Lazer xonasi mavjud. Xavfsizlik protokollari va sertifikatlar haqida klinikadan aniqlashtiring. Muolaja xavfi va foydasini shifokor bilan muhokama qiling.'),
'hasan':('Sulaymonov Hasanjon','1992-yil. Lazer jarrohligi 8 yil, proktologiya 7 yil. Rossiya, Turkiya, Ozarbayjon va Qozog‘istonda malaka oshirgan.'),
'zuh':('Xolikov Zuhriddin','1995-yil. 4 yillik tajriba. Klinikada boshqa mutaxassislar ham bor.'),
'consult':('Konsultatsiya','Oddiy narx 70 000 so‘m. Bot orqali birinchi marta 50 000 so‘m.'),
'normal':('Oddiy palata','200 000 so‘m bir kun uchun. 2–4 kishilik, Wi-Fi, televizor.'),
'lux':('Lyuks palata','250 000 so‘m bir kun uchun. 2–3 kishilik, Wi-Fi, televizor va shaxsiy hammom.'),
'food':('Ovqatlanish','Kuniga uch mahal parhez ovqat.'),
'laser':('Lazer xonasi','Klinikada lazer xonasi bor. Muolaja mosligini shifokor belgilaydi.'),
'location':('Manzil', (config.CLINIC_ADDRESS or 'Klinika manzilini xaritadan ko‘ring.')+' '+config.MAP_URL),
'phone':('Aloqa','Klinika telefoni: +998 97 992 11 11. Har kuni 24 soat.'),
'booking':('Qabulga yozilish','Ilovadan shifokor va qulay vaqtni tanlang. Klinika xodimi arizani ko‘rib chiqadi.'),
'support':('Texnik yordam','Savol, xatolik yoki taklif bo‘lsa, Support bo‘limida yozing.')}
