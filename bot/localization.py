import re
LANGUAGES={'uz':'Uzbek Latin','uz-Cyrl':'Uzbek Cyrillic','en':'English','ru':'Russian','kk':'Kazakh','ky':'Kyrgyz','tg':'Tajik','tr':'Turkish'}
OPEN={'uz':'Web ilovaga o‘tish','uz-Cyrl':'Веб иловага ўтиш','en':'Open WebApp','ru':'Открыть приложение','kk':'Қосымшаны ашу','ky':'Тиркемени ачуу','tg':'Кушодани барнома','tr':'Uygulamayı aç'}
WELCOME={'uz':'Humo Med klinikasiga xush kelibsiz!','uz-Cyrl':'Humo Med клиникасига хуш келибсиз!','en':'Welcome to Humo Med!','ru':'Добро пожаловать в Humo Med!','kk':'Humo Med клиникасына қош келдіңіз!','ky':'Humo Med клиникасына кош келиңиз!','tg':'Ба Humo Med хуш омадед!','tr':'Humo Med kliniğine hoş geldiniz!'}
MORE={'uz':'Savollar va texnik yordam ilovada.','uz-Cyrl':'Саволлар ва техник ёрдам иловада.','en':'Questions and support are available in the app.','ru':'Вопросы и поддержка доступны в приложении.','kk':'Сұрақтар мен қолдау қосымшада.','ky':'Суроолор жана жардам тиркемеде.','tg':'Саволҳо ва дастгирӣ дар барнома.','tr':'Sorular ve destek uygulamada.'}

def cyrillic(text):
    # Preserve links and placeholders; transliteration is for built-in Uzbek copy, not names.
    table=dict(zip('abcdefghijklmnopqrstuvwxyz','абсдефгҳижклмнопқрстуввхйз'))
    table.update({'c':'с','j':'ж','h':'ҳ','x':'х','w':'в','y':'й','q':'қ','o‘':'ў','g‘':'ғ','sh':'ш','ch':'ч','ng':'нг','yo':'ё','yu':'ю','ya':'я','ye':'е','ts':'ц','’':'ъ','‘':'ъ',"'":'ъ'})
    def word(m):
        s=m.group().replace('ʻ','‘').replace('’','‘').replace("'",'‘'); out=''; i=0
        while i<len(s):
            a=s[i:i+2]; b=s[i]; k=a.lower() if a.lower() in table else b.lower(); n=len(k); v=table.get(k,b)
            if k=='e' and i==0: v='э'
            if b.isupper(): v=v.upper() if s.isupper() else v.capitalize()
            out+=v;i+=n
        return out
    return re.sub(r'https?://[^\s<>]+|<[^>]+>|\{[^}]+\}|[A-Za-zʻ’‘\']+',lambda m:m.group() if m.group().startswith(('http','<','{')) or m.group() in ('Humo','Med','AI','Wi','Fi','Support','Telegram','WebApp','Click','Payme','PIN','CVV','SMS','UZS') else word(m),text)
# Clinical default copy in Cyrillic. Custom owner text remains as authored.
def localized_blocks(blocks, defaults, lang):
    if lang != 'uz-Cyrl': return blocks
    result={}
    for k,v in blocks.items():
        if tuple(v)==tuple(defaults.get(k,())):
            result[k]=[cyrillic(x) for x in v]
        else:
            result[k]=v
    return result
