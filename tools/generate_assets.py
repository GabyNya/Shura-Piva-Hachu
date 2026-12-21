#!/usr/bin/env python3
"""Generate original pixel-art assets for Shura: Piva Hachu."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, random, wave, struct
ROOT=Path(__file__).resolve().parents[1]
random.seed(2412)
def font(size):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf']:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
def kitchen():
    w,h=540,960; im=Image.new('RGB',(w,h),'#211522'); d=ImageDraw.Draw(im)
    d.rectangle((0,0,w,610),fill='#62404b')
    for y in range(18,610,42):
      for x in range(15,540,42):
        d.rectangle((x,y,x+1,y+1),fill='#b17a79'); d.line((x-5,y+8,x,y+2,x+5,y+8),fill='#9a626b',width=2); d.ellipse((x-3,y+8,x+3,y+14),fill='#b77b7d')
    d.polygon([(0,610),(540,610),(540,960),(0,960)],fill='#53352d')
    for y in range(630,960,42):
      d.line((0,y,540,y-5),fill='#80513b',width=4)
      for x in range((y*3)%120,540,145): d.line((x,y,x+8,y+38),fill='#39272a',width=2)
    d.rectangle((38,110,252,385),fill='#342e49'); d.rectangle((48,120,242,375),fill='#68758b')
    for i in range(10):
      x=53+i*19; bh=random.randint(45,135); d.rectangle((x,375-bh,x+12,375),fill=random.choice(['#39445b','#4a5065','#55556a']))
      for yy in range(385-bh,370,16): d.point((x+4,yy),fill='#e9c58d')
    d.rectangle((139,120,149,375),fill='#4e293a'); d.rectangle((48,245,242,255),fill='#4e293a')
    d.polygon([(25,90),(78,95),(92,408),(38,390)],fill='#8d2347'); d.polygon([(215,95),(267,88),(255,395),(205,408)],fill='#8d2347')
    for x in [48,64,229,245]:
      for y in range(120,385,32): d.line((x,y,x+5,y+17),fill='#c54d6b',width=3)
    d.rectangle((300,140,515,475),fill='#4a2d2c'); d.rectangle((310,150,505,465),fill='#754535')
    for y in [160,255,355]:
      d.rectangle((315,y,500,y+6),fill='#342426')
      for x in range(325,500,44):
        d.rectangle((x,y-65,x+34,y-8),fill=random.choice(['#b7a17b','#71816c','#a75c58'])); d.rectangle((x+4,y-58,x+30,y-15),outline='#e0c18c',width=2)
    d.rectangle((18,440,150,745),fill='#87908b'); d.rectangle((25,448,143,737),fill='#b3b8a8'); d.line((25,580,143,580),fill='#6d7772',width=4); d.rectangle((128,510,134,560),fill='#4b5150')
    for x,y,c in [(42,478,'#d75c74'),(80,490,'#e2c16f'),(105,620,'#8d2347'),(55,650,'#587e83')]: d.rounded_rectangle((x,y,x+25,y+22),4,fill=c,outline='#f1d8b5',width=2)
    d.polygon([(115,650),(465,650),(520,730),(60,730)],fill='#a36c43'); d.polygon([(60,730),(520,730),(492,805),(85,805)],fill='#68402f')
    d.polygon([(90,805),(125,805),(110,930),(80,930)],fill='#523329'); d.polygon([(455,805),(490,805),(510,930),(475,930)],fill='#523329')
    d.polygon([(175,657),(410,657),(438,715),(148,715)],fill='#e2c9b7')
    for x in range(185,410,24): d.line((x,665,x+4,704),fill='#bd8e8c',width=2)
    d.rounded_rectangle((365,490,480,570),8,fill='#5a302e',outline='#c38b63',width=5); d.rectangle((377,502,435,545),fill='#272b30')
    for x in range(382,432,8): d.line((x,506,x,540),fill='#8b7771',width=2)
    d.ellipse((445,512,468,535),fill='#d0a46b')
    d.ellipse((390,55,485,150),fill='#3b2a2b',outline='#d6b17a',width=6); d.ellipse((400,65,475,140),fill='#e6d4b4')
    d.line((438,102,438,78),fill='#493039',width=4); d.line((438,102,458,111),fill='#493039',width=3)
    d.rectangle((480,570,520,630),fill='#a95f4b'); d.line((500,575,496,520),fill='#55764d',width=5)
    for x,y in [(480,535),(510,525),(488,510),(515,550)]: d.ellipse((x-12,y-8,x+12,y+8),fill='#6f9860')
    glow=Image.new('RGBA',(w,h),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    for r in range(130,0,-4): gd.ellipse((210-r,420-r,210+r,420+r),fill=(255,185,105,max(1,int(1.8*(130-r)))))
    im=Image.alpha_composite(im.convert('RGBA'),glow).convert('RGB'); d=ImageDraw.Draw(im)
    d.line((210,0,210,230),fill='#30242a',width=5); d.polygon([(165,225),(255,225),(240,285),(180,285)],fill='#d8ad79',outline='#f5d49b')
    px=im.load()
    for _ in range(18000):
      x=random.randrange(w); y=random.randrange(h); r,g,b=px[x,y]; delta=random.choice([-12,-7,6,10]); px[x,y]=(max(0,min(255,r+delta)),max(0,min(255,g+delta)),max(0,min(255,b+delta)))
    im.save(ROOT/'assets/backgrounds/kitchen.png')
def shura(kind='idle'):
    im=Image.new('RGBA',(256,384),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.polygon([(89,270),(121,270),(119,365),(94,365)],fill='#2c2736',outline='#16131d'); d.polygon([(137,270),(169,270),(169,365),(144,365)],fill='#2c2736',outline='#16131d')
    d.polygon([(77,190),(181,190),(190,286),(68,286)],fill='#6f2942',outline='#231622')
    d.polygon([(81,132),(111,118),(146,118),(176,136),(185,228),(72,228)],fill='#ead4c6',outline='#33212b'); d.polygon([(109,120),(145,120),(152,139),(101,139)],fill='#b87d7b')
    for x,y in [(96,168),(151,182),(120,205)]:
      d.ellipse((x,y,x+9,y+9),fill='#b52e54'); d.ellipse((x+8,y,x+17,y+9),fill='#d44b68'); d.line((x+8,y,x+10,y-7),fill='#54704d',width=2)
    d.polygon([(80,140),(62,150),(49,214),(64,221),(93,166)],fill='#e8b89e',outline='#3c2530'); d.polygon([(177,140),(195,151),(207,211),(192,220),(165,166)],fill='#e8b89e',outline='#3c2530')
    d.rectangle((112,103,145,137),fill='#e9b99f',outline='#3b2530'); d.ellipse((68,20,188,154),fill='#edc2a9',outline='#2a1b27',width=4)
    d.ellipse((61,75,83,110),fill='#dca58f',outline='#2a1b27',width=3); d.ellipse((174,75,196,110),fill='#dca58f',outline='#2a1b27',width=3)
    d.polygon([(68,74),(72,24),(100,5),(154,9),(184,37),(190,132),(179,260),(159,274),(164,141),(91,145),(94,270),(73,252),(61,144)],fill='#76213e',outline='#251522')
    d.polygon([(72,54),(94,18),(130,11),(166,25),(183,61),(173,130),(161,112),(157,53),(120,39),(91,63)],fill='#a62b50')
    d.ellipse((78,36,178,146),fill='#efc5ad',outline='#2a1b27',width=3)
    d.polygon([(75,64),(84,27),(110,13),(151,17),(178,45),(174,79),(163,65),(155,84),(145,65),(133,82),(122,65),(108,83),(96,66),(84,83)],fill='#982747',outline='#2a1b27')
    for x in [92,107,123,139,154]: d.line((x,28,x+2,63),fill='#d64b68',width=3)
    if kind=='blink':
      d.line((96,94,116,94),fill='#422634',width=4); d.line((140,94,160,94),fill='#422634',width=4)
    elif kind=='happy':
      d.arc((94,83,119,104),190,340,fill='#432536',width=4); d.arc((138,83,163,104),190,340,fill='#432536',width=4)
    else:
      d.ellipse((96,84,116,105),fill='#49313d'); d.ellipse((140,84,160,105),fill='#49313d')
      d.ellipse((101,86,107,93),fill='#fff0df'); d.ellipse((145,86,151,93),fill='#fff0df')
    d.line((126,105,124,116),fill='#bd837c',width=2)
    if kind=='happy': d.arc((115,111,143,132),5,170,fill='#9d3e53',width=3)
    else: d.line((119,124,139,124),fill='#9d3e53',width=3)
    d.ellipse((83,108,99,117),fill='#e79b9a'); d.ellipse((158,108,174,117),fill='#e79b9a')
    for x in [76,82,170,177]: d.line((x,93,x+(-3 if x<120 else 3),218),fill='#c34867',width=3)
    d.polygon([(73,145),(84,149),(79,238),(69,246)],fill='#5e1c37'); d.polygon([(174,148),(184,155),(185,237),(176,249)],fill='#5e1c37')
    return im
if __name__=='__main__':
    (ROOT/'assets/backgrounds').mkdir(parents=True,exist_ok=True)
    (ROOT/'assets/characters').mkdir(parents=True,exist_ok=True)
    (ROOT/'assets/ui').mkdir(parents=True,exist_ok=True)
    (ROOT/'assets/audio').mkdir(parents=True,exist_ok=True)
    kitchen()
    for k,n in [('idle','shura_idle'),('blink','shura_blink'),('happy','shura_happy'),('eat','shura_eat')]: shura(k).save(ROOT/f'assets/characters/{n}.png')
    icon=Image.new('RGBA',(256,256),'#541a32'); d=ImageDraw.Draw(icon); d.ellipse((48,25,208,185),fill='#982747',outline='#ff769d',width=7); d.text((78,195),'ШУРА',font=font(28),fill='#fff0e9'); icon.save(ROOT/'assets/ui/icon.png')
    preview=Image.new('RGB',(900,680),'#160d16'); pd=ImageDraw.Draw(preview); pd.text((28,18),'SHURA: PIVA HACHU — PIXEL ART ATLAS',font=font(24),fill='#fff0e9')
    bg=Image.open(ROOT/'assets/backgrounds/kitchen.png'); bg.thumbnail((260,460)); preview.paste(bg,(25,80))
    pd.text((320,80),'SHURA / CHARACTER STATES',font=font(18),fill='#ff769d')
    for i,n in enumerate(['shura_idle','shura_blink','shura_happy','shura_eat']):
      a=Image.open(ROOT/f'assets/characters/{n}.png'); a.thumbnail((110,165)); preview.paste(a,(320+i*135,120),a); pd.text((320+i*135,295),n.replace('shura_',''),font=font(14),fill='#fff0e9')
    pd.text((320,365),'Palette: #160D16  #8D2347  #541A32',font=font(16),fill='#f4cb77'); pd.text((320,400),'Hand-built raster assets • nearest-neighbor',font=font(14),fill='#fff0e9')
    preview.save(ROOT/'atlas-preview.png'); preview.save(ROOT/'docs/atlas-preview.png')
    sr=22050; duration=12; out=ROOT/'assets/audio/kitchen_ambience.wav'
    with wave.open(str(out),'w') as wav:
      wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(sr); frames=[]
      for i in range(sr*duration):
        t=i/sr; rain=(random.random()*2-1)*0.025; tone=0.018*math.sin(2*math.pi*110*t)+0.009*math.sin(2*math.pi*164.81*t)+0.006*math.sin(2*math.pi*220*t); env=0.65+0.35*math.sin(2*math.pi*t/6)
        v=max(-1,min(1,(rain+tone)*env)); frames.append(struct.pack('<h',int(v*32767)))
      wav.writeframes(b''.join(frames))
    print('Generated kitchen, four Shura poses, icon, atlas preview, ambience.')
