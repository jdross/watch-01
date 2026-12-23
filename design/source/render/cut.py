"""cut.py [stills sec,sec,...]  joins the shots, adds captions, encodes"""
import os,sys,subprocess,numpy as np
CAPS=False; DROP=os.environ.get('DROP','').split(',')   # CAPS=0 no captions; DROP=back leaves shots out
from PIL import Image,ImageDraw,ImageFont
from shots import SHOTS,SPD,ORDER,FPS
W,H,X=1080,1350,8
SEQ=['hook','day','edge','explode','build','cam','mech','let2','end']; SEQ=[s for s in SEQ if s not in DROP]; N={s:round(SHOTS[s][0]*FPS) for s in SEQ}
st={};t=0
for s in SEQ: st[s]=t; t+=N[s]-X
TOT=t+X
for s in DROP: st.setdefault(s,10**6)
hf=lambda z:ImageFont.truetype('fonts/head.ttf',z); sf=None
def cap(head,sub='',size=92):
    im=Image.new('RGBA',(W,330),(0,0,0,0)); d=ImageDraw.Draw(im); ls=head.split('\n'); y=330-70-(58 if sub else 0)-len(ls)*int(size*.98)
    for l in ls: d.text((W/2,y),l,font=hf(size),fill=(250,238,214,255),anchor='ma',features=['lnum']); y+=int(size*.98)
    if sub: d.text((W/2,y+22),sub,font=sf,fill=(214,205,190,255),anchor='ma')
    return np.asarray(im)
C=[]   # start, end, caption, fade in, fade out
def put(a,b,c,fi=8,fo=8): C.append((a,b,c,fi,fo))
TOPS=[]
def top(head,sub='',size=76):
    im=Image.new('RGBA',(W,330),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((W/2,28),head,font=hf(size),fill=(250,238,214,255),anchor='ma')
    if sub: d.text((W/2,122),sub,font=sf,fill=(214,205,190,255),anchor='ma')
    TOPS.append(np.asarray(im)); return TOPS[-1]
if not CAPS: C.clear()
SCR=np.zeros((430,1,1),np.float32); SCR[:,0,0]=np.linspace(0,1,430)**1.3*.74
load=lambda s,f:np.asarray(Image.open(f'fr/{s}_{f:04d}.jpg'))
def frame(n):
    im=None
    for s in SEQ:
        f=n-st[s]
        if 0<=f<N[s]:
            g=load(s,f)
            if im is None: im=g
            else: w=int(256*(f+1)/(X+1)); im=((im.astype(np.uint16)*(256-w)+g.astype(np.uint16)*w)>>8).astype(np.uint8)
    im=im.copy(); al=[(min(1,(n-a+1)/(fi+1),(b-n)/(fo+1)),c) for a,b,c,fi,fo in C if a<=n<b]
    if al:
        m=max(x for x,_ in al) if n<C[0][0]+9 or n<TOT else 1; b=im[H-430:].astype(np.float32)*(1-SCR*scr(n))
        for x,c in al:
            if any(c is q for q in TOPS): continue
            A=c[...,3:].astype(np.float32)/255*x; b[100:]=b[100:]*(1-A)+c[...,:3]*A
        im[H-430:]=b.astype(np.uint8)
    elif scr(n)>0: im[H-430:]=(im[H-430:]*(1-SCR*scr(n))).astype(np.uint8)
    for x,c in al:
        if any(c is q for q in TOPS): g=im[:430].astype(np.float32)*(1-SCR[::-1]*x*.9); A=c[...,3:].astype(np.float32)/255*x; g[30:360]=g[30:360]*(1-A)+c[...,:3]*A; im[:430]=g.astype(np.uint8)
    return im
def scr(n):  # soft dark band behind the words, off for the lettering close-ups
    if not CAPS: return 0.
    a=(n+1)/12; l0,l1=st['let1'],st['back']; r=max(0,min(1,(n-st['day'])/10)) if n<st['day']+10 else max(0,min(1,(st['mech']+X-n)/8)) if st['mech']<=n<l0+X else 1. if n<l0-6 or n>l1+X+4 else max((l0+X-n)/14,(n-l1+2)/14,0); return min(1.,a,r)
if __name__=='__main__':
    print('length',TOT/FPS,'s',st)
    if len(sys.argv)>1:
        for s in sys.argv[1].split(','): Image.fromarray(frame(int(float(s)*FPS))).save(f'cs/{float(s):05.1f}.jpg',quality=92)
    else:
        p=subprocess.Popen((f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -an -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -profile:v high -preset slow -crf 16 -maxrate 18M -bufsize 30M -g 48 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart '+os.environ.get('OUT','out.mp4')).split(),stdin=subprocess.PIPE)
        for n in range(TOT): p.stdin.write(frame(n).tobytes())
        p.stdin.close(); p.wait()
