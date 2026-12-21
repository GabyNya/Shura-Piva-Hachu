#!/usr/bin/env python3
"""Generate the detailed, hand-built pixel-art art pack for Shura: Piva Hachu.
No image-generation service is used; all assets are drawn deterministically with Pillow.
"""
from PIL import Image, ImageDraw
from pathlib import Path
import random
random.seed(731)
ROOT=Path(__file__).resolve().parents[1]
BG=ROOT/"assets/backgrounds"; CH=ROOT/"assets/characters"; UI=ROOT/"assets/ui"
for p in (BG,CH,UI): p.mkdir(parents=True,exist_ok=True)
W,H=832,468
im=Image.new("RGB",(W,H),"#241a2c"); d=ImageDraw.Draw(im)
# wallpaper and wooden floor
d.rectangle((0,0,W,330),fill="#513447")
for y in range(8,330,24):
 for x in range(8,W,28):
  d.line((x,y-5,x+5,y,x,y+5,x-5,y),fill="#875364",width=1); d.point((x,y),fill="#d18a8e")
d.rectangle((0,330,W,H),fill="#39272d")
for y in range(338,H,22):
 d.line((0,y,W,y-4),fill="#8a5a43",width=2)
 for x in range((y*7)%80,W,110): d.line((x,y,x+28,y+20),fill="#241c27",width=2)
# moonlit window and city
d.rectangle((205,38,430,275),fill="#211827",outline="#bd8b81",width=8); d.rectangle((214,47,421,266),fill="#17233d")
d.rectangle((214,195,421,266),fill="#26334e")
for x,y,w,h in [(222,164,27,101),(253,145,30,120),(292,178,26,87),(325,130,36,135),(369,158,24,107),(396,180,20,85)]:
 d.rectangle((x,y,x+w,y+h),fill="#202c45")
 for wy in range(y+12,y+h-8,18):
  for wx in range(x+6,x+w-4,12):
   if random.random()<.42: d.rectangle((wx,wy,wx+4,wy+7),fill="#e9b879")
d.ellipse((245,70,290,115),fill="#e9dfc9"); d.ellipse((256,62,297,105),fill="#17233d")
for _ in range(35):
 x=random.randint(220,415); y=random.randint(55,185); d.point((x,y),fill="#e7cda9")
# curtains
for x,flip in [(190,False),(430,True)]:
 pts=[(x,25),(x+30,28),(x+18,276),(x-8,276)] if not flip else [(x,25),(x+35,25),(x+48,276),(x+8,276)]
 d.polygon(pts,fill="#8d3150",outline="#351d32")
 for k in range(4): d.line((x+5+k*7,35,x+(-3 if not flip else 14)+k*7,268),fill="#d45d7c",width=2)
# upper cabinets, shelves, jars
for x in [535,640,745]:
 d.rectangle((x,15,x+82,145),fill="#754438",outline="#2b1c29",width=6); d.rectangle((x+7,22,x+75,137),outline="#c18b68",width=2); d.rectangle((x+65,72,x+69,91),fill="#e5b878")
for x in range(535,820,48):
 d.rectangle((x,165,x+33,216),fill=random.choice(["#75806c","#a55c61","#c19a70","#596b72"]),outline="#30212d",width=2)
 d.rectangle((x+3,158,x+30,166),fill="#d4b78e"); d.line((x+6,178,x+26,178),fill="#ead4b3",width=2)
d.rectangle((520,220,831,230),fill="#3a222c",outline="#bd805e",width=2)
# tiled backsplash and stove
for y in range(238,330,22):
 for x in range(520,832,28):
  d.rectangle((x,y,x+27,y+21),fill="#68434f",outline="#a47777",width=1); d.line((x+3,y+3,x+24,y+18),fill="#80505c",width=1)
d.rectangle((570,285,812,418),fill="#39303a",outline="#c18a7b",width=5); d.rectangle((584,299,798,340),fill="#1c1c29",outline="#96717a",width=3)
for x in [615,670,725,780]: d.ellipse((x-13,350,x+13,376),fill="#211c28",outline="#b78c80",width=3)
d.rectangle((610,388,775,405),fill="#a85d67")
# fridge, magnets and note
d.rectangle((22,115,165,378),fill="#b7a8a5",outline="#2a202c",width=7); d.rectangle((29,122,158,370),fill="#d0c1b8",outline="#78606a",width=2); d.line((29,245,158,245),fill="#75606a",width=4)
d.rectangle((145,180,151,226),fill="#66535e"); d.rectangle((145,270,151,318),fill="#66535e")
for x,y,c in [(42,145,"#c45c72"),(93,138,"#e5c17d"),(55,280,"#78918a"),(105,294,"#9c5366")]:
 d.rectangle((x,y,x+28,y+32),fill=c,outline="#4a3040",width=2); d.point((x+14,y+10),fill="#f5d6b2")
