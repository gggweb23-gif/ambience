from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
W,H=1600,2560
src=Image.open('strategia/romance/foto_prova/elegant_couple_4_31530483.jpg').convert('RGB')
s=max(W/src.width,H/src.height); src=src.resize((int(src.width*s),int(src.height*s)),Image.LANCZOS)
x0=(src.width-W)//2; y0=max(0,int((src.height-H)*0.35)); img=src.crop((x0,y0,x0+W,y0+H))
a=np.array(img).astype(np.float32); y=np.linspace(0,1,H)[:,None]
top=np.clip(1-y/0.22,0,1)*0.75; bot=np.clip((y-0.52)/0.30,0,1)*0.88
a*= (1-np.maximum(top,bot))[...,None]; img=Image.fromarray(a.clip(0,255).astype('uint8'))
F='strumenti/fonts_romanzi/'
cz=lambda n,w=700: (lambda f:(f.set_variation_by_axes([w]),f)[1])(ImageFont.truetype(F+'Cinzel.ttf',n))
gv=ImageFont.truetype(F+'GreatVibes-Regular.ttf.ttf',330)
pf=ImageFont.truetype(F+'PlayfairDisplay-Italic.ttf',54); pf.set_variation_by_axes([500])
def oro(txt,font,cy,spacing=0,shadow=True):
    d0=ImageDraw.Draw(Image.new('L',(1,1)));
    if spacing:
        ws=[d0.textlength(c,font=font) for c in txt]; tw=sum(ws)+spacing*(len(txt)-1)
    else: tw=d0.textlength(txt,font=font)
    bb=font.getbbox(txt); th=bb[3]-bb[1]
    m=Image.new('L',(W,H),0); dm=ImageDraw.Draw(m); x=(W-tw)/2
    if spacing:
        for c,w in zip(txt,ws): dm.text((x,cy-th/2-bb[1]),c,font=font,fill=255); x+=w+spacing
    else: dm.text((x,cy-th/2-bb[1]),txt,font=font,fill=255)
    if shadow:
        sh=m.filter(ImageFilter.GaussianBlur(10)); img.paste((0,0,0),(0,0),sh.point(lambda v:v*0.8))
    g=np.zeros((H,W,3),np.uint8); t=np.clip((np.arange(H)-(cy-th/2))/max(th,1),0,1)[:,None]
    c1=np.array([250,226,160]);c2=np.array([196,146,62])
    g[:]=(c1+(c2-c1)*t[...,None]).astype(np.uint8)
    img.paste(Image.fromarray(g),(0,0),m)
def crema(txt,font,cy,col=(245,236,220),spacing=0):
    oro_c=img; d=ImageDraw.Draw(img); bb=font.getbbox(txt)
    if spacing:
        ws=[d.textlength(c,font=font) for c in txt]; x=(W-sum(ws)-spacing*(len(txt)-1))/2
        for c,w in zip(txt,ws): d.text((x,cy-(bb[3]+bb[1])/2),c,font=font,fill=col); x+=w+spacing
    else: d.text(((W-d.textlength(txt,font=font))/2,cy-(bb[3]+bb[1])/2),txt,font=font,fill=col)
oro('SPOSE PER CONTRATTO',cz(64),150,spacing=14)
crema('— LIBRO 1 —',cz(42,500),240,spacing=10)
oro('La sposa',gv,1800)
oro('DEL PROFUMO',cz(170,800),2010,spacing=6)
crema('Un matrimonio di convenienza con il miliardario',pf,2165)
crema('che non crede nell’amore',pf,2240)
oro('CAMILLE MORETTI',cz(66,600),2430,spacing=18,shadow=False)
img.save('annunci/copertine_romanzi/sposa_del_profumo.jpg',quality=92)
