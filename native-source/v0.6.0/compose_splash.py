"""User-authorized native asset composition; no new image generation.
Original Pokémon/FireRed logo pixels, corrected existing Grumpig artwork,
existing flame art, native palette/tile maps. Originals remain untouched.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from collections import deque
import struct,json,math
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True)
ROM=Path('work-v07/downloads/Pokemon - Fire Red Version (U) (V1.1).gba').read_bytes()
def unlz(b,a):
 assert b[a]==16
 n=int.from_bytes(b[a+1:a+4],'little');i=a+4;out=bytearray()
 while len(out)<n:
  flags=b[i];i+=1
  for j in range(8):
   if len(out)>=n:break
   if flags&(128>>j):
    x,y=b[i:i+2];i+=2;length=(x>>4)+3;distance=((x&15)<<8|y)+1
    for _ in range(length):out.append(out[-distance])
   else:out.append(b[i]);i+=1
 return bytes(out)
def palette(b):
 return [((v&31)*255//31,((v>>5)&31)*255//31,((v>>10)&31)*255//31) for (v,) in struct.iter_unpack('<H',b)]
def decode(b,tiles,map,pal,bpp):
 ts=unlz(b,tiles);mp=unlz(b,map);colors=palette(pal);im=Image.new('RGBA',(256,160))
 for y in range(160):
  for x in range(256):
   t=struct.unpack_from('<H',mp,((y//8)*32+x//8)*2)[0];xx=x%8;yy=y%8
   if t&1024:xx=7-xx
   if t&2048:yy=7-yy
   if bpp==8:c=ts[(t&1023)*64+yy*8+xx]
   else:
    v=ts[(t&1023)*32+yy*4+xx//2];c=(v>>(4*(xx%2)))&15
   im.putpixel((x,y),colors[c]+(255 if c else 0,))
 return im
def native_assets():
 original=decode(ROM,0xeab8c4,0xead390,ROM[0xeab6c4:0xeab6c4+416],8)
 original.save(A/'original_logo_rgba.png')
 logo=Image.new('RGBA',(256,160));logo.alpha_composite(original.crop((0,0,172,59)),(3,0))
 # Real FireRed Version badge, below the custom subtitle, left of mascot.
 badge=original.crop((49,58,125,96)).resize((94,47),Image.Resampling.NEAREST)
 logo.alpha_composite(badge,(20,100))
 # Compact italic title compatible with the native low-resolution layout.
 text=Image.new('RGBA',(160,20));d=ImageDraw.Draw(text)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-BoldOblique.ttf',13)
 d.text((2,-2),'KAIZO BACONMON',font=font,fill=(255,255,239,255),stroke_width=1,stroke_fill=(0,0,0,255))
 # Native crisp pixels, no partially translucent text edges.
 text.putalpha(text.getchannel('A').point(lambda a:255 if a>=128 else 0))
 bbox=text.getbbox();text=text.crop(bbox).resize((125,13),Image.Resampling.NEAREST)
 logo.alpha_composite(text,(10,65));logo.save(A/'title_layer.png')
 # Keep approved #3 pose. Segment its purple/neutral/pink character pixels;
 # disconnected floating pearls are excluded, then attached pearls corrected.
 pose=Image.open(P/'pose-native.png').convert('RGB')
 mask=Image.new('L',(240,160));d=ImageDraw.Draw(mask)
 outline=[(99,51),(115,59),(130,59),(152,53),(149,65),(143,74),(145,82),(151,80),(156,77),(162,77),(164,83),(159,89),(150,93),(146,101),(151,108),(160,104),(171,108),(173,117),(170,124),(162,127),(153,126),(151,133),(160,138),(159,143),(146,143),(140,136),(116,134),(108,140),(93,143),(84,139),(87,133),(97,129),(96,118),(89,109),(89,99),(88,93),(83,91),(79,84),(80,77),(85,75),(89,80),(99,83),(105,81),(102,75),(101,67),(100,60)]
 d.polygon(outline,fill=255)
 for y in range(160):
  for x in range(240):
   r,g,b=pose.getpixel((x,y))
   if mask.getpixel((x,y)) and not (b>=g-9 or max(r,g,b)-min(r,g,b)<45):mask.putpixel((x,y),0)
 # Keep largest 8-connected component: mascot, not floating pearl props.
 seen=set();components=[]
 for y in range(160):
  for x in range(240):
   if not mask.getpixel((x,y)) or (x,y) in seen:continue
   q=deque([(x,y)]);seen.add((x,y));component=[]
   while q:
    xx,yy=q.popleft();component.append((xx,yy))
    for dx in [-1,0,1]:
     for dy in [-1,0,1]:
      point=(xx+dx,yy+dy)
      if 0<=point[0]<240 and 0<=point[1]<160 and point not in seen and mask.getpixel(point):seen.add(point);q.append(point)
   components.append(component)
 keep=max(components,key=len);mask=Image.new('L',(240,160))
 for point in keep:mask.putpixel(point,255)
 mon=pose.convert('RGBA');mon.putalpha(mask);d=ImageDraw.Draw(mon)
 # Correct lower-body markings to the approved design: purple pointed lobes
 # around a dark central patch extending down from the torso pearl.
 purple=(171,125,190,255);dark=(51,49,57,255)
 for poly,color in [([(102,96),(115,99),(120,107),(112,111),(102,105)],purple),([(120,99),(137,96),(143,102),(136,113),(127,110)],purple),([(115,91),(122,92),(123,100),(128,107),(126,112),(119,108),(113,99)],dark)]:
  d.polygon(poly,fill=color)
 # Replace pink hands/hooves with the approved pale hoof color.
 for box in [(79,76,90,86),(149,77,166,89),(84,131,110,144),(142,133,163,144)]:
  for y in range(box[1],box[3]):
   for x in range(box[0],box[2]):
    r,g,b,a=mon.getpixel((x,y))
    if a and r>g+20 and b>g+5:mon.putpixel((x,y),(222,216,200,a))
 def pearl(box):
  d.ellipse(box,fill=(16,16,22,255),outline=(0,0,0,255))
  x,y,x2,y2=box;d.ellipse((x+1,y+1,x2-1,y2-1),fill=(52,53,59,255));d.rectangle((x+2,y+1,x+3,y+2),fill=(231,231,239,255))
 pearl((119,57,128,65));pearl((117,64,122,69));pearl((114,90,124,100))
 mon=mon.crop((79,51,174,144));mon.save(A/'grumpig_corrected_pose.png')
 mon=mon.resize((90,88),Image.Resampling.NEAREST)
 hero=Image.new('RGBA',(256,160));hero.alpha_composite(mon,(139,60));hero.save(A/'mascot_layer.png')
 # Use existing flame-art side panel, mirrored; excludes all old title text.
 background=Image.new('RGB',(256,160),(112,0,0))
 flame=pose.crop((0,56,76,142)).resize((120,112),Image.Resampling.NEAREST)
 background.paste(flame,(0,33));background.paste(flame.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(120,33))
 d=ImageDraw.Draw(background);d.rectangle((0,145,255,159),fill=(0,0,0));background.save(A/'background_layer.png')
 # Preserve native PRESS START glyphs, moved below the version badge.
 original_text=decode(ROM,0xeae0b4,0xeae374,ROM[0xeae094:0xeae0b4],4)
 (A/'footer_palette.bin').write_bytes(ROM[0xeae094:0xeae0b4])
 original_text.save(A/'original_footer_rgba.png')
 footer=Image.new('RGBA',(256,160));footer.alpha_composite(original_text.crop((43,130,186,138)),(43,150));footer.save(A/'footer_layer.png')
 preview=background.convert('RGBA');preview.alpha_composite(hero);preview.alpha_composite(footer);preview.alpha_composite(logo)
 preview.crop((0,0,240,160)).convert('RGB').save(P/'splash-concept-native.png')
 preview.crop((0,0,240,160)).resize((960,640),Image.Resampling.NEAREST).save(P/'splash-concept-big.png')
if __name__=='__main__':native_assets()