d.rectangle((39,195,125,230),fill="#f0d7c2",outline="#9b5265",width=2); d.text((46,201),"ПИВО ♥",fill="#6d2c46")
# warm pendant lamp
d.line((405,0,405,24),fill="#211827",width=4); d.polygon([(365,25),(445,25),(432,62),(378,62)],fill="#d9ad79",outline="#352331"); d.rectangle((385,48,425,57),fill="#fff0c7")
# chair and long-haired Shura seated at table
d.rectangle((300,270,535,440),fill="#59303c",outline="#251a28",width=7); d.rectangle((315,282,520,422),fill="#8c4555",outline="#c17a78",width=3)
d.ellipse((330,90,555,340),fill="#641b3b",outline="#211827",width=6)
d.polygon([(345,185),(350,340),(380,430),(410,430),(397,240)],fill="#6b1d3c",outline="#211827")
d.polygon([(505,175),(530,330),(520,430),(485,430),(480,240)],fill="#4c1937",outline="#211827")
d.polygon([(365,250),(405,232),(466,235),(512,270),(535,378),(330,378)],fill="#312638",outline="#1d1724")
d.polygon([(407,238),(452,238),(470,270),(388,270)],fill="#ead2c6",outline="#7b4054")
for cx in (421,438): d.ellipse((cx-8,302,cx+8,318),fill="#c83e62",outline="#f28aa0",width=2)
d.line((421,303,430,289,438,303),fill="#73905f",width=2)
d.polygon([(366,274),(390,278),(385,350),(344,365),(328,348)],fill="#f0c4b0",outline="#43263b")
d.polygon([(495,278),(516,292),(540,350),(512,363),(480,330)],fill="#e8b8aa",outline="#43263b")
d.rectangle((410,205,455,255),fill="#e6b5a5",outline="#48263a",width=3)
d.ellipse((358,86,510,250),fill="#f0c5b0",outline="#271927",width=6)
d.ellipse((365,180,402,203),fill="#e98d99"); d.ellipse((470,180,503,203),fill="#e98d99")
d.pieslice((350,72,520,238),180,360,fill="#8e2347",outline="#211827",width=5)
d.polygon([(355,140),(366,95),(401,75),(450,75),(495,102),(515,150),(493,133),(481,169),(464,139),(445,170),(430,137),(409,170),(393,137),(378,160)],fill="#8d2347",outline="#261729")
for pts in [[(375,111),(393,94),(415,89)],[(421,90),(452,91),(476,111)],[(367,158),(380,130),(390,118)],[(480,120),(496,145),(498,175)]]: d.line(pts,fill="#e65a7a",width=4)
for cx in (402,466):
 d.polygon([(cx-22,158),(cx-12,145),(cx+12,145),(cx+22,158),(cx+9,174),(cx-12,173)],fill="#fff0e6",outline="#382034")
 d.ellipse((cx-8,150,cx+8,173),fill="#9f234d"); d.ellipse((cx-3,151,cx+3,160),fill="#fff4e7")
 d.line((cx-22,157,cx-13,146,cx+8,145,cx+22,157),fill="#321c30",width=4)
d.line((381,137,416,134),fill="#51243a",width=4); d.line((451,134,486,137),fill="#51243a",width=4)
d.line((434,169,430,180),fill="#bd7c7e",width=2); d.arc((416,184,452,205),5,170,fill="#9d4059",width=3)
d.polygon([(355,135),(368,117),(377,220),(391,283),(375,295),(354,225)],fill="#6c1b3d",outline="#211827")
d.polygon([(493,130),(507,145),(510,240),(495,294),(480,280),(489,210)],fill="#5c1938",outline="#211827")
for x in (365,372,500,493): d.line((x,158,x+(-2 if x<430 else 2),270),fill="#cf456b",width=2)
# foreground table, cloth, dried fish, bottle and glass
d.polygon([(0,370),(832,370),(832,468),(0,468)],fill="#704431",outline="#291e28")
d.polygon([(0,405),(832,405),(832,468),(0,468)],fill="#873e55",outline="#261a28")
for x in range(10,832,34): d.line((x,410,x+8,465),fill="#d58a91",width=1)
for x,y in [(585,431),(605,424),(625,432)]:
 d.ellipse((x-15,y-7,x+15,y+7),fill="#d8b48e",outline="#553340",width=2); d.polygon([(x+12,y),(x+22,y-7),(x+22,y+7)],fill="#d8b48e")
d.ellipse((560,413,652,452),outline="#f0d8c5",width=3)
d.rectangle((78,392,105,449),fill="#5d302a",outline="#251a27",width=3); d.rectangle((84,382,99,397),fill="#4a2729",outline="#c18b62",width=2); d.rectangle((81,414,102,435),fill="#d3ad78"); d.text((83,418),"П",fill="#4b2930")
d.rectangle((690,414,724,456),fill="#b4d1d2",outline="#f3dfce",width=3); d.rectangle((694,434,720,451),fill="#c68a46")
# grain and small pixel highlights
pix=im.load()
for _ in range(8500):
 x=random.randrange(W); y=random.randrange(H); r,g,b=pix[x,y]; q=random.choice([-13,-8,7,11]); pix[x,y]=(max(0,min(255,r+q)),max(0,min(255,g+q)),max(0,min(255,b+q)))
