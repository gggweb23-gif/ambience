from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
R='/home/claude/repo/ambience/'
W,H=1600,2560; TEAL=(14,154,138); GIALLO=(246,200,58); BIANCO=(255,255,255); SCURO=(16,74,67)
A=lambda s: ImageFont.truetype(R+'ctr_test/Anton.ttf',s)
def M(s,w=800):
    f=ImageFont.truetype(R+'fonts_libreria/Montserrat-var.ttf',s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
im=Image.new('RGB',(W,H),TEAL); d=ImageDraw.Draw(im)
def fit(t,fn,maxw,start):
    s=start
    while d.textlength(t,font=fn(s))>maxw: s-=4
    return fn(s)
# foto: dalla persona vera dell'ebook su Gumroad (coerenza landing/libro)
f=Image.open(R+'annunci/copertine_persone/valeria_pilates_casa_foto.jpg').convert('RGB')
y0,y1=975,2370; ph=y1-y0; pw=W
sc=ph/f.height*1.0
fw=int(f.width*sc); f=f.resize((fw,ph),Image.LANCZOS)
cx=int(0.53*fw); x=max(0,min(fw-pw,cx-pw//2)); im.paste(f.crop((x,0,x+pw,ph)),(0,y0))
# titolo
y=95
for t,c,s in [('PILATES A CASA',BIANCO,330),('PER DIMAGRIRE',GIALLO,330)]:
    fn=fit(t,A,W-170,s); d.text((W//2,y),t,font=fn,fill=c,anchor='mt'); y+=fn.size+40
y+=10
fn=fit('IL PERCORSO PER SGONFIARTI E TONIFICARTI',lambda s:M(s,800),W-150,64)
d.text((W//2,y),'IL PERCORSO PER SGONFIARTI E TONIFICARTI',font=fn,fill=BIANCO,anchor='mt'); y+=fn.size+28
t='15 minuti al giorno · senza attrezzi · schiena protetta'
fn=fit(t,lambda s:M(s,500),W-170,50); d.text((W//2,y),t,font=fn,fill=BIANCO,anchor='mt')
# fascia benefici sotto la foto: niente bollini sopra la persona
d.rectangle((0,y1-130,W,y1),fill=GIALLO)
t='4 SETTIMANE · PER PRINCIPIANTI'
fn=fit(t,A,W-200,96); d.text((W//2,y1-65),t,font=fn,fill=SCURO,anchor='mm')
# brand
fn=A(120); d.text((W//2,(y1+H)//2),'VALERIA FITNESS',font=fn,fill=BIANCO,anchor='mm')
im.save(sys.argv[1],quality=93)
p=im.copy(); p.thumbnail((700,1120)); p.save('/home/claude/pil_prev.jpg',quality=85)
q=im.copy(); q.thumbnail((150,240)); q.save('/home/claude/pil_150.png')
