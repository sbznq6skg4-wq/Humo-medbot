import re, os
import config, db
DEFAULT_THEME={'mode':'auto','accent':'#1f9d55','light_bg':'#f3f8f5','dark_bg':'#0a140f','light_card':'#ffffff','dark_card':'#122119','light_text':'#11251a','dark_text':'#e8f3ec','radius':22,'glass':82,'blur':16,'overlay':75,'font_size':16,'background':'','fit':'cover','animation':True}

def validate_theme(d):
    if not isinstance(d,dict) or set(d)!=set(DEFAULT_THEME): raise ValueError('bad_theme')
    for k in ('accent','light_bg','dark_bg','light_card','dark_card','light_text','dark_text'):
        if not isinstance(d[k],str) or not re.fullmatch(r'#[a-fA-F0-9]{6}',d[k]): raise ValueError('bad_theme')
    for k,lo,hi in [('radius',0,40),('glass',40,100),('blur',0,30),('overlay',0,100),('font_size',14,22)]:
        if type(d[k]) is not int or not lo<=d[k]<=hi: raise ValueError('bad_theme')
    if d['mode'] not in ('auto','light','dark') or d['fit'] not in ('cover','contain') or type(d['animation']) is not bool: raise ValueError('bad_theme')
    bg=d['background']
    if not isinstance(bg,str): raise ValueError('bad_theme')
    if bg:
        if not re.fullmatch(r'/media/[a-f0-9]{32}\.(png|jpg|jpeg|webp)',bg): raise ValueError('bad_theme')
        row=db.one("SELECT id FROM media WHERE file=? AND kind='image' AND status='ready'",(os.path.basename(bg),))
        if not row or not os.path.isfile(os.path.join(config.MEDIA_DIR,os.path.basename(bg))): raise ValueError('bad_theme')
    return d