im=im.resize((W*2,H*2),Image.Resampling.NEAREST)
im.save(BG/"kitchen_pixel.png",optimize=True)
# portrait card
p=Image.new("RGB",(256,256),"#24182d"); pd=ImageDraw.Draw(p)
pd.rectangle((8,8,248,248),fill="#45243b",outline="#e27b91",width=5); pd.ellipse((35,15,220,250),fill="#711d40",outline="#211827",width=5); pd.ellipse((53,38,204,220),fill="#efc3ad",outline="#211827",width=5)
pd.pieslice((42,8,215,220),180,360,fill="#98264b",outline="#211827",width=5)
pd.polygon([(48,100),(58,35),(95,13),(157,18),(202,58),(212,120),(186,96),(174,125),(157,91),(138,128),(118,92),(96,123),(76,94)],fill="#8d2347",outline="#211827")
for cx in (93,163):
 pd.polygon([(cx-23,116),(cx-10,102),(cx+10,102),(cx+23,116),(cx+9,135),(cx-10,135)],fill="#fff0e7",outline="#321b30"); pd.ellipse((cx-8,108,cx+8,134),fill="#a51f50"); pd.ellipse((cx-3,110,cx+3,118),fill="#fff6e9")
pd.line((72,96,111,91),fill="#351b31",width=5); pd.line((145,91,184,96),fill="#351b31",width=5); pd.arc((110,145,148,176),5,170,fill="#a3445b",width=4)
pd.ellipse((65,142,94,158),fill="#ec8c9b"); pd.ellipse((165,142,194,158),fill="#ec8c9b")
p.save(CH/"shura_portrait_pixel.png",optimize=True)
# 8 handcrafted pixel icons in a 4x2 atlas
sheet=Image.new("RGBA",(256,128),(0,0,0,0)); sd=ImageDraw.Draw(sheet)
for i,k in enumerate(["beer","cherry","fish","heart","shop","trophy","moon","save"]):
 x0=(i%4)*64; y0=(i//4)*64
 sd.rounded_rectangle((x0+5,y0+5,x0+59,y0+59),radius=8,fill="#54223d",outline="#f18aa2",width=3)
 if k=="beer":
  sd.rectangle((x0+20,y0+15,x0+42,y0+48),fill="#e9b45f",outline="#2b1a2a",width=3); sd.rectangle((x0+24,y0+10,x0+39,y0+18),fill="#fff0c9"); sd.rectangle((x0+42,y0+23,x0+49,y0+39),outline="#f2d5a7",width=3)
 elif k=="cherry":
  sd.ellipse((x0+14,y0+27,x0+33,y0+47),fill="#d83d62",outline="#2b1a2a",width=2); sd.ellipse((x0+31,y0+27,x0+50,y0+47),fill="#bd2e57",outline="#2b1a2a",width=2); sd.line((x0+24,y0+28,x0+31,y0+13,x0+43,y0+19),fill="#8da66a",width=3)
 elif k=="fish":
  sd.ellipse((x0+14,y0+22,x0+48,y0+43),fill="#d5b48b",outline="#2b1a2a",width=3); sd.polygon([(x0+44,y0+32),(x0+55,y0+22),(x0+55,y0+42)],fill="#d5b48b"); sd.point((x0+23,y0+29),fill="#2b1a2a")
 elif k=="heart":
  sd.ellipse((x0+15,y0+18,x0+34,y0+39),fill="#f36b8e"); sd.ellipse((x0+30,y0+18,x0+49,y0+39),fill="#f36b8e"); sd.polygon([(x0+16,y0+29),(x0+48,y0+29),(x0+32,y0+51)],fill="#f36b8e")
 elif k=="shop":
  sd.rectangle((x0+15,y0+25,x0+49,y0+49),fill="#c18b62",outline="#2b1a2a",width=3); sd.polygon([(x0+12,y0+25),(x0+20,y0+13),(x0+44,y0+13),(x0+52,y0+25)],fill="#e6bd8a"); sd.rectangle((x0+28,y0+34,x0+37,y0+49),fill="#5b2a42")
 elif k=="trophy":
  sd.rectangle((x0+22,y0+15,x0+42,y0+36),fill="#edc36f",outline="#2b1a2a",width=3); sd.rectangle((x0+29,y0+37,x0+35,y0+47),fill="#edc36f"); sd.rectangle((x0+21,y0+47,x0+43,y0+51),fill="#edc36f")
 elif k=="moon":
  sd.ellipse((x0+17,y0+13,x0+49,y0+49),fill="#f4d9a5"); sd.ellipse((x0+28,y0+7,x0+54,y0+39),fill="#54223d")
 else:
  sd.rectangle((x0+15,y0+13,x0+49,y0+50),fill="#9d4b69",outline="#2b1a2a",width=3); sd.rectangle((x0+22,y0+15,x0+42,y0+26),fill="#f1d6bd"); sd.rectangle((x0+22,y0+34,x0+42,y0+46),fill="#e4b3a5")
sheet.save(UI/"ui_icons_pixel.png",optimize=True)
print("Generated detailed pixel-art kitchen, Shura portrait and 8 UI icons.")
