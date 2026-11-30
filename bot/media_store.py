"""Public clinic assets only, never patient records. No arbitrary HTML/SVG uploads."""
import os, uuid, pathlib, logging
import config, db
SECTIONS=set('intro about work patients hem laser wards_normal wards_lux2 wards_lux3 wards location gallery videos certs safety news audio badge background'.split())
TYPES={'.jpg':'image','.jpeg':'image','.png':'image','.webp':'image','.mp4':'video','.webm':'video','.mp3':'audio','.ogg':'audio','.wav':'audio'}
def kind_of(name): return TYPES.get(pathlib.Path(name).suffix.lower())
async def save_upload(part,name):
    ext=pathlib.Path(name).suffix.lower(); file=uuid.uuid4().hex+ext; path=os.path.join(config.MEDIA_DIR,file); size=0; head=b''
    try:
        with open(path,'xb') as f:
            while True:
                chunk=await part.read_chunk()
                if not chunk: break
                if not head: head=chunk[:32]
                size+=len(chunk)
                if size>200*1024*1024: raise ValueError('too_big')
                f.write(chunk)
        good={'.jpg':head.startswith(b'\xff\xd8\xff'),'.jpeg':head.startswith(b'\xff\xd8\xff'),'.png':head.startswith(b'\x89PNG\r\n\x1a\n'),'.webp':head.startswith(b'RIFF') and head[8:12]==b'WEBP','.mp4':head[4:8]==b'ftyp','.webm':head.startswith(b'\x1a\x45\xdf\xa3'),'.mp3':head.startswith(b'ID3') or (len(head)>1 and head[0]==255 and head[1]&224==224),'.ogg':head.startswith(b'OggS'),'.wav':head.startswith(b'RIFF') and head[8:12]==b'WAVE'}
        if not good.get(ext): raise ValueError('invalid_media')
        return path,size
    except BaseException:
        if os.path.exists(path): os.unlink(path)
        raise
async def process(mid,tmp,kind):
    db.run("UPDATE media SET file=?,status='ready' WHERE id=?",(os.path.basename(tmp),mid))
async def remove_files(row):
    if row.get('file') and os.path.basename(row['file'])==row['file']:
        p=os.path.join(config.MEDIA_DIR,row['file'])
        if os.path.isfile(p): os.unlink(p)
