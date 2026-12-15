#!/usr/bin/env python3
"""Original Mega Drive Demo Cart using a deliberately small 68000 encoder.

No proprietary ROM, external assembler or network dependency. Reviewed asset input
is mandatory; run only with matching approved asset files.
"""
from __future__ import annotations
from pathlib import Path
import json, hashlib, struct, zipfile, math, colorsys, ast, os

ROOT = Path(__file__).resolve().parent.parent / 'fx-lab'
BASE_KIT = ROOT.parent / 'VRAMpage-MD-Demo-Cart-v0.1-Source-Kit.zip'
APPROVED_KIT_SHA256 = 'fb073ee201ce73072c83a569742a644c2f8c7816e102ffd55ce723154bd67403'
assert hashlib.sha256(BASE_KIT.read_bytes()).hexdigest() == APPROVED_KIT_SHA256, 'Base ROM source kit changed'
# Optional audition and playback builds share the full-show source.
HOOK_PREVIEW=os.environ.get('VRAMPAGE_HOOK_PREVIEW')=='1'
PLAYBACK_MODE=os.environ.get('VRAMPAGE_PLAYBACK_PREVIEW')
INTERACTIVE=PLAYBACK_MODE in ("0.4.0","0.4.1")
DECK=INTERACTIVE or PLAYBACK_MODE in ('0.3.9j','0.3.9k','0.3.9l','0.3.9m')
MORPH=DECK and PLAYBACK_MODE!="0.3.9j"
SYNC=INTERACTIVE or PLAYBACK_MODE=="0.3.9m"
HIGHWAY=INTERACTIVE or PLAYBACK_MODE in ("0.3.9l","0.3.9m")
SCOPE=DECK or PLAYBACK_MODE=='0.3.9i'
NEON=SCOPE or PLAYBACK_MODE=='0.3.9h'
BLAST=NEON or PLAYBACK_MODE=='0.3.9g'
JUKEBOX=BLAST or PLAYBACK_MODE=='0.3.9f'
NIGHT_DRIVE=JUKEBOX or PLAYBACK_MODE=='0.3.9e'
POLISHED=NIGHT_DRIVE or PLAYBACK_MODE=='0.3.9d'
PLAYBACK_PREVIEW=POLISHED or PLAYBACK_MODE in ('1','0.3.9b','0.3.9c')
PLAYBACK_BETA_VERSION='0.3.9a' if PLAYBACK_MODE=='1' else PLAYBACK_MODE
FRAMED_MENU=POLISHED or PLAYBACK_MODE=='0.3.9c'
if PLAYBACK_PREVIEW and HOOK_PREVIEW:
    raise SystemExit('Choose one Demo Cart preview.')
OUT = Path(__file__).resolve().parent / 'build'
if DECK: OUT=OUT/PLAYBACK_MODE
elif SCOPE: OUT=OUT/'psg-scope'
elif NEON: OUT=OUT/'neon'
elif BLAST: OUT=OUT/'afterburn'
elif JUKEBOX: OUT=OUT/'jukebox'
elif NIGHT_DRIVE: OUT=OUT/'night-drive'
elif PLAYBACK_PREVIEW: OUT=OUT/('title-preview' if POLISHED else 'playback-preview')
if HOOK_PREVIEW: OUT=OUT/'music-lab'
OUT.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(BASE_KIT) as archive:
    PATTERNS = archive.read('demo-cart/assets/title_patterns.bin')
    TILEMAP = archive.read('demo-cart/assets/title_tilemap_viewport.bin')
    CRAM = archive.read('demo-cart/assets/title_cram.bin')
    TITLE_FONT_SOURCE = archive.read('demo-cart/polish_title.py').decode('utf-8')
assert len(PATTERNS) % 32 == 0 and len(TILEMAP) == 40*28*2 and len(CRAM) == 128
# Extract only font literals from the reviewed source without executing that script.
def decode_font_literal(node):
    if isinstance(node,ast.Constant) and isinstance(node.value,(str,int)):
        return node.value
    if isinstance(node,ast.List):
        return [decode_font_literal(item) for item in node.elts]
    if isinstance(node,ast.Dict):
        return {decode_font_literal(key):decode_font_literal(value)
                for key,value in zip(node.keys,node.values)}
    if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Mult):
        left=decode_font_literal(node.left);right=decode_font_literal(node.right)
        if isinstance(left,list) and isinstance(right,int) and 0<=right<=8:
            return left*right
    raise ValueError('Unsupported glyph literal in the pinned source kit')
font_ast=ast.parse(TITLE_FONT_SOURCE)
FONT=next(decode_font_literal(stmt.value) for stmt in font_ast.body if isinstance(stmt,ast.Assign) and
          any(isinstance(t,ast.Name) and t.id=='FONT' for t in stmt.targets))
FONT['.']=('00000',)*5+('01100',)*2
pattern_count = len(PATTERNS)//32
assert all((int.from_bytes(TILEMAP[i:i+2],'big') & 0x7ff) < pattern_count for i in range(0,len(TILEMAP),2))

class A68:
    def __init__(self):
        self.data=bytearray(0x200)
        self.labels={};self.fixups=[]
    def here(self): return len(self.data)
    def w(self,x): self.data+=struct.pack('>H',x & 0xFFFF)
    def l(self,x): self.data+=struct.pack('>I',x & 0xFFFFFFFF)
    def label(self,n):
        if n in self.labels: raise ValueError(n)
        self.labels[n]=self.here()
    def branch(self,op,n):
        self.w(op); pos=self.here();self.w(0);self.fixups.append((pos,n,2))
    def absref(self,n):
        p=self.here();self.l(0);self.fixups.append((p,n,4))
    def movea(self,reg,addr):self.w(0x207C+(reg<<9));self.l(addr)
    def movea_ref(self,reg,n):self.w(0x207C+(reg<<9));self.absref(n)
    def movew_imm_d(self,reg,value):self.w(0x303C+(reg<<9));self.w(value)
    def movew_imm_ai(self,reg,value):self.w(0x30BC+(reg<<9));self.w(value)
    def movel_imm_ai(self,reg,value):self.w(0x20BC+(reg<<9));self.l(value)
    def moveb_imm_ai(self,reg,value):self.w(0x10BC+(reg<<9));self.w(value)
    def moveb_d_ai(self,dr,ar):self.w(0x1080+(ar<<9)+dr)
    def moveb_d_abs(self,dr,addr):self.w(0x13C0+dr);self.l(addr)
    def moveb_abs_d(self,addr,dr):self.w(0x1039+(dr<<9));self.l(addr)
    def movew_d_d(self,src,dest):self.w(0x3000+(dest<<9)+src)
    def addiw(self,reg,imm):self.w(0x0640+reg);self.w(imm)
    def movew_d_ai(self,dr,ar):self.w(0x3080+(ar<<9)+dr)
    def movew_a_post_ai(self,source,dest):self.w(0x3000+(dest<<9)+(2<<6)+(3<<3)+source)
    def moveb_ai_d(self,ar,dr):self.w(0x1000+(dr<<9)+(2<<3)+ar)
    def movew_ai_d(self,ar,dr):self.w(0x3000+(dr<<9)+(2<<3)+ar)
    def addq(self,reg,n=1):self.w(0x5040+(n<<9)+reg)
    def subq(self,reg,n=1):self.w(0x5140+(n<<9)+reg)
    def andiw(self,reg,imm):self.w(0x0240+reg);self.w(imm)
    def andib(self,reg,imm):self.w(0x0200+reg);self.w(imm)
    def moveq(self,reg,v): self.w(0x7000+(reg<<9)+(v & 255))
    def dbra(self,reg,label):self.branch(0x51C8+reg,label)
    def bsr(self,label):self.branch(0x6100,label)
    def bra(self,label):self.branch(0x6000,label)
    def beq(self,label):self.branch(0x6700,label)
    def bpl(self,label):self.branch(0x6A00,label)
    def bne(self,label):self.branch(0x6600,label)
    def tstb(self,reg):self.w(0x4A00+reg)
    def tstw(self,reg):self.w(0x4A40+reg)
    def cmpiw(self,reg,imm):self.w(0x0C40+reg);self.w(imm)
    def eorib(self,reg,imm):self.w(0x0A00+reg);self.w(imm)
    def lslw(self,reg,count):self.w(0xE148+(count<<9)+reg)
    def orb(self,src,dst):self.w(0x8000+(dst<<9)+src)
    def eorb(self,src,dst):self.w(0xB100+(src<<9)+dst)
    def andb(self,src,dst):self.w(0xC000+(dst<<9)+src)
    def addw(self,src,dst):self.w(0xD040+(dst<<9)+src)
    def rts(self):self.w(0x4E75)
    def append(self,n,blob):
        if len(self.data)%2:self.data+=b'\0'
        self.label(n);self.data+=blob
    def final(self):
        for pos,n,kind in self.fixups:
            target=self.labels[n]
            if kind==2:
                disp=target-pos
                if not -32768 <= disp <= 32767:raise ValueError(f'branch out of range {n} {disp}')
                self.data[pos:pos+2]=struct.pack('>h',disp)
            else:self.data[pos:pos+4]=struct.pack('>I',target)
        return self.data

# Procedural original graphics. These never alter the user's portrait or logo.
PHASES=96
FX_TILE_COUNT=256
FX_BASE=pattern_count+2

def genesis_colour(red,green,blue):
    return ((round(red*7)&7)<<1)|((round(green*7)&7)<<5)|((round(blue*7)&7)<<9)

def fx_patterns():
    # 16 orientations x 16 phases, using coherent tile-local diagonal ribbons.
    out=bytearray()
    for angle in range(16):
        theta=angle*math.tau/16
        dx,dy=math.cos(theta),math.sin(theta)
        for phase in range(16):
            pixels=[]
            for y in range(8):
                for x in range(8):
                    u=(x-3.5)*dx+(y-3.5)*dy
                    # Intentional 0..15 phase bands, with a thin bright accent.
                    position=(phase*0.95+u*1.28) % 15
                    colour=1+(int(position)%15)
                    pixels.append(colour)
            for i in range(0,64,2):out.append(pixels[i]<<4|pixels[i+1])
    assert len(out)==FX_TILE_COUNT*32
    return bytes(out)

FX_PATTERNS=fx_patterns()
assert (FX_BASE+FX_TILE_COUNT)*32 < 0xC000, 'Tile patterns overlap Plane A at $C000'

def fx_map(kind):
    words=[]
    for y in range(32):
        for x in range(64):
            dx,dy=(x-19.5)/1.05,(y-13.5)/1.05
            radius=math.hypot(dx,dy)
            theta=math.atan2(dy,dx)
            if kind=='vortex':
                angle=int((theta/math.tau+0.5)*16)&15
                phase=int(radius*2.8-theta*3.2)&15
                bank=(int(radius//5)+int((theta+math.pi)*2))&3
            else:
                displacement=math.sin(x/6.0+y/4.0)
                angle=(int(4+3.4*math.sin((x+y)*0.18))+int(y/6))&15
                phase=int(x*0.58+y*2.3+displacement*4)&15
                bank=(y//7+int(x//13))&3
            index=FX_BASE+angle*16+phase
            words.append((bank<<13)|index)
    assert len(words)==2048
    return words

VORTEX_MAP=fx_map('vortex')
AURORA_MAP=fx_map('aurora')

# Controller selector: redraw ONLY the left-side text panel and lower instruction
# strip at native tile resolution. The first panel column clears the static
# cyan arrow in the approved v0.1 title, leaving a single moving SAT cursor.
# Portrait/logo source tiles remain untouched.
# Uses the approved title's existing bank 1: black (0), white (4), electric blue (8).
PANEL_X0,PANEL_X1=8,144
PANEL_Y0,PANEL_Y1=64,168
CHOICES=('CHROMATIC VORTEX','NEON AURORA','SPRITE STORM','CHROMA REACTOR','PSG SOUND')
LABEL_YS=(69,81,93,105,117)
if PLAYBACK_PREVIEW:
    CHOICES+=('FM MUSIC LOOP',)
    LABEL_YS+=(129,)
if BLAST:
    CHOICES+=('AFTERBURN',)
    LABEL_YS+=(141,)
if NEON:
    import neon
    CHOICES=('SPIRAL TUNNEL','MIDNIGHT CAT','SPRITE STORM','PRISM REACTOR')+CHOICES[4:]
CHOICES+=('SAKURA06.MID',)
LABEL_YS=tuple(70+10*i for i in range(8))
BASE_TITLE_CELLS=[int.from_bytes(TILEMAP[i:i+2],'big') for i in range(0,len(TILEMAP),2)]
selector_pixels={}
def label_pixels(text,x,y,colour=4):
    for ch in text:
        for dy,row in enumerate(FONT[ch]):
            for dx,bit in enumerate(row):
                if bit=='1':selector_pixels[(x+dx,y+dy)]=colour
        x+=6

def draw_menu_frame():
    # Two chrome lines sit inside the tile window that masks the old menu.
    for inset, colour in ((0,15),(2,14)):
        left,right=PANEL_X0+inset,PANEL_X1-1-inset
        top,bottom=PANEL_Y0+inset,PANEL_Y1-1-inset
        for x in range(left,right+1):
            selector_pixels[x,top]=selector_pixels[x,bottom]=colour
        for y in range(top+1,bottom):
            selector_pixels[left,y]=selector_pixels[right,y]=colour

if FRAMED_MENU:
    draw_menu_frame()
    for x in range(18,PANEL_X1-10):
        selector_pixels[x,151 if BLAST else 140]=14
for i,(name,y) in enumerate(zip(CHOICES,LABEL_YS),1):
    text=f'{i:02d} {name}'
    assert 20+6*len(text)<=PANEL_X1
    if POLISHED:
        label_pixels(text[:2],21,y,2)
        label_pixels(name,39,y)
    else:
        label_pixels(text,20,y)
if BLAST:
    label_pixels('DPAD:MOVE',17,155,2)
    label_pixels('ABC:RUN',93,155)
    label_pixels('ABC: TAKE CONTROL' if INTERACTIVE else 'IDLE: AUTO LOOP',110 if INTERACTIVE else 116,196)
    label_pixels('START: RETURN',122,205,2)
elif POLISHED:
    label_pixels('ARROWS',20,145,2)
    label_pixels('SELECT',97,145)
    label_pixels('A/B/C/START',20,156,2)
    label_pixels('RUN',115,156)
    label_pixels('ABC: TAKE CONTROL' if INTERACTIVE else 'IDLE: AUTO LOOP',110 if INTERACTIVE else 116,196)
    label_pixels('START: RETURN',122,205,2)
else:
    label_pixels('ARROWS: SELECT',20,145 if FRAMED_MENU else 139,8)
    label_pixels('A/B/C/START: RUN',20,156 if FRAMED_MENU else 152,4)
    label_pixels('IDLE: AUTO LOOP',100,196,4)
    label_pixels('START: RETURN',100,205,4)

# Each UI tile is newly generated only inside approved text regions. The untouched
# viewport elsewhere retains its original pattern IDs, palette bank and flips.
FOOTER_X0,FOOTER_Y0,FOOTER_X1,FOOTER_Y1=88,192,256,216
UI_BLOCKS=((PANEL_X0,PANEL_Y0,PANEL_X1,PANEL_Y1),
           (FOOTER_X0,FOOTER_Y0,FOOTER_X1,FOOTER_Y1))
# Continue the adjacent palette-1 rails across the old text cutout.
footer_rails = {(x,y):colour for y,colour in ((192,15),(213,6),(215,15))
                for x in range(FOOTER_X0,FOOTER_X1)} if FRAMED_MENU or PLAYBACK_MODE=='0.3.9b' else {}
assert not selector_pixels.keys() & footer_rails.keys()
selector_pixels.update(footer_rails)
if POLISHED:
    # Blank the lone stray pixel after CART in the otherwise empty subtitle tile.
    UI_BLOCKS+=((176,56,184,64),)
extra_patterns=[];new_tile_ids={}
def get_ui_tile(tx,ty):
    pixels=[]
    for py in range(8):
        for px in range(8):
            pixels.append(selector_pixels.get((tx*8+px,ty*8+py),0))
    pat=bytes(((pixels[i]<<4)|pixels[i+1]) for i in range(0,64,2))
    if pat not in new_tile_ids:
        new_tile_ids[pat]=FX_BASE+FX_TILE_COUNT+len(extra_patterns)
        extra_patterns.append(pat)
    # High-priority lettering lets the low-priority selection strip slide behind it.
    priority=0x8000 if POLISHED and PANEL_Y0<=ty*8<PANEL_Y1 else 0
    return priority|(1<<13)|new_tile_ids[pat]

title_cells=BASE_TITLE_CELLS[:]
for ty in range(28):
    for tx in range(40):
        if any(x0<=tx*8<x1 and y0<=ty*8<y1 for x0,y0,x1,y1 in UI_BLOCKS):
            title_cells[ty*40+tx]=get_ui_tile(tx,ty)
if PLAYBACK_PREVIEW:
    music_title_cells=title_cells[:]
    selector_pixels.clear()
    if FRAMED_MENU:
        draw_menu_frame()
    if POLISHED:
        label_pixels('FM MUSIC LOOP',37,77,2)
        # Decorative equaliser, independent of sound register activity.
        for i,height in enumerate((2,4,3,6,8,5,3,4,7,9,6,4,2,5,3)):
            for j in range(height):
                for x in range(25+i*7,30+i*7):
                    for y in range(125-j*4,128-j*4):
                        selector_pixels[x,y]=2 if j==height-1 else 8 if j>=3 else 14
        if JUKEBOX:
            label_pixels('LEFT/RIGHT: TRACK',25,149)
        else:
            label_pixels('YM2612',58,141)
    else:
        label_pixels('FM MUSIC LOOP',20,69,8)
        label_pixels('START: RETURN',20,85)
    for ty in range(PANEL_Y0//8,PANEL_Y1//8):
        for tx in range(PANEL_X0//8,PANEL_X1//8):
            music_title_cells[ty*40+tx]=get_ui_tile(tx,ty)
    if POLISHED:
        label_pixels('START: RETURN',122,200,2)
    selector_pixels.update(footer_rails)
    for ty in range(FOOTER_Y0//8,FOOTER_Y1//8):
        for tx in range(FOOTER_X0//8,FOOTER_X1//8):
            music_title_cells[ty*40+tx]=get_ui_tile(tx,ty)
    if JUKEBOX:
        def track_panel(title, x):
            cells=music_title_cells[:]
            saved=selector_pixels.copy()
            label_pixels(title,x,136,2)
            for tx in range(2,17):
                cells[17*40+tx]=get_ui_tile(tx,17)
            selector_pixels.clear()
            selector_pixels.update(saved)
            return cells
        night_cells=track_panel('NIGHT DRIVE',43)
        music_title_cells=track_panel('BRASS TRANSIT',37)
# Original 8x8 cursor for earlier builds.
# Do not let the approved static cyan arrow survive underneath it.
arrow_rows=('10000000','11000000','11100000','11110000',
            '11100000','11000000','10000000','00000000')
# Explicit nibble encoding from boolean pixels, rather than binary bit-pairs.
arrow=bytes((6 if row[x]=='1' else 0)<<4 | (6 if row[x+1]=='1' else 0)
            for row in arrow_rows for x in range(0,8,2))
ARROW_ID=FX_BASE+FX_TILE_COUNT+len(extra_patterns)
if POLISHED:
    # Four 32x16 sprites in column-major tile order. Transparent padding
    # keeps the 11-pixel highlight clear of adjacent menu rows.
    for x in range(0,128,8):
        for y in (0,8):
            tile=[]
            for py in range(y,y+8):
                for px in range(x,x+8):
                    colour=0
                    if py<11:
                        colour=6 if px<2 or px>=126 else 3
                        if 3<=px<=6-abs(py-5):
                            colour=13
                    tile.append(colour)
            extra_patterns.append(bytes((a<<4)|b for a,b in zip(tile[::2],tile[1::2])))
else:
    extra_patterns.append(arrow)
UI_PATTERNS=b''.join(extra_patterns)
assert (ARROW_ID+1)*32 < 0xC000,'UI graphic patterns overlap Plane A'
assert all(title_cells[i]==BASE_TITLE_CELLS[i] for i in range(40*28)
           if not any(x0<=(i%40)*8<x1 and y0<=(i//40)*8<y1 for x0,y0,x1,y1 in UI_BLOCKS))


def fx_palette(kind, frame):
    entries=[]
    for bank in range(4):
        entries.append(0)
        for shade in range(1,16):
            rad=frame*math.tau/PHASES
            if kind=='vortex':
                hue=(bank/4 + (shade/15)*0.18 +0.10*math.sin(rad))%1
                sat=0.84
                value=(0.20+0.78*shade/15)*(0.93+0.07*math.sin(shade*0.56+rad))
            else:
                hue=(0.52+bank*0.10 + (shade/15)*0.08 +0.06*math.sin(rad))%1
                sat=0.69
                value=(0.18+0.78*shade/15)*(0.94+0.06*math.sin(shade*.7-rad))
            entries.append(genesis_colour(*colorsys.hsv_to_rgb(hue,sat,min(1.0,max(0.0,value)))))
    assert len(entries)==64 and all(0 <= c <= 0xEEE and c&0x111==0 for c in entries)
    return b''.join(struct.pack('>H',x) for x in entries)

def fx_scroll(kind,frame):
    values=[]
    for row in range(30):
        rad=frame*math.tau/PHASES
        if kind=='vortex':
            scroll=round(15*math.sin(row*.34+rad)+7*math.sin(row*.87-rad*2.0))
        else:
            scroll=round(10*math.sin(row*.19-rad)+11*math.sin(row*.49+rad*1.0))
        values.append(scroll&0x3FF) # Signed scroll (10-bit effective VDP offset)
    return b''.join(struct.pack('>H',x) for x in values)

FX_PALETTES={name:b''.join(fx_palette(name,frame) for frame in range(PHASES)) for name in ('vortex','aurora')}
FX_SCROLLS={name:b''.join(fx_scroll(name,frame) for frame in range(PHASES)) for name in ('vortex','aurora')}
assert all(len(x)==PHASES*128 for x in FX_PALETTES.values())
assert all(len(x)==PHASES*60 for x in FX_SCROLLS.values())

# Original v0.3.4 choreography builds on the v0.3.2 hardware effects. These are 68000-owned VDP sprites and
# complete CRAM cycles, not simulated browser overlays or staged corruption.
SPRITE_COUNT=neon.BALLS if NEON else 20
SPRITE_VARIANTS=4
SPRITE_PHASES=768 if MORPH else 192 if NEON else 96
SPRITE_TILE_COUNT=SPRITE_VARIANTS*4 # 16x16 hardware sprites require four tiles each

def make_sprite_patterns():
    result=bytearray()
    # Mega Drive sprite tile order is column-major (top then bottom).
    for kind in range(SPRITE_VARIANTS):
        canvas=[]
        for y in range(16):
            row=[]
            for x in range(16):
                dx=x-7.5;dy=y-7.5;dist=math.hypot(dx,dy)
                if kind==0: # glass jewel
                    v=0 if dist>7.3 else (15 if dist<2.8 else 10 if dist<5.4 else 5)
                    if dx<-2 and dy<-2 and dist<6:v=15
                elif kind==1: # piercing four-point star
                    tip=max(abs(dx),abs(dy)); width=min(abs(dx),abs(dy))
                    v=0 if not (tip<7.4 and width<max(0.6,3.5-tip*0.44)) else (15 if tip<2.5 else 11 if tip<5 else 6)
                elif kind==2: # pulsing torus
                    v=0 if dist>7.2 or dist<2.8 else (15 if 4.5<=dist<=5.7 else 8)
                else: # faceted diamond
                    k=abs(dx)+abs(dy)
                    v=0 if k>10.4 else (15 if k<3 else 11 if k<6.6 else 5)
                row.append(v)
            canvas.append(row)
        for tx in (0,8):
            for ty in (0,8):
                for y in range(ty,ty+8):
                    for x in range(tx,tx+8,2):
                        result.append((canvas[y][x]<<4)|canvas[y][x+1])
    assert len(result)==SPRITE_TILE_COUNT*32
    return bytes(result)

def sprite_palette(frame):
    entries=[]
    phase=frame*math.tau/SPRITE_PHASES
    for bank in range(4):
        entries.append(0)
        for shade in range(1,16):
            if bank < 2: # lower-energy blue-violet backdrop, no sudden flashes
                hue=(0.56+0.10*bank+0.02*math.sin(phase))%1
                val=(0.06+0.43*shade/15)
                sat=0.68
            else: # warm and cyan foreground jewels in independent banks
                hue=(0.08 if bank==2 else 0.50)+0.04*math.sin(phase+(bank-2)*2)
                val=min(1,0.12+0.86*shade/15)*(0.93+0.07*math.cos(phase))
                sat=0.84
            entries.append(genesis_colour(*colorsys.hsv_to_rgb(hue,sat,val)))
    return struct.pack('>64H',*entries)

def colour_palette(frame):
    # Four contrasting prismatic palette banks pulse independently. Fully periodic.
    phase=frame*math.tau/PHASES
    entries=[]
    for bank in range(4):
        entries.append(0)
        for shade in range(1,16):
            hue=(0.56+bank*0.25+0.095*math.sin(phase+bank*1.6)+0.02*shade/15)%1
            strength=0.78+0.22*(0.5+0.5*math.cos(phase*2+bank*1.1))
            val=min(1,(0.10+0.90*shade/15)*strength)
            entries.append(genesis_colour(*colorsys.hsv_to_rgb(hue,0.90,val)))
    return struct.pack('>64H',*entries)

def colour_scroll(frame):
    # Two interacting raster waves: a large pulse and fine interference.
    angle=frame*math.tau/PHASES
    swing=8+12*math.sin(angle/2)**2
    words=[]
    for row in range(30):
        offset=round(swing*math.sin(row*0.31+angle*2)
                     +8*math.sin(row*0.74-angle*3))
        words.append(offset & 0x3FF)
    return struct.pack('>30H',*words)

# v0.3.5 interactive VDP bending. Three authored, bounded hardware states
# adjust one 16-colour CRAM bank and the first 12 HScroll cell entries.
# No fake framebuffer shader, random RAM corruption or extra graphics tiles.
BEND_LEVELS=3
BEND_SCROLL_ROWS=12

def bend_palette(level):
    assert 1 <= level <= BEND_LEVELS
    hues=(0.57,0.89,0.26)
    entries=[0]
    for shade in range(1,16):
        hue=(hues[level-1]+0.01*shade/15)%1
        saturation=(0.68,0.91,1.0)[level-1]
        val=min(1,(0.17+0.83*shade/15)*(0.90+0.03*level))
        entries.append(genesis_colour(*colorsys.hsv_to_rgb(hue,saturation,val)))
    return struct.pack('>16H',*entries)

def bend_scroll(level):
    assert 1 <= level <= BEND_LEVELS
    rows=[]
    for row in range(BEND_SCROLL_ROWS):
        offset=round((9+level*7)*math.sin(row*1.17+level*1.3)
                     +level*3*((row%3)-1))
        assert -48 <= offset <= 48
        rows.append(offset & 0x3FF)
    return struct.pack('>'+str(BEND_SCROLL_ROWS)+'H',*rows)

BEND_PALETTES={level:bend_palette(level) for level in range(1,BEND_LEVELS+1)}
BEND_SCROLLS={level:bend_scroll(level) for level in range(1,BEND_LEVELS+1)}
assert all(len(table)==32 for table in BEND_PALETTES.values())
assert all(len(table)==BEND_SCROLL_ROWS*2 for table in BEND_SCROLLS.values())
assert len(set(BEND_PALETTES.values()))==BEND_LEVELS
assert len(set(BEND_SCROLLS.values()))==BEND_LEVELS
SPRITE_PATTERNS=make_sprite_patterns()
SPRITE_PALETTES=b''.join(sprite_palette(frame) for frame in range(SPRITE_PHASES))
COLOUR_PALETTES=b''.join(colour_palette(frame) for frame in range(PHASES))
COLOUR_SCROLLS=b''.join(colour_scroll(frame) for frame in range(PHASES))

# Exact 64-column plane layout. Index 892 is reserved as a completely transparent tile.
blank_id=pattern_count
assert len(PATTERNS)+64+len(FX_PATTERNS) < 0xC000

def full_map(viewport, fill_edges=False):
    rows=[]
    for y in range(32):
        for x in range(64):
            if y < 28 and (x < 40 or fill_edges):rows.append(viewport[y*40+(x%40)])
            else:rows.append(blank_id)
    return b''.join(struct.pack('>H',v) for v in rows)

# Do not scatter title/portrait glyphs through the effects! Scene maps only
# reference ORIGINAL procedural FX tiles; no approved portrait/logo tiles are used.
# These maps are independent of any circuit bending, which remains user-controlled.
tile_cells=[];colour_cells=[];sprite_cells=[];audio_cells=[]
for y in range(28):
    for x in range(40):
        # Alternating interlocking ribbons with warm/cool regions.
        a=((x//4)+2*(y//4)) & 15
        phase=(3*x+2*y+(x//3)) & 15
        tile_cells.append((((x//10)+(y//7))%4<<13)|(FX_BASE+a*16+phase))
        # Large, legible colour regions reveal deliberate palette mutations.
        # Reactor sectors and concentric rings, rather than arbitrary checker noise.
        dx=x-19.5;dy=(y-13.5)*1.35
        radius=math.hypot(dx,dy)
        sector=int((math.atan2(dy,dx)+math.pi)*8/math.pi)&15
        ring=int(radius//5)
        bank=(ring+sector//4)%4
        pattern=FX_BASE+((sector+2*ring)&15)*16+((int(radius*1.6)+(x-y)//5)&15)
        colour_cells.append((bank<<13)|pattern)
        # Calm stage backdrop, with a moving 1x1 hardware sprite on top.
        # Reserve vivid CRAM banks 2/3 for the moving hardware sprites.
        sprite_cells.append(((((y//8)+(x//12))%2)<<13)|(FX_BASE+((y//3)&15)*16+((x//4)&15)))
        # A muted oscilloscope-style diagonal backdrop for the PSG stage.
        audio_cells.append(((((x//12)+(y//8))%4)<<13)|(FX_BASE+((x+2*y)//5%16)*16+((x+y*3)&15)))

# The ROM must actually upload every tile referenced by the maps AND cursor.
# The previous version included those pixels in its ROM but uploaded only the
# old title patterns, leaving all selector and FX tile IDs uninitialised in VRAM.
SPRITE_TILE_BASE=FX_BASE+FX_TILE_COUNT+len(extra_patterns)
ALL_PATTERNS=PATTERNS+b'\0'*32+b'\x00\x0F'*16+FX_PATTERNS+UI_PATTERNS+SPRITE_PATTERNS
assert len(ALL_PATTERNS)==(SPRITE_TILE_BASE+SPRITE_TILE_COUNT)*32
assert len(ALL_PATTERNS)<=0xC000

assert all((word&0x7FF)>=FX_BASE for scene in (tile_cells,colour_cells,sprite_cells,audio_cells) for word in scene)
if SCOPE:
    import psg_scope
    if INTERACTIVE:
        import psg_lab
        scope_tiles,audio_cells,scope_palette,scope_frames,lab_labels,lab_fields=psg_lab.assets(FONT)
    else:
        scope_tiles,audio_cells,scope_palette,scope_frames=psg_scope.assets(FONT)
    assert len(scope_tiles)<=blank_id*32 and len(scope_frames)==(41 if INTERACTIVE else 32)*256
if NEON:
    art={name:neon.backdrop(name,blank_id,pulse=MORPH and not (INTERACTIVE and name=="vortex")) for name in neon.SCENES}
    for tiles,cells in art.values():
        assert all((word&0x7ff)==blank_id or (word&0x7ff)*32<len(tiles) for word in cells)
    VORTEX_MAP=art['vortex'][1]
    AURORA_MAP=art['aurora'][1]
    def viewport(name):
        return [art[name][1][y*64+x] for y in range(28) for x in range(40)]
    sprite_cells=viewport('sprites')
    colour_cells=viewport('colour')
    def cycle(name):
        return b''.join(neon.palette(name,i,pulse=MORPH and not (INTERACTIVE and name=="vortex")) for i in range(PHASES))
    for name in ('vortex','aurora'):
        FX_PALETTES[name]=cycle(name)
        FX_SCROLLS[name]=bytes(PHASES*60)
    FX_PALETTES['aurora']*=2
    COLOUR_PALETTES=cycle('colour')
    COLOUR_SCROLLS=bytes(PHASES*60)
    SPRITE_PALETTES=cycle('sprites')*(SPRITE_PHASES//PHASES)

def sprite_sat(frame):
    if NEON: return neon.swarm(frame,SPRITE_TILE_BASE,SPRITE_PHASES,pulse=MORPH)
    records=[]
    theta=frame*math.tau/SPRITE_PHASES
    phase=frame*4/SPRITE_PHASES
    stage=int(phase)
    fraction=phase-stage
    eased=fraction*fraction*(3-2*fraction)
    for i in range(SPRITE_COUNT):
        ring,slot=divmod(i,10)
        # Four distinct, cyclic formations: opposing orbits, twin columns,
        # radial starburst and an undulating ribbon. Smooth blends at the cuts.
        t=slot*math.tau/10+theta*(2 if ring==0 else -2)+ring*0.16
        orbit=(152+(77 if ring==0 else 129)*math.cos(t),
               104+(54 if ring==0 else 79)*math.sin(t))
        columns=(80+ring*144+20*math.sin(theta*3+slot*0.6+ring),
                 24+slot*18+5*math.sin(theta*2+ring))
        spoke=i*math.tau/SPRITE_COUNT+theta*2
        radius=80+33*math.sin(theta*3+i*0.15)**2
        burst=(152+radius*math.cos(spoke),104+radius*0.73*math.sin(spoke))
        ribbon=(25+i*14,104+62*math.sin(i*0.52+theta*3))
        forms=(orbit,columns,burst,ribbon)
        ax,ay=forms[stage];bx,by=forms[(stage+1)%4]
        px=round(ax+(bx-ax)*eased)
        py=round(ay+(by-ay)*eased)
        assert 0<=px<=304 and 0<=py<=208
        size_link=0x0500|(i+1 if i<SPRITE_COUNT-1 else 0)
        attr=0x8000|((2+i%2)<<13)|(SPRITE_TILE_BASE+(i%SPRITE_VARIANTS)*4)
        records.extend((128+py,size_link,attr,128+px))
    assert len(records)==SPRITE_COUNT*4
    return struct.pack('>'+str(len(records))+'H',*records)

SPRITE_SAT_FRAMES=b''.join(sprite_sat(frame) for frame in range(SPRITE_PHASES))
assert len(SPRITE_SAT_FRAMES)==SPRITE_PHASES*SPRITE_COUNT*8
assert len(ALL_PATTERNS)<0xC000, 'Tile upload must not overlap Plane A'


# This score is deliberately written as a song. The earlier experiments
# generated similar short melodies for each visual scene, creating an
# unmusical loop. This arrangement specifies real notes, rests, sustained
# notes, harmonic rhythm and countermelodies by hand.
#
# 150 BPM, 4/4, eighth-note tracker grid = 5 hardware events per second.
# The picture scenes do not determine the harmony. The musical form runs
# continuously under all six VDP scenes, including their fractional bars.
SHOW_BPM=150
SHOW_EVENTS_PER_SECOND=5
SHOW_EVENT_BYTES=16
SHOW_SCENES=(('Captain Intro',20),('Chromatic Vortex',30),
 ('Neon Aurora',30),('Sprite Storm',35),
 ('Chroma Reactor',40),('Finale',25))
SHOW_STEPS=SHOW_EVENTS_PER_SECOND*sum(sec for _,sec in SHOW_SCENES)
assert SHOW_STEPS==900

# SN76489 noise channel: 0 is loudest, 15 is silent.
# Keep the owner's approved quieter balance and per-VBlank decay.
PSG_DRUMS=(('kick',0xE4,8),('snare',0xE7,9),
           ('hat',0xE5,12),('fill',0xE7,8))
assert all(7<=atten<15 for _,_,atten in PSG_DRUMS)
# YM2612 register offsets 0,4,8,12 refer to S1,S3,S2,S4.
# Our instrument definitions are written in logical S1,S2,S3,S4 order,
# so S2's carrier settings MUST be written to offset 8, not offset 4.
YM_OPERATOR_OFFSETS=(0,8,4,12)

# These ten sections constitute one original 112.5-bar song, not six
# procedurally transposed jingles. The closing half-bar is a held cadence.
# Section tuple: (name, number of eighth-note events, harmony per bar).
SHOW_FORM=(
 ('count_in',32, ('A','A','D','E')),
 ('statement',64,('A','D','E','A','F#m','D','E','E')),
 ('verse_one',128,('A','E','F#m','D','A','E','D','E')),
 ('prechorus',64,('Bm','D','E','E','Bm','D','E','E')),
 ('chorus_one',128,('A','E','F#m','D','A','E','D','E')),
 ('verse_two',128,('A','E','F#m','D','A','E','Bm','E')),
 ('chorus_two',128,('A','E','F#m','D','A','E','D','E')),
 ('breakdown',96,('F#m','D','A','E','F#m','D','Bm','E',
                  'F#m','D','Bm','E')),
 ('last_chorus',96,('A','E','F#m','D','A','E','D','E',
                   'F#m','D','E','E')),
 ('ending',36,('A','E','D','A','A')),
)
assert sum(section[1] for section in SHOW_FORM)==SHOW_STEPS

# Each line is an explicitly written 4/4 bar, eight eighth-note slots.
# '-' is an intentional rest and '=' holds a currently sounding note.
# Notation is concert pitch; melody is never transposed automatically by
# the demo visuals. A4 = 440 Hz. Melodies are original.
BRASS_LEAD={
 'count_in':(
  'A4 = C#5 E5 = F#5 E5 -',
  'E5 = - B4 C#5 E5 = -',
  '- - - - A4 = C#5 =',
  'E5 = D5 C#5 = B4 A4 =',
 ),
 'statement':(
  'E5 = - C#5 = E5 F#5 -',
  'A5 = F#5 E5 = - D5 E5',
  'G#5 = E5 - B4 = C#5 -',
  'E5 = - C#5 B4 A4 = -',
  'C#5 = A4 C#5 E5 = F#5 -',
  'F#5 = E5 D5 = - A4 B4',
  'B4 = G#4 B4 C#5 D5 E5 -',
  'E5 = D5 B4 A4 = - -',
 ),
 'verse_one':(
  '- - A4 C#5 = - B4 -',
  '- E5 = - B4 C#5 - -',
  '- C#5 E5 = - A4 - -',
  '- A4 = - F#4 A4 B4 -',
  '- E5 = C#5 - B4 - -',
  '- B4 C#5 = - G#4 - -',
  '- D5 = B4 - A4 - -',
  'G#4 B4 = - E5 = - -',
 ),
 'prechorus':(
  'B4 = D5 = F#5 = - -',
  'A4 C#5 D5 = F#5 = - -',
  'B4 D5 E5 = G#5 = - -',
  'G#5 = F#5 E5 = - - -',
  'F#5 = D5 - B4 = D5 -',
  'F#5 = A5 F#5 E5 = - -',
  'G#5 = B5 G#5 F#5 = E5 -',
  'B4 D5 E5 = - - - -',
 ),
 'chorus_one':(
  'E5 = - C#5 = E5 F#5 -',
  'G#5 = F#5 E5 = - B4 C#5',
  'C#5 = E5 F#5 = A5 G#5 E5',
  'F#5 = E5 D5 = C#5 B4 -',
  'E5 E5 = C#5 E5 = F#5 -',
  'G#5 = - B4 C#5 = E5 -',
  'F#5 = A5 F#5 E5 = D5 -',
  'B4 C#5 D5 = - B4 A4 =',
 ),
 'verse_two':(
  '- - E5 = C#5 - B4 -',
  '- G#4 B4 = - C#5 - -',
  '- C#5 = A4 - E5 - -',
  'A4 = - F#4 A4 = - -',
  '- C#5 E5 = - C#5 - -',
  '- B4 = G#4 B4 C#5 - -',
  '- F#5 = D5 B4 A4 - -',
  'B4 D5 = - E5 = - -',
 ),
 'chorus_two':(
  'E5 = C#5 - E5 F#5 = -',
  'G#5 F#5 E5 = - B4 C#5 -',
  'C#5 = E5 F#5 A5 = G#5 E5',
  'F#5 E5 D5 = - C#5 B4 -',
  'E5 = E5 C#5 E5 F#5 = -',
  'G#5 = - B4 C#5 E5 = -',
  'A5 G#5 F#5 = E5 D5 = -',
  'B4 C#5 D5 E5 = B4 A4 =',
 ),
 'breakdown':(
  '- - - - - - - -',
  '- - - - - - - -',
  '- - A4 = - - - -',
  '- - B4 = - - - -',
  'C#5 = - - E5 = - -',
  'D5 = - F#5 = - - -',
  'B4 = D5 = F#5 = - -',
  'E5 = - - B4 C#5 D5 -',
  'C#5 E5 F#5 = - E5 - -',
  'F#5 = A5 = - F#5 E5 -',
  'G#5 = F#5 E5 = D5 - -',
  'B4 D5 E5 = G#5 = - -',
 ),
 'last_chorus':(
  'E5 = - C#5 = E5 F#5 -',
  'G#5 F#5 E5 = B4 C#5 = -',
  'C#5 E5 F#5 = A5 = G#5 E5',
  'F#5 E5 D5 = C#5 B4 = -',
  'A5 = G#5 E5 = F#5 - -',
  'G#5 = E5 C#5 B4 = C#5 -',
  'F#5 A5 = F#5 E5 D5 = -',
  'B4 C#5 D5 E5 = B4 A4 =',
  'C#5 E5 F#5 = A5 = - -',
  'A5 = F#5 E5 D5 = - -',
  'G#5 = F#5 E5 D5 B4 = -',
  'E5 = - D5 C#5 = B4 -',
 ),
 'ending':(
  'E5 = C#5 E5 A5 = - -',
  'G#5 F#5 E5 = - B4 C#5 -',
  'F#5 E5 D5 C#5 B4 = A4 -',
  'A4 = E5 = A5 = - -',
  'A5 = = = - - - -',
 ),
}
BRASS_ANSWER={
 'count_in':(
  '- - - - - - - -',
  '- - - - - - - -',
  '- - - - - - A4 =',
  '- - B4 = - - - -',
 ),
 'statement':(
  '- - A4 = - - C#5 -',
  '- - D5 = - C#5 - -',
  '- - B4 = - - E5 =',
  '- - E5 - - - - -',
  '- - A4 = - - C#5 -',
  '- - D5 = - - A4 =',
  '- - B4 = - - E5 -',
  '- - - - - - A4 =',
 ),
 'verse_one':(
  '- - - - E4 A4 - -',
  '- - - - G#4 B4 = -',
  '- - - - A4 C#5 - -',
  '- - D5 = - - A4 -',
  '- - - - E4 A4 = -',
  '- - - - G#4 B4 - -',
  '- - - - F#4 A4 = -',
  '- - - - B4 = E5 -',
 ),
 'prechorus':(
  '- - - - - A4 B4 -',
  '- - - - - D5 = -',
  '- - - - - E5 = -',
  '- - - - - G#5 = -',
  '- - - - - F#5 = -',
  '- - - - - D5 E5 -',
  '- - - - - E5 = -',
  '- - - - B4 = - -',
 ),
 'chorus_one':(
  '- - A4 = - - C#5 -',
  '- - B4 = - - G#4 =',
  '- - A4 = - - C#5 -',
  '- - A4 = - F#4 = -',
  '- - C#5 = - - E5 -',
  '- - B4 = - - E5 =',
  '- - D5 = - - A4 =',
  '- - - - - - A4 =',
 ),
 'verse_two':(
  '- - - - A4 = - -',
  '- - - - G#4 B4 = -',
  '- - - - A4 C#5 - -',
  '- - D5 = - - A4 =',
  '- - - - E5 = - -',
  '- - - - B4 G#4 = -',
  '- - - - D5 = - -',
  '- - - - B4 = E5 -',
 ),
 'chorus_two':(
  '- - C#5 = - - E5 -',
  '- - B4 = - - G#4 =',
  '- - A4 = - C#5 = -',
  '- - A4 = - F#4 = -',
  '- - C#5 = - E5 = -',
  '- - B4 = - G#4 = -',
  '- - D5 = - - A4 =',
  '- - - - E5 = A4 -',
 ),
 'breakdown':(
  '- - - - - - - -',
  '- - - - - - - -',
  '- - - - - - - -',
  '- - - - - - - -',
  '- - - - - - - -',
  '- - - - - - - -',
  '- - - - - A4 = -',
  '- - - - - B4 = -',
  '- - - - - - C#5 -',
  '- - - - - - D5 -',
  '- - - - - - E5 -',
  '- - - - - - G#5 =',
 ),
 'last_chorus':(
  '- - A4 = - C#5 = -',
  '- - B4 = - - E5 =',
  '- - A4 = - C#5 = -',
  '- - A4 = - - F#4 =',
  '- - C#5 = - E5 = -',
  '- - B4 = - E5 = -',
  '- - D5 = - A4 = -',
  '- - E5 = - A4 = -',
  '- - A4 = - - C#5 =',
  '- - D5 = - - A4 =',
  '- - B4 = - - E5 =',
  '- - E5 = - - B4 =',
 ),
 'ending':(
  '- - A4 = - C#5 = -',
  '- - B4 = - - E5 =',
  '- - A4 = - - F#4 =',
  '- - C#5 = E5 = - -',
  'E5 = = = - - - -',
 ),
}
# Explicitly notated brief horn doublings. These are accompaniment lines,
# not a third automatic copy of the lead melody.
HORN_FILLS={
 'count_in':('--------','--------','--------','--------'),
 'statement':(
  '------E5-','----F#5---','------G#5-','--------',
  '------E5-','----F#5---','------G#5-','--------'),
 'verse_one':(
  '--------','-------B4','--------','------A4-',
  '--------','-------B4','------D5-','--------'),
 'prechorus':(
  '------D5-','------F#5-','------G#5-','------E5-',
  '------F#5-','------A5-','------B5-','------G#5-'),
 'chorus_one':(
  '--C#5----E5','--B4-----','--A4-----','---A4----',
  '--C#5----E5','--B4-----','--D5-----','------E5-'),
 'verse_two':(
  '--------','------B4-','--------','------A4-',
  '--------','------B4-','------D5-','--------'),
 'chorus_two':(
  '--C#5----E5','--B4-----','--A4-----','---A4----',
  '--C#5----E5','--B4-----','--D5-----','------E5-'),
 'breakdown':(
  '--------','--------','--------','--------',
  '--------','--------','------F#5-','------G#5-',
  '------A5-','------A5-','------B5-','------G#5-'),
 'last_chorus':(
  '--C#5----E5','--B4-----','--A4-----','---A4----',
  '--C#5----E5','--B4-----','--D5-----','------E5-',
  '--A4-----','--F#5-----','--G#5-----','------E5-'),
 'ending':('------E5-','------G#5-','------F#5-','------E5-','A5-------'),
}
# Rhythmic brass doubles are specified in compact no-space eighth strings.
# Distinguish that notation from the spaced melody parts above.
def parse_horn_fills(text):
    import re
    return re.findall(r'(?:(?:[A-G](?:#|b)?[0-8])|-)',text)
for name,lead_rows in BRASS_LEAD.items():
    assert len(lead_rows)==len(BRASS_ANSWER[name])==len(HORN_FILLS[name])
    assert all(len(row.split())==8 for row in lead_rows)
    assert all(len(row.split())==8 for row in BRASS_ANSWER[name])
    assert all(len(parse_horn_fills(row))==8 for row in HORN_FILLS[name]),name

# Chip patches each have operator tuples (MULT, TL, AR, D1R, D2R, SL/RR).
# Keep previously developed original six-instrument palette unchanged.
SHOW_PATCHES=(
 ('brass_lead',0x2C,(
    (1,43,0x1E,0x12,0x0A,0x84),
    (1,18,0x1F,0x06,0x04,0x46),
    (2,49,0x1F,0x15,0x0C,0x95),
    (1,16,0x1F,0x07,0x04,0x46))),
 ('brass_answer',0x25,(
    (2,48,0x1F,0x13,0x09,0x86),
    (1,27,0x1E,0x08,0x04,0x56),
    (2,39,0x1E,0x0C,0x06,0x75),
    (1,19,0x1F,0x08,0x05,0x56))),
 ('walking_bass',0x37,(
    (1,19,0x1F,0x0E,0x09,0x69),
    (1,29,0x1F,0x11,0x0B,0x79),
    (2,53,0x1D,0x17,0x0F,0xA8),
    (3,67,0x1D,0x19,0x0F,0xB9))),
 ('offbeat_skank',0x2C,(
    (2,36,0x1F,0x1C,0x10,0xF8),
    (1,28,0x1F,0x1B,0x14,0xF9),
    (3,44,0x1F,0x1B,0x11,0xF8),
    (1,25,0x1F,0x1A,0x13,0xF9))),
 ('organ_accents',0x37,(
    (1,30,0x1B,0x04,0x02,0x36),
    (2,41,0x19,0x04,0x02,0x36),
    (1,35,0x1B,0x03,0x02,0x35),
    (3,64,0x19,0x06,0x03,0x47))),
 ('horn_fills',0x2D,(
    (1,45,0x1F,0x14,0x0C,0x96),
    (2,31,0x1F,0x0C,0x07,0x67),
    (1,37,0x1F,0x0B,0x06,0x65),
    (1,20,0x1F,0x09,0x05,0x56))),
)
assert len(SHOW_PATCHES)==6

CHORDS={
 'A':  (45,4,7),
 'D':  (50,4,7),
 'E':  (52,4,7),
 'F#m':(42,3,7),
 'Bm': (47,3,7),
}
NOTES={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,
       'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,
       'A#':10,'Bb':10,'B':11}
SCORE_HOLD=(0xFF,0)
SCORE_REST=(0,0)
def show_note_number(spelling):
    import re
    m=re.fullmatch(r'([A-G](?:#|b)?)([0-8])',spelling)
    assert m is not None, spelling
    return (int(m.group(2))+1)*12+NOTES[m.group(1)]
def show_pitch(note,block=None):
    if block is None:
        # C4 (MIDI 60) uses block 4, C5 block 5 etc. Keeping FNUM
        # within the usual semitone table preserves tuning and headroom.
        block=max(0,min(7,note//12-1))
    hz=440*2**((note-69)/12)
    # OPN2 uses 21-BLOCK, not 20-BLOCK. The previous equation was
    # an octave too low for the given musical note.
    fnum=round(hz*2**(21-block)/(7670454/144))
    assert 0<fnum<2048,(note,block,fnum)
    return ((block<<3)|(fnum>>8), fnum&255)
def score_pitch(token):
    if token=='-':return SCORE_REST
    if token=='=':return SCORE_HOLD
    return show_pitch(show_note_number(token))
def chord_for_event(section,section_step):
    bar=section_step//8
    return section[2][bar%len(section[2])]
def render_written_line(section_name,section_bar,beat,part):
    source=BRASS_LEAD if part=='lead' else BRASS_ANSWER
    bars=source[section_name]
    return source[section_name][section_bar%len(bars)].split()[beat]
def render_written_fill(section_name,section_bar,beat):
    bars=HORN_FILLS[section_name]
    return parse_horn_fills(bars[section_bar%len(bars)])[beat]

def show_compose():
    song=[]
    timeline=[]
    for name,steps,chords in SHOW_FORM:
        assert steps>0 and steps%4==0 and len(chords)>=min(steps//8,8), name
        for local in range(steps):
            timeline.append((name,steps,local,chords))
    assert len(timeline)==SHOW_STEPS
    for step,(name,section_steps,local,chords) in enumerate(timeline):
        beat=local%8
        bar=local//8
        chord=chords[bar%len(chords)]
        root,third,fifth=CHORDS[chord]
        next_index=min(step+(8-beat),SHOW_STEPS-1)
        n_name,n_steps,n_local,n_chords=timeline[next_index]
        next_chord=n_chords[(n_local//8)%len(n_chords)]
        next_root=CHORDS[next_chord][0]
        # Two written horn parts. Hold markers mean no chip key-off;
        # actual rests release the voice. This enables real phrases.
        lead=score_pitch(render_written_line(name,bar,beat,'lead'))
        answer=score_pitch(render_written_line(name,bar,beat,'answer'))
        fill=score_pitch(render_written_fill(name,bar,beat))
        # Bass follows the harmony. Quarter-note pulses, held eighths,
        # and chromatic pickups to the next chord are played intentionally.
        if name=='breakdown' and bar<2:
            bass=score_pitch('-' if beat not in (0,4) else 'F#2')
        else:
            pickup=next_root-1 if next_root>=root else next_root+1
            bass_note=(root,root+fifth,root+12,root+third,pickup)
            bass_grid=(bass_note[0],None,bass_note[1],None,
                       bass_note[2],None,bass_note[3],bass_note[4])
            bass=SCORE_HOLD if bass_grid[beat] is None else show_pitch(bass_grid[beat])
        # Musical offbeats (the 'and' of each beat), not a melody on
        # the same channel as the rhythm guitar. Two FM voices suggest
        # a chord without PCM samples or any emulator mixing tricks.
        if beat%2==1 and not (name=='count_in' and bar<2) and not (
            name=='breakdown' and bar<2):
            skank=show_pitch(root+12+(third if beat in (1,5) else fifth))
        else:skank=SCORE_REST
        if name in ('chorus_one','chorus_two','last_chorus','statement'):
            organ_on=beat in (1,5)
        elif name in ('verse_one','verse_two','prechorus','ending'):
            organ_on=beat in (3,7)
        else:organ_on=beat==5 and bar>=2
        if name=='breakdown' and bar<4:organ_on=False
        organ=show_pitch(root+12+(fifth if beat in (1,5) else third)) if organ_on else SCORE_REST
        # Kick on 1/3, snare on 2/4, closed hi-hat between. The single
        # PSG noise channel cannot make simultaneous independent drums.
        if name=='count_in' and bar==0 and beat%2==1:
            drum=0
        elif name=='breakdown' and bar<2:
            drum=2 if beat in (2,6) else 0
        elif (name in ('prechorus','last_chorus','ending') and
              beat==7 and bar%4==3):
            drum=4
        else:drum=(1 if beat in (0,4) else
                   2 if beat in (2,6) else 3)
        accent=int(beat==0 or (name=='ending' and bar==4))
        row=bytes((*lead,*answer,*bass,*skank,*organ,*fill,drum,accent,0,0))
        assert len(row)==SHOW_EVENT_BYTES
        song.append(row)
    assert len(song)==SHOW_STEPS
    return b''.join(song)
if NIGHT_DRIVE:
    import night_drive
    SHOW_PATCHES=night_drive.PATCHES
    SHOW_MUSIC=night_drive.compose(score_pitch)
    SHOW_BPM,SHOW_EVENTS_PER_SECOND=120,8
    SHOW_STEPS=len(SHOW_MUSIC)//SHOW_EVENT_BYTES
    assert SHOW_STEPS==180*SHOW_EVENTS_PER_SECOND
    if JUKEBOX:
        import brass_transit
        BRASS_MUSIC=brass_transit.compose(score_pitch)
        assert len(BRASS_MUSIC)==len(SHOW_MUSIC)
        TRACK=0xFF0014  # Zero for Brass Transit, one for Night Drive.
        def if_night(label,reg=0):
            asm.movea(4,TRACK);asm.movew_ai_d(4,reg)
            asm.tstw(reg);asm.bne(label)
else:
    SHOW_MUSIC=show_compose()
if HOOK_PREVIEW:
    from hook_score import make_hook_preview
    SHOW_MUSIC=make_hook_preview(score_pitch,show_pitch,CHORDS)
    SHOW_STEPS=len(SHOW_MUSIC)//SHOW_EVENT_BYTES
    assert SHOW_STEPS==100 and len(SHOW_MUSIC)==1600
elif not NIGHT_DRIVE:
    assert SHOW_STEPS==900 and len(SHOW_MUSIC)==14400

asm=A68()
# Mega Drive vectors: stack and reset PC, all unused exception vectors stop safely.
for i in range(64):asm.data[i*4:i*4+4]=struct.pack('>I',0x200)
asm.data[0:4]=struct.pack('>I',0x00FFFF00)
asm.data[4:8]=struct.pack('>I',0x00000200)

# Helper instructions: e.g. MOVE.W #$2700,SR and MOVE.W #$xxxx,(A0).
asm.label('start');asm.w(0x46FC);asm.w(0x2700) # interrupts masked, polling-only implementation
asm.movea(0,0xC00004) # VDP control/status
asm.movea(1,0xC00000) # VDP data
asm.movea(3,0xA10003) # pad 1 data
asm.movea(4,0xA10009) # pad 1 direction
asm.movea(5,0xC00011) # PSG write
asm.moveb_imm_ai(4,0x40);asm.moveb_imm_ai(3,0x40)
asm.movea(2,0xA10001)
asm.moveb_ai_d(2,0);asm.andib(0,0x0F)
asm.beq('tmss_done')
asm.movea(2,0xA14000)
asm.movel_imm_ai(2,0x53454741)
asm.label('tmss_done')
# Request the Z80 bus, briefly reset the FM chip, then DEASSERT reset.
# The YM2612 shares the Z80 reset line: leaving $A11200 at zero mutes FM.
# Z80 remains stopped by BUSREQ while the 68000 performs YM writes.
asm.movea(4,0xA11100);asm.movew_imm_ai(4,0x0100)
asm.movea(4,0xA11200);asm.movew_imm_ai(4,0)
asm.movew_imm_ai(4,0x0100)
asm.bsr('setup_vdp')
asm.bsr('load_pattern')
asm.bsr('load_palettes')
asm.bsr('clear_plane_b')
asm.bsr('clear_sprites')
asm.bsr('clear_hscroll')
# Work RAM may contain arbitrary power-on data. Never start the tracker
# until the explicit show-start routine has programmed its channel state.
asm.movea(4,0xFF0006);asm.movew_imm_ai(4,0)
asm.movea(4,0xFF000A);asm.movew_imm_ai(4,0) # Uninitialised RAM is unsafe.
# D7: menu selection 0..4. D3: previous 8-bit button state, for edge detection.
# Button bits: UP=1 DOWN=2 LEFT=4 RIGHT=8 B=16 C=32 A=64 START=128.
asm.moveq(7,0);asm.moveq(3,0)
if PLAYBACK_PREVIEW:
    if JUKEBOX:
        asm.movea(4,TRACK);asm.movew_imm_ai(4,0)
    # Preview state is independent of the FM tracker's enable/index.
    SHOW_ACTIVE, SCENE_INDEX, SCENE_ACTION = 0xFF000E, 0xFF0010, 0xFF0012
    for address in (SHOW_ACTIVE, SCENE_INDEX, SCENE_ACTION):
        asm.movea(4,address);asm.movew_imm_ai(4,0)
    for volume in (0x9F,0xBF,0xDF,0xFF):
        asm.moveb_imm_ai(5,volume)
    if INTERACTIVE:
        import fm_lab,garden
        for address in (garden.BRIGHT,garden.EXTRA,garden.VIEW):
            asm.movea(4,address);asm.movew_imm_ai(4,0)
        asm.bsr('fm_reset')
    asm.bsr('music_start')
if DECK:
    import pulse,sakura
    sakura_track=sakura.score(show_pitch)
    deck_maps,deck_tiles,deck_palette,deck_lines,deck_programs,deck_beats=pulse.assets(
        FONT,show_pitch,BRASS_MUSIC,SHOW_MUSIC,sakura_track)
    if INTERACTIVE:
        deck_tiles,lab_data=fm_lab.assets(deck_maps,deck_tiles,FONT,show_pitch)
        BRASS_MUSIC=fm_lab.indexed(BRASS_MUSIC,show_pitch)
        SHOW_MUSIC=fm_lab.indexed(SHOW_MUSIC,show_pitch)
    assert len(deck_tiles)<=blank_id*32
if INTERACTIVE:
    import interactive
    play=interactive.Controls(asm)
asm.label('whole_demo')
asm.bsr('load_title')
asm.bsr('draw_cursor')
asm.bsr('reset_idle')
asm.moveq(5,0)
asm.label('menu_tick')
asm.bsr('wait_vblank')
# Metallic chrome shimmer within the original logo's palette bank.
asm.movel_imm_ai(0,0xC0340000)
asm.movew_d_d(5,2);asm.andiw(2,0x0010)
asm.beq('menu_bright')
asm.movew_imm_ai(1,0x02CE)
asm.bra('menu_shimmer_done')
asm.label('menu_bright');asm.movew_imm_ai(1,0x04EE)
asm.label('menu_shimmer_done')
asm.addq(5,1)
asm.bsr('poll_buttons')
if INTERACTIVE: play.shortcut()
asm.movew_d_d(2,1);asm.andiw(1,0x00F0)
asm.bne('manual_launch')
asm.movew_d_d(2,1);asm.andiw(1,0x0005)
asm.bne('select_previous')
asm.movew_d_d(2,1);asm.andiw(1,0x000A)
asm.bne('select_next')
asm.dbra(6,'menu_tick')
asm.label('auto_cycle')
if PLAYBACK_PREVIEW:
    if SYNC:
        # Pick up the current tune at the next quarter note without keying off.
        asm.movea(4,0xFF0002);asm.movew_ai_d(4,0);asm.subq(0)
        asm.andiw(0,3);asm.beq('cue_ready')
        asm.moveq(6,0);asm.bra('menu_tick')
        asm.label('cue_ready')
    asm.movea(4,SHOW_ACTIVE);asm.movew_imm_ai(4,1)
    asm.moveq(0,0);asm.bra('launch_scene')
else:
    asm.bsr('music_start')
    asm.bsr('show_intro')
    for name in ('vortex','aurora','sprites','colour'):
        asm.movea(4,0xFF0006);asm.movew_ai_d(4,0);asm.tstw(0)
        asm.beq('show_finished')
        asm.bsr('run_'+name)
    asm.movea(4,0xFF0006);asm.movew_ai_d(4,0);asm.tstw(0)
    asm.beq('show_finished')
    asm.bsr('show_finale')
    asm.label('show_finished')
    asm.bsr('music_stop')
    asm.bra('whole_demo')
asm.label('select_previous')
asm.subq(7)
asm.tstw(7);asm.bpl('nav_updated')
asm.moveq(7,len(CHOICES)-1);asm.bra('nav_updated')
asm.label('select_next')
asm.addq(7);asm.cmpiw(7,len(CHOICES));asm.bne('nav_updated')
asm.moveq(7,0)
asm.label('nav_updated')
asm.bsr('draw_cursor')
asm.bsr('reset_idle')
asm.bra('menu_tick')
asm.label('manual_launch')
asm.cmpiw(7,7);asm.beq('garden_start')
if PLAYBACK_PREVIEW:
    if BLAST:
        asm.moveq(0,0);asm.cmpiw(7,6);asm.beq('launch_scene')
    asm.cmpiw(7,4);asm.beq('manual_psg')
    asm.cmpiw(7,5);asm.beq('manual_fm')
    asm.movew_d_d(7,0);asm.addq(0,1)
    asm.label('launch_scene')
    if INTERACTIVE: play.reset()
    asm.movea(4,SCENE_INDEX);asm.movew_d_ai(0,4)
    asm.movea(4,SCENE_ACTION);asm.movew_imm_ai(4,0)
    for index,name in enumerate(('show_intro','run_vortex','run_aurora','run_sprites','run_colour','show_finale')):
        asm.cmpiw(0,index);asm.bne('skip_dispatch_'+name)
        asm.bsr(name);asm.bra('scene_return')
        asm.label('skip_dispatch_'+name)
    asm.label('scene_return')
    asm.movea(4,SCENE_ACTION);asm.movew_ai_d(4,0)
    asm.cmpiw(0,2);asm.beq('return_from_show')
    asm.tstw(0);asm.bne('step_scene')
    asm.movea(4,SHOW_ACTIVE);asm.movew_ai_d(4,0);asm.tstw(0)
    asm.beq('return_from_show')
    asm.movea(4,SCENE_INDEX);asm.movew_ai_d(4,1)
    asm.cmpiw(1,5);asm.beq('return_from_show')
    asm.moveq(0,1)
    asm.label('step_scene')
    asm.movea(4,SCENE_INDEX);asm.movew_ai_d(4,1)
    asm.addw(1,0)
    asm.bpl('scene_nonnegative')
    asm.moveq(0,5)
    asm.label('scene_nonnegative')
    asm.cmpiw(0,6);asm.bne('launch_scene')
    asm.moveq(0,0);asm.bra('launch_scene')
    asm.label('return_from_show')
    asm.movea(4,SHOW_ACTIVE);asm.movew_imm_ai(4,0)
    asm.bra('whole_demo')
    asm.label('manual_psg')
    asm.bsr('music_stop');asm.bsr('run_audio')
    asm.bsr('music_start');asm.bra('whole_demo')
    asm.label('manual_fm')
    if JUKEBOX:
        fm_lab.read(asm,TRACK);asm.cmpiw(0,2);asm.bne('not_sakura_track')
        asm.bsr('load_sakura_track_title');asm.bra('music_menu_tick')
        asm.label('not_sakura_track')
        if_night('night_panel')
    asm.bsr('load_music_title')
    if JUKEBOX:
        asm.bra('music_menu_tick')
        asm.label('night_panel');asm.bsr('load_night_title')
    asm.label('music_menu_tick')
    asm.bsr('wait_vblank')
    if DECK:
        # Tracker index points one event ahead, including at the loop boundary.
        asm.movea(4,0xFF0002);asm.movew_ai_d(4,0)
        asm.subq(0,1);asm.andiw(0,2047);asm.lslw(0,4)
        fm_lab.read(asm,TRACK,1);asm.cmpiw(1,2);asm.bne('deck_other')
        asm.movea_ref(6,'deck_sakura_track');asm.bra('deck_ready')
        asm.label('deck_other')
        if_night('deck_night',1)
        asm.movea_ref(6,'deck_brass');asm.bra('deck_ready')
        asm.label('deck_night');asm.movea_ref(6,'deck_night_data')
        asm.label('deck_ready');asm.w(0xDCC0) # ADDA.W D0,A6
        for row in pulse.ROWS:
            asm.w(0x301E) # MOVE.W (A6)+,D0
            asm.movea_ref(2,'deck_lines');asm.w(0xD4C0)
            asm.movel_imm_ai(0,0x40180003+row*0x800000)
            asm.movew_imm_d(0,pulse.WIDTH-1);asm.bsr('copy_words')
        asm.w(0x301E)
        asm.movea_ref(2,'deck_beats');asm.w(0xD4C0)
        asm.movel_imm_ai(0,0x41AC0003)
        asm.movew_imm_d(0,15);asm.bsr('copy_words')
    if INTERACTIVE: asm.bsr('fm_draw')
    asm.bsr('poll_buttons')
    if INTERACTIVE:
        asm.bra('fm_controls')
    if JUKEBOX:
        asm.movew_d_d(2,1);asm.andiw(1,0x80);asm.bne('whole_demo')
        asm.andiw(2,0x0C);asm.beq('music_menu_tick')
        if INTERACTIVE: asm.label('fm_change_track')
        asm.bsr('music_stop')
        asm.movea(4,TRACK);asm.movew_ai_d(4,0)
        asm.cmpiw(2,4);asm.beq('track_back')
        asm.addq(0);asm.cmpiw(0,3);asm.bne('track_set')
        asm.moveq(0,0);asm.bra('track_set')
        asm.label('track_back');asm.subq(0);asm.bpl('track_set')
        asm.moveq(0,2);asm.label('track_set')
        asm.movew_d_ai(0,4);asm.bsr('music_start');asm.bra('manual_fm')
    else:
        asm.andiw(2,0x80);asm.beq('music_menu_tick')
    asm.bra('whole_demo')
else:
    for i,name in enumerate(('vortex','aurora','sprites','colour')):
        asm.cmpiw(7,i);asm.beq('manual_'+name)
    asm.bsr('run_audio');asm.bra('whole_demo')
    for n in ('vortex','aurora','sprites','colour'):
        asm.label('manual_'+n)
        asm.bsr('run_'+n)
        asm.bra('whole_demo')

asm.label('reset_idle')
asm.movea(2,0xA10001);asm.moveb_ai_d(2,0);asm.andib(0,0x40)
asm.bne('reset_pal')
asm.movew_imm_d(6,598);asm.rts()
asm.label('reset_pal');asm.movew_imm_d(6,498);asm.rts()

asm.label('draw_cursor')
# Keep the cursor centred on the selected seven-pixel label.
asm.movew_d_d(7,2)
asm.w(0xc4fc);asm.w(10) # MULU.W #10,D2
asm.addiw(2,196)
asm.movel_imm_ai(0,0x74000003) # SAT $F400
if POLISHED:
    for i in range(4):
        asm.movew_d_ai(2,1)
        asm.movew_imm_ai(1,0x0D00|((i+1)%4))
        asm.movew_imm_ai(1,ARROW_ID+i*8)
        asm.movew_imm_ai(1,128+12+i*32)
else:
    asm.movew_d_ai(2,1) # Y
    asm.movew_imm_ai(1,0) # 1x1 sprite, last link
    asm.movew_imm_ai(1,ARROW_ID) # Palette 0, index 6: bright cyan
    asm.movew_imm_ai(1,139) # X = 128 + 11
asm.rts()

# Full native Mega Drive three-button protocol. Poll high TH for U/D/L/R/B/C,
# low TH for A/START; compare to previous state so holding cannot repeat a menu
# action every frame. The emulator's existing keyboard/gamepad mapping is used.
asm.label('poll_buttons')
asm.moveb_imm_ai(3,0x40)
asm.moveb_ai_d(3,2);asm.eorib(2,0x3F);asm.andib(2,0x3F)
asm.moveb_imm_ai(3,0)
asm.moveb_ai_d(3,1);asm.eorib(1,0x30);asm.andib(1,0x30)
asm.lslw(1,2);asm.orb(1,2)
asm.moveb_imm_ai(3,0x40)
asm.movew_d_d(2,1) # current state
asm.eorb(3,2);asm.andb(1,2) # rising edges only
asm.movew_d_d(1,3)
asm.rts()

def preview_scene_input(end_label):
    # D2 retains the polled buttons for Chroma Reactor's A/B/C controls.
    if INTERACTIVE: play.input(end_label)
    asm.bsr('preview_scene_action')
    asm.tstw(1);asm.bne(end_label)
    if SYNC and end_label!='road_end':
        asm.bsr('curtain')

if PLAYBACK_PREVIEW:
    asm.label('preview_scene_action')
    asm.movea(4,SCENE_ACTION)
    asm.movew_d_d(2,1);asm.andiw(1,0x80)
    asm.bne('preview_scene_return')
    asm.movew_d_d(2,1);asm.andiw(1,0x05)
    asm.bne('preview_scene_previous')
    asm.movew_d_d(2,1);asm.andiw(1,0x0A)
    asm.beq('preview_scene_input_end')
    asm.movew_imm_ai(4,1);asm.rts()
    asm.label('preview_scene_previous')
    asm.movew_imm_ai(4,0xFFFF);asm.rts()
    asm.label('preview_scene_return')
    asm.movew_imm_ai(4,2)
    asm.label('preview_scene_input_end');asm.rts()

if SYNC:
    # Plane A is 64 cells wide including offscreen road pixels. Close the
    # shutters one row per VBlank, outside in. D2 holds the prism controls.
    asm.label('curtain')
    asm.cmpiw(6,28);asm.branch(0x6400,'curtain_done') # BCC (unsigned >=)
    asm.movea(4,SHOW_ACTIVE);asm.movew_ai_d(4,0);asm.tstw(0)
    asm.beq('curtain_done')
    # Tile 1535 is the last pattern below plane A, reserved for the wipe.
    asm.movel_imm_ai(0,0x7FE00002)
    for i in range(8):
        asm.movel_imm_ai(1,0xEEEEEEEE if i in (0,7) else 0xFFFFFFFF)
    asm.movel_imm_ai(0,0xC07C0000)
    asm.movel_imm_ai(1,0x04200200)
    asm.movew_d_d(6,0);asm.lslw(0,2)
    asm.movea_ref(4,'curtain_rows');asm.w(0xD8C0) # ADDA.W D0,A4
    asm.w(0x209C) # MOVE.L (A4)+,(A0)
    asm.movew_imm_d(0,31)
    asm.label('curtain_line')
    asm.movel_imm_ai(1,0xE5FFE5FF);asm.dbra(0,'curtain_line')
    asm.label('curtain_done');asm.rts()

    def glints(label):
        asm.movew_d_d(6,0);asm.andiw(0,255);asm.lslw(0,6)
        asm.movea_ref(4,label);asm.w(0xD8C0)
        asm.movel_imm_ai(0,0x74000003)
        asm.movew_imm_d(0,31);asm.bsr('copy_words_a4')

    def beat_accent(scene,slot,colour):
        # Tracker rows are sixteenths at 120 BPM. Base CRAM is redrawn
        # on every frame, so each highlight lasts one row.
        asm.movea(4,0xFF0002);asm.movew_ai_d(4,0)
        asm.andiw(0,3);asm.cmpiw(0,1);asm.bne('no_hit_'+scene)
        asm.movel_imm_ai(0,0xC0000000+(slot<<17))
        asm.movew_imm_ai(1,colour)
        asm.label('no_hit_'+scene)

if BLAST:
    import afterburn
    road_tiles,road_map,car,lamps,traffic,flare=afterburn.assets(blank_id,pulse=HIGHWAY)
    if SYNC:
        # Extra rows for the seven-pixel vertical travel, top and bottom.
        road_map=road_map[:28*128]+road_map[27*128:28*128]+road_map[29*128:31*128]+road_map[:128]
    assert len(road_tiles)<=len(ALL_PATTERNS)
    dma_refs=[]
    def road_dma(label, length=len(road_tiles)):
        # Display off, VRAM destination zero. Patch source words after assembly.
        words=length//2
        for cmd in (0x8114,0x9300|(words&255),0x9400|(words>>8)):
            asm.movew_imm_ai(0,cmd)
        for reg in range(3):
            asm.movew_imm_ai(0,0x9500+(reg<<8))
            dma_refs.append((asm.here()-2,label,reg,length))
        asm.movew_imm_ai(0,0x4000)
        asm.movea(4,0xFF0016);asm.movew_imm_ai(4,0x0080)
        asm.movew_a_post_ai(4,0) # Issue the final DMA command word from RAM.
        asm.movew_imm_ai(0,0x8104)

if NEON:
    def frame_dma():
        # Three precomputed source registers precede each HScroll record.
        words=neon.FRAME_BYTES//2
        for cmd in (0x8154,0x9300|(words&255),0x9400|(words>>8)):
            asm.movew_imm_ai(0,cmd)
        for _ in range(3): asm.movew_a_post_ai(2,0)
        asm.movew_imm_ai(0,0x4000)
        asm.movea(4,0xFF0016);asm.movew_imm_ai(4,0x0080)
        asm.movew_a_post_ai(4,0)
        asm.movew_imm_ai(0,0x8144)

asm.label('run_vortex')
asm.bsr('load_vortex')
asm.movea(2,0xA10001);asm.moveb_ai_d(2,0);asm.andib(0,0x40)
asm.bne('pal_vortex')
asm.movew_imm_d(6,718)
asm.bra('start_vortex')
asm.label('pal_vortex')
asm.movew_imm_d(6,599)
asm.label('start_vortex')
asm.bsr('show_duration_vortex')
asm.movea_ref(2,'scroll_vortex')
asm.movea_ref(6,'palframes_vortex')
asm.movew_imm_d(4,PHASES-1)
asm.moveq(5,0)
asm.label('tick_vortex')
asm.bsr('wait_vblank')
asm.movew_imm_ai(0,0x8F20)
asm.movel_imm_ai(0,0x78000003)
asm.movew_imm_d(0,29)
asm.bsr('copy_words')
asm.movew_imm_ai(0,0x8F02)
asm.movel_imm_ai(0,0xC0000000)
asm.movew_imm_d(0,63)
asm.bsr('copy_words_a6')
asm.movel_imm_ai(0,0x40000010)
asm.movew_d_ai(5,1)
asm.dbra(4,'phase_ok_vortex')
asm.movea_ref(2,'scroll_vortex')
asm.movea_ref(6,'palframes_vortex')
asm.movew_imm_d(4,PHASES-1)
asm.label('phase_ok_vortex')
if not NEON: asm.addq(5,1)
if SYNC and not INTERACTIVE: beat_accent('vortex',9,0xeea)
asm.bsr('poll_buttons')
if PLAYBACK_PREVIEW:
    preview_scene_input('scene_end_vortex')
else:
    asm.andiw(2,0x0080)
    asm.bne('scene_abort_vortex')
asm.dbra(6,'tick_vortex')
asm.bra('scene_end_vortex')
asm.label('scene_abort_vortex')
asm.movea(4,0xFF0006);asm.movew_imm_ai(4,0)
asm.label('scene_end_vortex')
asm.rts()

asm.label('run_aurora')
asm.bsr('load_aurora')
asm.movea(2,0xA10001);asm.moveb_ai_d(2,0);asm.andib(0,0x40)
asm.bne('pal_aurora')
asm.movew_imm_d(6,718)
asm.bra('start_aurora')
asm.label('pal_aurora')
asm.movew_imm_d(6,599)
asm.label('start_aurora')
asm.bsr('show_duration_aurora')
asm.movea_ref(2,'scroll_aurora')
asm.movea_ref(6,'palframes_aurora')
asm.movew_imm_d(4,(2 if NEON else 1)*PHASES-1)
asm.moveq(5,0)
asm.label('tick_aurora')
asm.bsr('wait_vblank')
if NEON: frame_dma()
asm.movew_imm_ai(0,0x8F20)
asm.movel_imm_ai(0,0x78000003)
asm.movew_imm_d(0,29)
asm.bsr('copy_words')
asm.movew_imm_ai(0,0x8F02)
asm.movel_imm_ai(0,0xC0000000)
asm.movew_imm_d(0,63)
asm.bsr('copy_words_a6')
asm.movel_imm_ai(0,0x40000010)
asm.movew_d_ai(5,1)
asm.dbra(4,'phase_ok_aurora')
asm.movea_ref(2,'scroll_aurora')
asm.movea_ref(6,'palframes_aurora')
asm.movew_imm_d(4,(2 if NEON else 1)*PHASES-1)
asm.label('phase_ok_aurora')
if not NEON: asm.addq(5,1)
if INTERACTIVE: play.eyes()
if SYNC:
    beat_accent('aurora',25,0xeec)
    glints('cat_orbit')
asm.bsr('poll_buttons')
if PLAYBACK_PREVIEW:
    preview_scene_input('scene_end_aurora')
else:
    asm.andiw(2,0x0080)
    asm.bne('scene_abort_aurora')
asm.dbra(6,'tick_aurora')
asm.bra('scene_end_aurora')
asm.label('scene_abort_aurora')
asm.movea(4,0xFF0006);asm.movew_imm_ai(4,0)
asm.label('scene_end_aurora')
asm.rts()

asm.label('run_sprites')
asm.bsr('load_sprites')
asm.movea(2,0xA10001);asm.moveb_ai_d(2,0);asm.andib(0,0x40)
asm.bne('pal_sprites')
asm.movew_imm_d(6,478)
asm.bra('start_sprites')
asm.label('pal_sprites');asm.movew_imm_d(6,399)
asm.label('start_sprites')
if MORPH: asm.movew_imm_d(6,SPRITE_PHASES-1)
asm.bsr('show_duration_sprites')
asm.movea_ref(2,'satframes_sprites')
asm.movea_ref(6,'palframes_sprites')
asm.movew_imm_d(4,SPRITE_PHASES-1)
asm.moveq(5,0)
asm.label('tick_sprites')
if INTERACTIVE: play.particles()
asm.bsr('wait_vblank')
# Twenty 16x16 hardware sprites, with authentic linked SAT entries.
asm.movel_imm_ai(0,0x74000003)
asm.movew_imm_d(0,SPRITE_COUNT*4-1)
asm.bsr('copy_words')
if INTERACTIVE: play.restore_sat()
# Cycle all 64 palette entries for the background and two foreground banks.
asm.movel_imm_ai(0,0xC0000000)
asm.movew_imm_d(0,63)
asm.bsr('copy_words_a6')
asm.dbra(4,'sprite_phase_done')
asm.movea_ref(2,'satframes_sprites')
asm.movea_ref(6,'palframes_sprites')
asm.movew_imm_d(4,SPRITE_PHASES-1)
asm.label('sprite_phase_done')
asm.addq(5,1)
if SYNC: beat_accent('sprites',14,0xeca)
asm.bsr('poll_buttons')
if PLAYBACK_PREVIEW:
    preview_scene_input('scene_end_sprites')
else:
    asm.andiw(2,0x0080)
    asm.bne('scene_abort_sprites')
asm.dbra(6,'tick_sprites')
asm.bra('scene_end_sprites')
asm.label('scene_abort_sprites')
asm.movea(4,0xFF0006);asm.movew_imm_ai(4,0)
asm.label('scene_end_sprites')
asm.bsr('clear_sprites')
asm.rts()

asm.label('run_colour')
asm.bsr('load_colour')
asm.movea(2,0xA10001);asm.moveb_ai_d(2,0);asm.andib(0,0x40)
asm.bne('pal_colour')
asm.movew_imm_d(6,478)
asm.bra('start_colour')
asm.label('pal_colour');asm.movew_imm_d(6,399)
asm.label('start_colour')
asm.bsr('show_duration_colour')
asm.movea_ref(2,'scroll_colour')
asm.movea_ref(6,'palframes_colour')
asm.movew_imm_d(4,PHASES-1)
asm.moveq(5,0) # Scene-local bend level: 0 clean, 1..3 increasingly distorted
asm.label('tick_colour')
asm.bsr('wait_vblank')
if NEON: frame_dma()
# Horizontal one-cell scrolling uses HScroll table with 32-byte autoincrement.
asm.movew_imm_ai(0,0x8F20)
asm.movel_imm_ai(0,0x78000003)
asm.movew_imm_d(0,29)
asm.bsr('copy_words')
asm.movew_imm_ai(0,0x8F02)
# Full four-bank CRAM rotation, not the previous single-word flicker.
asm.movel_imm_ai(0,0xC0000000)
asm.movew_imm_d(0,63)
asm.bsr('copy_words_a6')
if not INTERACTIVE: asm.bsr('apply_colour_bend')
asm.dbra(4,'colour_phase_done')
asm.movea_ref(2,'scroll_colour')
asm.movea_ref(6,'palframes_colour')
asm.movew_imm_d(4,PHASES-1)
asm.label('colour_phase_done')
if SYNC: beat_accent('colour',30,0xeea)
asm.bsr('poll_buttons')
# START always exits. B restores unmodified CRAM/HScroll on the next frame.
if PLAYBACK_PREVIEW:
    preview_scene_input('scene_end_colour')
else:
    asm.movew_d_d(2,1);asm.andiw(1,0x0080);asm.bne('scene_abort_colour')
asm.movew_d_d(2,1);asm.andiw(1,0x0010);asm.bne('colour_bend_reset')
# C invokes the most pronounced deliberate VDP distortion.
asm.movew_d_d(2,1);asm.andiw(1,0x0020);asm.bne('colour_bend_max')
# A advances one level. A fourth press returns to the original effect.
asm.movew_d_d(2,1);asm.andiw(1,0x0040);asm.beq('colour_bend_continue')
asm.addq(5,1)
asm.cmpiw(5,BEND_LEVELS+1);asm.bne('colour_bend_continue')
asm.moveq(5,0)
asm.bra('colour_bend_continue')
asm.label('colour_bend_reset');asm.moveq(5,0);asm.bra('colour_bend_continue')
asm.label('colour_bend_max');asm.moveq(5,BEND_LEVELS)
asm.label('colour_bend_continue')
asm.dbra(6,'tick_colour')
asm.bra('scene_end_colour')
asm.label('scene_abort_colour')
asm.movea(4,0xFF0006);asm.movew_imm_ai(4,0)
asm.label('scene_end_colour')
asm.rts()

asm.label('apply_colour_bend')
asm.tstw(5);asm.beq('bend_done')
# A4 was used only to initialise the controller direction register.
# Its pointer may safely be reused as our small VDP source stream.
for level in range(1,BEND_LEVELS+1):
    asm.cmpiw(5,level);asm.beq('bend_palette_'+str(level))
asm.bra('bend_done')
for level in range(1,BEND_LEVELS+1):
    asm.label('bend_palette_'+str(level))
    asm.movea_ref(4,'palette_bend_'+str(level))
    asm.bra('bend_palette_apply')
asm.label('bend_palette_apply')
# One 16-colour bank only; base palette cycling remains visible elsewhere.
asm.movel_imm_ai(0,0xC0200000) # CRAM byte address $20, bank 1
asm.movew_imm_d(0,15);asm.bsr('copy_words_a4')
# Rewrite just the first 12 line-scroll cells; rows 12-29 still animate.
for level in range(1,BEND_LEVELS+1):
    asm.cmpiw(5,level);asm.beq('bend_scroll_'+str(level))
asm.bra('bend_done')
for level in range(1,BEND_LEVELS+1):
    asm.label('bend_scroll_'+str(level))
    asm.movea_ref(4,'scroll_bend_'+str(level))
    asm.bra('bend_scroll_apply')
asm.label('bend_scroll_apply')
asm.movew_imm_ai(0,0x8F20) # HScroll stride: 32 bytes per cell
asm.movel_imm_ai(0,0x78000003) # VRAM HScroll table at $F800
asm.movew_imm_d(0,BEND_SCROLL_ROWS-1);asm.bsr('copy_words_a4')
asm.movew_imm_ai(0,0x8F02) # Restore ordinary VRAM autoincrement
asm.label('bend_done');asm.rts()

asm.label('run_audio')
if INTERACTIVE:
    asm.bra('psg_lab_start')
asm.bsr('load_audio')
asm.bsr('sound_on')
asm.movea(2,0xA10001);asm.moveb_ai_d(2,0);asm.andib(0,0x40)
asm.bne('pal_audio')
asm.movew_imm_d(6,478)
asm.bra('start_audio')
asm.label('pal_audio')
asm.movew_imm_d(6,399)
asm.label('start_audio')
asm.moveq(5,0)
asm.label('tick_audio')
asm.bsr('wait_vblank')
if SYNC: glints('shooting_stars')
asm.moveb_imm_ai(5,0x80)
asm.movew_d_d(5,2)
asm.andib(2,0x3F)
asm.moveb_d_ai(2,5)
if SCOPE:
    # D5 is the same divider step just sent to PSG tone 1.
    asm.movew_d_d(5,2);asm.andiw(2,62);asm.lslw(2,7)
    asm.movea_ref(2,'scope_frames');asm.w(0xD4C2) # ADDA.W D2,A2
    for row in psg_scope.ROWS:
        asm.movel_imm_ai(0,0x40080003+row*0x800000) # Plane A, column 4
        asm.movew_imm_d(0,31);asm.bsr('copy_words')
    asm.movew_d_d(5,2);asm.andiw(2,62);asm.lslw(2,4)
    asm.movea_ref(2,'scope_water');asm.w(0xD4C2)
    asm.movew_imm_ai(0,0x8F04)
    asm.movel_imm_ai(0,0x79600003) # HScroll at $F800 + 4*88
    asm.movew_imm_d(0,15);asm.bsr('copy_words')
    asm.movew_imm_ai(0,0x8F02)
asm.addq(5,1)
asm.bsr('poll_buttons')
asm.andiw(2,0x0080)
asm.bne('scene_end_audio')
asm.dbra(6,'tick_audio')
asm.label('scene_end_audio')
asm.bsr('sound_off')
asm.rts()

if INTERACTIVE:
    psg_lab.emit(asm,glints)

asm.label('wait_vblank')
asm.label('wait_leave')
asm.movew_ai_d(0,1);asm.andiw(1,8);asm.bne('wait_leave')
asm.label('wait_enter')
asm.movew_ai_d(0,1);asm.andiw(1,8);asm.beq('wait_enter')
asm.bsr('psg_drum_tick')
asm.bsr('music_tick')
asm.rts()

if INTERACTIVE: play.service()
asm.label('setup_vdp')
for reg,val in [(0,0x04),(1,0x04),(2,0x30),(3,0x3C),(4,0x07),(5,0x7A),
                (6,0),(7,0),(10,0),(11,0),(12,0x81),(13,0x3E),(15,2),(16,1),
                (17,0),(18,0)]:
    asm.movew_imm_ai(0,0x8000|(reg<<8)|val)
asm.rts()

asm.label('enable_display');asm.movew_imm_ai(0,0x8144);asm.rts()
asm.label('disable_display');asm.movew_imm_ai(0,0x8104);asm.rts()
asm.label('load_pattern')
asm.movel_imm_ai(0,0x40000000)
asm.movea_ref(2,'patterns')
# Copy all contiguous pattern data, including FX and the native menu text.
asm.movew_imm_d(0,len(ALL_PATTERNS)//2-1)
asm.bsr('copy_words');asm.rts()
asm.label('load_palettes')
asm.movel_imm_ai(0,0xC0000000)
asm.movea_ref(2,'cram')
asm.movew_imm_d(0,63);asm.bsr('copy_words');asm.rts()
asm.label('clear_plane_b')
asm.movel_imm_ai(0,0x60000003) # VRAM $E000 write
asm.movew_imm_d(0,2047)
asm.label('clear_b_loop');asm.movew_imm_ai(1,blank_id);asm.dbra(0,'clear_b_loop');asm.rts()
asm.label('clear_hscroll')
asm.movew_imm_ai(0,0x8F02)
asm.movel_imm_ai(0,0x78000003)  # $F800
asm.movew_imm_d(0,511)
asm.label('clear_hscroll_loop');asm.movew_imm_ai(1,0);asm.dbra(0,'clear_hscroll_loop');asm.rts()
asm.label('clear_sprites')
asm.movel_imm_ai(0,0x74000003) # VRAM $F400
asm.movew_imm_d(0,319)
asm.label('clear_sprites_loop');asm.movew_imm_ai(1,0);asm.dbra(0,'clear_sprites_loop');asm.rts()

for name in ('title','vortex','aurora','sprites','colour','audio')+(('music_title',) if PLAYBACK_PREVIEW else ())+(('night_title','sakura_track_title') if JUKEBOX else ()):
    asm.label('load_'+name)
    asm.bsr('disable_display')
    asm.bsr('clear_sprites')
    if DECK and name in ('music_title','night_title','sakura_track_title'):
        asm.bsr('clear_hscroll')
        asm.movel_imm_ai(0,0x40000000)
        asm.movea_ref(2,'deck_tiles')
        asm.movew_imm_d(0,len(deck_tiles)//2-1);asm.bsr('copy_words')
        asm.movel_imm_ai(0,0xC0000000)
        asm.movea_ref(2,'deck_palette');asm.movew_imm_d(0,63);asm.bsr('copy_words')
    elif NEON:
        if name in art:
            road_dma('tiles_'+name,len(art[name][0]))
            if name in ('aurora','vortex'):
                asm.movel_imm_ai(0,0xC0000000)
                asm.movea_ref(2,'palframes_'+name)
                asm.movew_imm_d(0,63);asm.bsr('copy_words')
        elif SCOPE and name=='audio':
            asm.movel_imm_ai(0,0x40000000)
            asm.movea_ref(2,'scope_tiles')
            asm.movew_imm_d(0,len(scope_tiles)//2-1);asm.bsr('copy_words')
        elif name=='title':
            road_dma('patterns',blank_id*32)
        asm.bsr('clear_hscroll')
    if SYNC and name in ('aurora','audio'):
        asm.movel_imm_ai(0,0x7FC00002)
        asm.movea_ref(2,'glint_tile');asm.movew_imm_d(0,15);asm.bsr('copy_words')
    asm.movel_imm_ai(0,0x40000003) # VRAM $C000
    asm.movea_ref(2,'map_'+name)
    asm.movew_imm_d(0,2047);asm.bsr('copy_words')
    # Use full-width scroll for non-FX scenes; 1-cell horizontal bands in FX scenes.
    asm.movew_imm_ai(0,0x8B02 if name in ('vortex','aurora','colour') else 0x8B00)
    if SCOPE and name=='audio':
        asm.movew_imm_ai(0,0x8B03)
    if name not in ('vortex','aurora'):
        if name in ('title','music_title','night_title','sakura_track_title'):
            if not DECK or name=='title': asm.bsr('load_palettes')  # Preserve approved captain and logo colours.
        else:
            # Procedural scenes need the corresponding procedural palette,
            # not the portrait's original colour banks.
            asm.movel_imm_ai(0,0xC0000000)
            palette={'colour':'palette_static_colour','sprites':'palette_static_sprites',
                     'audio':'scope_palette' if SCOPE else 'palette_static_cool'}
            asm.movea_ref(2,palette[name])
            asm.movew_imm_d(0,63)
            asm.bsr('copy_words')
        asm.movel_imm_ai(0,0x78000003)
        asm.movew_imm_ai(1,0)
        asm.movew_imm_ai(1,0)
    asm.movel_imm_ai(0,0x40000010);asm.movew_imm_ai(1,0)
    asm.bsr('enable_display');asm.rts()

asm.label('copy_words')
asm.label('copy_loop')
asm.movew_a_post_ai(2,1)
asm.dbra(0,'copy_loop');asm.rts()

asm.label('copy_words_a6')
asm.label('copy_a6_loop')
asm.movew_a_post_ai(6,1)
asm.dbra(0,'copy_a6_loop');asm.rts()

asm.label('copy_words_a4')
asm.label('copy_a4_loop')
asm.movew_a_post_ai(4,1)
asm.dbra(0,'copy_a4_loop');asm.rts()
asm.label('sound_on')
# Original PSG tone, volume low. FM is intentionally not claimed in this first version.
asm.moveb_imm_ai(5,0x8A);asm.moveb_imm_ai(5,0x14)
asm.moveb_imm_ai(5,0x94);asm.rts()
asm.label('sound_off');asm.moveb_imm_ai(5,0x9F);asm.rts()

# Exact, finite, PAL/NTSC show sections; D6 remains the existing
# isolated scene countdown. Manual menu launches retain their old durations.
visual_times=(('vortex',30),('aurora',30),('sprites',36 if SYNC else 35),('colour',40))
finale_time=24 if SYNC else 25
for name,seconds in visual_times:
    asm.label('show_duration_'+name)
    asm.movea(4,SHOW_ACTIVE if PLAYBACK_PREVIEW else 0xFF0006);asm.movew_ai_d(4,0);asm.tstw(0)
    asm.beq('duration_done_'+name)
    asm.movea(4,0xA10001);asm.moveb_ai_d(4,0);asm.andib(0,0x40)
    asm.bne('duration_pal_'+name)
    asm.movew_imm_d(6,seconds*60-1)
    asm.bra('duration_done_'+name)
    asm.label('duration_pal_'+name)
    asm.movew_imm_d(6,seconds*50-1)
    asm.label('duration_done_'+name)
    asm.rts()

if BLAST:
    for name,seconds in (('show_intro',20),('show_finale',finale_time)):
        asm.label(name)
        asm.bsr(name+'_setup');asm.bra('road_start')
        asm.label(name+'_setup')
        asm.movea_ref(6,name+'_sky')
        asm.movea(4,0xA10001);asm.moveb_ai_d(4,0);asm.andib(0,0x40)
        asm.bne(name+'_pal')
        asm.movew_imm_d(6,seconds*60-1);asm.rts()
        asm.label(name+'_pal')
        asm.movew_imm_d(6,seconds*50-1);asm.rts()
    asm.label('road_start')
    asm.bsr('disable_display')
    asm.bsr('clear_sprites')
    asm.movel_imm_ai(0,0xC0000000)
    asm.movew_imm_d(0,47);asm.bsr('copy_words_a6')
    road_dma('road_tiles')
    asm.movel_imm_ai(0,0x40000003)
    asm.movea_ref(2,'road_map');asm.movew_imm_d(0,len(road_map)//2-1);asm.bsr('copy_words')
    asm.movew_imm_ai(0,0x8B03) # One horizontal offset per scanline
    asm.movel_imm_ai(0,0x40000010);asm.movew_imm_ai(1,0)
    asm.label('road_cycle')
    asm.movea_ref(2,'road_motion');asm.movew_imm_d(4,afterburn.FRAMES-1)
    asm.label('road_frame')
    if SYNC:
        asm.movel_imm_ai(0,0x40000010);asm.movew_a_post_ai(2,1)
        asm.movea(4,SCENE_INDEX);asm.movew_ai_d(4,0);asm.tstw(0)
        asm.bne('night_weather')
        asm.movea_ref(6,'sunset_weather');asm.bra('weather_ready')
        asm.label('night_weather');asm.movea_ref(6,'night_weather_data')
        asm.label('weather_ready')
        asm.movew_d_d(4,0);asm.lslw(0,6);asm.w(0xDCC0)
        asm.movel_imm_ai(0,0xC0000000)
        asm.movew_imm_d(0,31);asm.bsr('copy_words_a6')
    asm.movew_imm_ai(0,0x8F04) # Skip plane B
    asm.movel_imm_ai(0,0x78000003)
    for _ in range(afterburn.HEIGHT): asm.movew_a_post_ai(2,1)
    asm.movew_imm_ai(0,0x8F02)
    asm.movel_imm_ai(0,0xC0600000)
    asm.movew_imm_d(0,15);asm.bsr('copy_words')
    asm.movel_imm_ai(0,0x74000003)
    asm.movew_imm_d(0,afterburn.SPRITES*4-1);asm.bsr('copy_words')
    if INTERACTIVE: play.car()
    if SYNC: asm.bsr('curtain')
    asm.bsr('enable_display')
    asm.bsr('wait_vblank')
    asm.bsr('poll_buttons')
    preview_scene_input('road_end')
    asm.dbra(6,'road_continue');asm.bra('road_end')
    asm.label('road_continue')
    asm.dbra(4,'road_frame');asm.bra('road_cycle')
    asm.label('road_end')
    if SYNC:
        # Rebuild the map if a direction is pressed during the wipe.
        asm.cmpiw(6,28);asm.branch(0x6500,'road_exit')
    # Wrap between road scenes without blanking or interrupting the motion table.
    asm.movea(4,SCENE_ACTION);asm.movew_ai_d(4,0)
    asm.movea(4,SCENE_INDEX);asm.movew_ai_d(4,1)
    asm.tstw(1);asm.bne('road_from_night')
    asm.cmpiw(0,0xFFFF);asm.bne('road_exit')
    asm.movew_imm_ai(4,5);asm.bsr('show_finale_setup');asm.bra('road_relight')
    asm.label('road_from_night')
    asm.cmpiw(0,1);asm.bne('road_exit')
    asm.movew_imm_ai(4,0);asm.bsr('show_intro_setup')
    asm.label('road_relight')
    asm.movea(4,SCENE_ACTION);asm.movew_imm_ai(4,0)
    asm.movel_imm_ai(0,0xC0000000)
    asm.movew_imm_d(0,47);asm.bsr('copy_words_a6')
    asm.bra('road_continue')
    asm.label('road_exit')
    asm.bsr('disable_display')
    road_dma('patterns')
    asm.bsr('clear_hscroll');asm.rts()
else:
    asm.label('show_intro')
    asm.bsr('load_title')
    asm.movea(4,0xA10001);asm.moveb_ai_d(4,0);asm.andib(0,0x40)
    asm.bne('intro_pal')
    asm.movew_imm_d(6,1199);asm.bra('intro_loop')
    asm.label('intro_pal');asm.movew_imm_d(6,999)
    asm.label('intro_loop')
    asm.bsr('wait_vblank')
    asm.movel_imm_ai(0,0xC0340000);asm.movew_imm_ai(1,0x04EE)
    asm.bsr('poll_buttons')
    if PLAYBACK_PREVIEW:
        preview_scene_input('intro_preview_end')
    else:
        asm.andiw(2,0x80);asm.bne('intro_abort')
    asm.dbra(6,'intro_loop')
    if PLAYBACK_PREVIEW: asm.label('intro_preview_end')
    asm.rts()
    asm.label('intro_abort')
    asm.movea(4,0xFF0006);asm.movew_imm_ai(4,0);asm.rts()

    asm.label('show_finale')
    asm.bsr('load_title')
    asm.movea(4,0xA10001);asm.moveb_ai_d(4,0);asm.andib(0,0x40)
    asm.bne('finale_pal')
    asm.movew_imm_d(6,1499);asm.bra('finale_loop')
    asm.label('finale_pal');asm.movew_imm_d(6,1249)
    asm.label('finale_loop')
    asm.bsr('wait_vblank')
    asm.movel_imm_ai(0,0xC0340000);asm.movew_imm_ai(1,0x04EE)
    asm.bsr('poll_buttons')
    if PLAYBACK_PREVIEW:
        preview_scene_input('finale_end')
    else:
        asm.andiw(2,0x80);asm.bne('finale_end')
    asm.dbra(6,'finale_loop')
    asm.label('finale_end');asm.rts()

# Original three-channel FM and PSG tracker, advanced by the same VBlank as
# the scene scheduler. No browser audio file, sample ROM or copyrighted song.
asm.label('ym_write')
asm.moveb_d_abs(0,0xA04000)
asm.moveb_d_abs(1,0xA04001)
asm.label('ym_busy')
asm.moveb_abs_d(0xA04000,0)
asm.andib(0,0x80)
asm.bne('ym_busy')
asm.rts()
asm.label('ym_write_high')
asm.moveb_d_abs(0,0xA04002)
asm.moveb_d_abs(1,0xA04003)
asm.label('ym_busy_high')
asm.moveb_abs_d(0xA04000,0)
asm.andib(0,0x80)
asm.bne('ym_busy_high')
asm.rts()
def ym_reg(reg,value,bank=0):
    asm.moveq(0,reg);asm.moveq(1,value)
    asm.bsr('ym_write_high' if bank else 'ym_write')

asm.label('music_start')
for reg,value in ((0x22,0),(0x27,0),(0x2B,0)):
    ym_reg(reg,value)
def program_voices(patches,stereo=False):
    for ch,(_,algorithm,operators) in enumerate(patches):
        bank,slot_ch=(ch//3),(ch%3)
        ym_reg(0xB0+slot_ch,algorithm,bank)
        ym_reg(0xB4+slot_ch,(0xc0,0x40,0xc0,0x80,0xc0,0xc0)[ch] if stereo else 0xc0,bank)
        for op,(mul,level,attack,decay1,decay2,sustain_release) in enumerate(operators):
            slot=YM_OPERATOR_OFFSETS[op]
            ym_reg(0x30+slot+slot_ch,mul,bank)
            ym_reg(0x40+slot+slot_ch,level,bank)
            ym_reg(0x50+slot+slot_ch,attack,bank)
            ym_reg(0x60+slot+slot_ch,decay1,bank)
            ym_reg(0x70+slot+slot_ch,decay2,bank)
            ym_reg(0x80+slot+slot_ch,sustain_release,bank)
if JUKEBOX:
    fm_lab.read(asm,TRACK);asm.cmpiw(0,2);asm.bne('normal_patches')
    asm.bsr('paint_sound');asm.bra('patches_ready')
    asm.label('normal_patches')
    if_night('night_patches')
    program_voices(brass_transit.PATCHES)
    asm.bra('patches_ready')
    asm.label('night_patches')
program_voices(SHOW_PATCHES)
if JUKEBOX:
    asm.label('patches_ready')
for address,value in ((0xFF0000,0),(0xFF0002,0),(0xFF0006,1),
                      (0xFF000A,0),(0xFF000C,15)):
    asm.movea(4,address);asm.movew_imm_ai(4,value)
asm.movea(4,0xA10001);asm.moveb_ai_d(4,0);asm.andib(0,0x40)
asm.beq('music_region_ntsc')
asm.movea(4,0xFF0008);asm.movew_imm_ai(4,50)
asm.bra('music_first_note')
asm.label('music_region_ntsc')
asm.movea(4,0xFF0008);asm.movew_imm_ai(4,60)
asm.label('music_first_note')
for volume in (() if PLAYBACK_PREVIEW else (0x9F,0xBF,0xDF,0xFF)):
    asm.moveb_imm_ai(5,volume) # Reset PSG state in NTSC and PAL.
asm.bsr('music_event');asm.rts()

asm.label('music_stop')
asm.movea(4,0xFF0006);asm.movew_imm_ai(4,0)
asm.movea(4,0xFF000A);asm.movew_imm_ai(4,0)
for ch in range(6):
    ym_reg(0x28,ch if ch<3 else ch+1)
for volume in (0x9F,0xBF,0xDF,0xFF):
    asm.moveb_imm_ai(5,volume)
asm.rts()

# FF000A counts remaining decay frames; FF000C contains attenuation (0..15).
# The PSG volume is changed by actual 68000 writes, never by the emulator mixer.
asm.label('psg_drum_tick')
asm.movea(4,0xFF000A);asm.movew_ai_d(4,0)
asm.tstw(0);asm.beq('psg_drum_tick_done')
asm.subq(0,1);asm.movew_d_ai(0,4)
asm.movea(4,0xFF000C);asm.movew_ai_d(4,1)
asm.addq(1,1);asm.movew_d_ai(1,4)
asm.addiw(1,0xF0);asm.moveb_d_ai(1,5)
asm.label('psg_drum_tick_done');asm.rts()

asm.label('music_tick')
asm.movea(4,0xFF0006);asm.movew_ai_d(4,0);asm.tstw(0)
asm.beq('music_tick_end')
asm.movea(4,0xFF0000);asm.movew_ai_d(4,0)
if INTERACTIVE: fm_lab.clock(asm)
elif NIGHT_DRIVE: asm.addiw(0,SHOW_EVENTS_PER_SECOND)
else: asm.addq(0,SHOW_EVENTS_PER_SECOND)
asm.movea(4,0xFF0008);asm.movew_ai_d(4,1);asm.w(0xc2fc);asm.w(120)
asm.w(0xB041) # CMP.W D1,D0
asm.branch(0x6D00,'music_tick_store') # BLT
asm.w(0x9041) # SUB.W D1,D0, preserving PAL's fractional pulse timing
asm.movea(4,0xFF0000);asm.movew_d_ai(0,4)
asm.bsr('music_event')
asm.label('music_tick_end');asm.rts()
asm.label('music_tick_store')
asm.movea(4,0xFF0000);asm.movew_d_ai(0,4);asm.rts()

asm.label('music_event')
asm.movea(4,0xFF0002);asm.movew_ai_d(4,0)
if INTERACTIVE: fm_lab.loop(asm)
fm_lab.read(asm,TRACK,1);asm.cmpiw(1,2);asm.bne('regular_size')
asm.cmpiw(0,1632);asm.bra('check_size')
asm.label('regular_size');asm.cmpiw(0,SHOW_STEPS)
asm.label('check_size')
if PLAYBACK_PREVIEW:
    asm.branch(0x6500,'music_event_index')
    asm.moveq(0,0)
    asm.label('music_event_index')
else:
    asm.beq('music_event_end')
asm.addq(0,1);asm.movew_d_ai(0,4)
asm.subq(0,1);asm.lslw(0,3)
if JUKEBOX:
    fm_lab.read(asm,TRACK,1);asm.cmpiw(1,2);asm.bne('normal_score')
    garden.psg(asm)
    asm.movea_ref(4,'sakura_track_music');asm.bra('score_ready')
    asm.label('normal_score')
    if_night('night_score',1)
    asm.movea_ref(4,'brass_music');asm.bra('score_ready')
    asm.label('night_score')
asm.movea_ref(4,'show_music')
if JUKEBOX:
    asm.label('score_ready')
asm.w(0xD8C0) # ADDA.W D0,A4, sixteen-byte tracker events
for ch in range(6):
    if INTERACTIVE:
        fm_lab.voice(asm,ch,ym_reg)
        continue
    key_channel=ch if ch<3 else ch+1 # YM key-on codes skip channel 3
    bank,slot_ch=ch//3,ch%3
    # An event with high byte FF is a held note, not a key-off. Peek
    # before writing $28 because the register writer clobbers D1.
    asm.moveq(0,0);asm.moveb_ai_d(4,0)
    asm.cmpiw(0,0xFF);asm.beq('music_keep_'+str(ch))
    ym_reg(0x28,key_channel)
    asm.label('music_keep_'+str(ch))
    asm.moveq(1,0);asm.w(0x121C) # MOVE.B (A4)+,D1: F-number high
    asm.moveq(2,0);asm.w(0x141C) # MOVE.B (A4)+,D2: F-number low
    asm.cmpiw(1,0xFF);asm.beq('music_rest_'+str(ch))
    asm.tstb(1);asm.beq('music_rest_'+str(ch))
    asm.moveq(0,0xA4+slot_ch);asm.bsr('ym_write_high' if bank else 'ym_write')
    asm.movew_d_d(2,1)
    asm.moveq(0,0xA0+slot_ch);asm.bsr('ym_write_high' if bank else 'ym_write')
    ym_reg(0x28,0xF0+key_channel)
    asm.label('music_rest_'+str(ch))
if not PLAYBACK_PREVIEW:
    # Each native PSG hit has a bounded, per-frame attenuation envelope.
    asm.moveq(2,0);asm.w(0x141C) # MOVE.B (A4)+,D2: drum code.
    for flag,(name,_,atten) in enumerate(PSG_DRUMS,1):
        asm.cmpiw(2,flag);asm.beq('music_'+name)
    # Drum rest: stop the previous noise decay and silence the noise channel.
    asm.moveb_imm_ai(5,0xFF)
    asm.movea(4,0xFF000A);asm.movew_imm_ai(4,0)
    asm.bra('music_drum_end')
    for name,noise_control,atten in PSG_DRUMS:
        asm.label('music_'+name)
        asm.moveb_imm_ai(5,noise_control)
        asm.moveb_imm_ai(5,0xF0|atten)
        asm.movea(4,0xFF000A);asm.movew_imm_ai(4,15-atten)
        asm.movea(4,0xFF000C);asm.movew_imm_ai(4,atten)
        asm.bra('music_drum_end')
    asm.label('music_drum_end')
    asm.w(0x141C) # Authored phrase/transition accent marker
    asm.w(0x141C) # Two reserved bytes keep 16-byte event alignment.
    asm.w(0x141C)
asm.label('music_event_end');asm.rts()

if INTERACTIVE:
    asm.label('fm_reset');fm_lab.reset(asm)
    asm.label('fm_draw');fm_lab.display(asm)
    asm.label('fm_controls');fm_lab.controls(asm)
asm.label('paint_sound')
fm_lab.read(asm,garden.BRIGHT);asm.bne('paint_bright')
program_voices(sakura.PATCHES,True);asm.rts()
asm.label('paint_bright')
program_voices(sakura.BRIGHT,True);asm.rts()
garden.emit(asm,play)
asm.append('show_music',SHOW_MUSIC)
if JUKEBOX:
    asm.append('brass_music',BRASS_MUSIC)
    asm.append('map_night_title',full_map(deck_maps[1] if DECK else night_cells))
asm.append('patterns',ALL_PATTERNS) # Keep approved title tiles; append menu and arrow tiles
asm.append('cram',CRAM)
asm.append('palette_static_colour',COLOUR_PALETTES[:128])
asm.append('palette_static_sprites',SPRITE_PALETTES[:128])
asm.append('palette_static_cool',FX_PALETTES['aurora'][:128])
for name,cell in [('title',title_cells),('vortex',VORTEX_MAP),('aurora',AURORA_MAP),('sprites',sprite_cells),('colour',colour_cells),('audio',audio_cells)]:
    if SCOPE and name=='audio':
        # Wrap the water strip into the next tile for the leftward ripple.
        scope_map=bytearray(full_map(cell))
        for y in (11,12):
            struct.pack_into('>H',scope_map,128*y+80,cell[y*40])
        asm.append('map_audio',scope_map)
        continue
    asm.append('map_'+name, b''.join(struct.pack('>H',v) for v in cell)
               if name in ('vortex','aurora') else full_map(cell, fill_edges=name=='colour'))
if PLAYBACK_PREVIEW:
    asm.append('map_music_title',full_map(deck_maps[0] if DECK else music_title_cells))
for name in ('vortex','aurora'):
    if not NEON or name!='aurora': asm.append('scroll_'+name,FX_SCROLLS[name])
    asm.append('palframes_'+name,FX_PALETTES[name])
asm.append('satframes_sprites',SPRITE_SAT_FRAMES)
asm.append('palframes_sprites',SPRITE_PALETTES)
if not NEON: asm.append('scroll_colour',COLOUR_SCROLLS)
asm.append('palframes_colour',COLOUR_PALETTES)

for level in range(1,BEND_LEVELS+1):
    asm.append('palette_bend_'+str(level),BEND_PALETTES[level])
    asm.append('scroll_bend_'+str(level),BEND_SCROLLS[level])
if BLAST:
    asm.append('show_intro_sky',afterburn.palette(False))
    asm.append('show_finale_sky',afterburn.palette(True))
    asm.append('road_map',road_map)
    asm.append('road_motion',afterburn.motion(car,lamps,traffic,flare,pulse=HIGHWAY,hills=SYNC,calm=INTERACTIVE))
    def dma_blob(label,data):
        # ROM-to-VRAM DMA cannot cross a 128 KiB source boundary.
        if asm.here()%0x20000+len(data)>0x20000:
            asm.data.extend(bytes(-asm.here()%0x20000))
        asm.append(label,data)
    dma_blob('road_tiles',road_tiles)
    if NEON:
        for name,(tiles,_) in art.items():
            dma_blob('tiles_'+name,tiles)
        for name,count in neon.POSES.items():
            controls=bytearray()
            for i in range(count):
                label=name+'_pose_'+str(i)
                dma_blob(label,neon.pose(name,i,pulse=MORPH,play=INTERACTIVE))
                address=asm.labels[label]//2
                regs=struct.pack('>3H',*(0x9500+256*j+((address>>(8*j))&255) for j in range(3)))
                controls.extend((regs+bytes(60))*((PHASES*2 if name=='aurora' else PHASES)//count))
            asm.append('scroll_'+name,controls)
    if INTERACTIVE: play.assets(FONT,blank_id,dma_blob)
    for pos,label,reg,length in dma_refs:
        addr=asm.labels[label]
        assert addr%2==0 and addr%0x20000+length<=0x20000
        asm.data[pos+1]=(addr>>(1+8*reg))&255
if SCOPE:
    asm.append('scope_tiles',scope_tiles)
    asm.append('scope_frames',scope_frames)
    asm.append('scope_palette',scope_palette)
    asm.append('scope_water',psg_scope.ripples())
if INTERACTIVE:
    asm.append('psg_lab_records',psg_lab.records())
    asm.append('psg_lab_labels',lab_labels)
    for label,table in lab_fields.items(): asm.append(label,table)
if SYNC:
    assert max(len(ALL_PATTERNS),len(road_tiles))<=1518*32
    asm.append('sunset_weather',afterburn.weather(False))
    asm.append('night_weather_data',afterburn.weather(True))
    asm.append('cat_orbit',pulse.glints())
    asm.append('shooting_stars',pulse.glints(True))
    asm.append('glint_tile',pulse.starlight())
    closing=[v for i in range(14) for v in (i,27-i)]
    asm.append('curtain_rows',b''.join(struct.pack('>I',0x40000003+(v<<23)) for v in reversed(closing)))
if DECK:
    asm.append('deck_tiles',deck_tiles)
    asm.append('deck_palette',deck_palette)
    asm.append('deck_lines',deck_lines)
    asm.append('deck_beats',deck_beats)
    for label,program in zip(('deck_brass','deck_night_data'),deck_programs):
        # Keep any fault-corrupted 11-bit tracker index within this table.
        asm.append(label,program.ljust(2048*16,b'\0'))
if INTERACTIVE:
    asm.append('sakura_track_music',fm_lab.indexed(sakura_track,show_pitch))
    asm.append('map_sakura_track_title',full_map(deck_maps[2]))
    asm.append('deck_sakura_track',deck_programs[2].ljust(32768,b'\0'))
    asm.append('credit',f'SAKURA06.MID - Nix McRetro. Demo Cart v{PLAYBACK_MODE}.'.encode('ascii'))
    for name,data in lab_data.items(): asm.append(name,data)
garden.assets(asm,FONT,sakura,fm_lab.indexed(sakura_track,show_pitch),
              spaced_header=PLAYBACK_MODE=='0.4.1')
print('payload',asm.here());rom=asm.final()
if DECK:
    assert len(rom)<=2**22
    payload_size=len(rom)
    rom.extend(bytes([255])*(2**22-len(rom)))
# Header is installed only after byte offsets/branches are fixed.
def put(start,stop,text):
    b=text.encode('ascii');assert len(b)<=stop-start
    rom[start:stop]=b.ljust(stop-start,b' ')
put(0x100,0x110,'SEGA MEGA DRIVE')
put(0x110,0x120,'(C) MCRETRO 2026')
title=(f'VRAMPAGE MD DEMO CART v{PLAYBACK_BETA_VERSION}' if PLAYBACK_PREVIEW
       else 'VRAMPAGE MD FX LAB V0.3.8 DEMOSCENE')
put(0x120,0x150,title)
put(0x150,0x180,title)
put(0x180,0x18E,'GM 00000000-00')
put(0x190,0x1A0,'J               ')
rom[0x1A0:0x1A8]=struct.pack('>II',0,len(rom)-1)
rom[0x1A8:0x1B0]=struct.pack('>II',0xFF0000,0xFFFFFF)
put(0x1F0,0x200,'JUE')
if len(rom)%2:rom+=b'\x00'
rom[0x1A4:0x1A8]=struct.pack('>I',len(rom)-1)
checksum=sum(struct.unpack_from('>H',rom,i)[0] for i in range(0x200,len(rom),2))&0xFFFF
rom[0x18E:0x190]=struct.pack('>H',checksum)
rom_name=(f'VRAMpage-MD-Demo-Cart-v{PLAYBACK_BETA_VERSION}.bin' if PLAYBACK_PREVIEW
      else 'VRAMpage-MD-Demo-Cart-v0.3.8-Hook-Preview.bin' if HOOK_PREVIEW
      else 'VRAMpage-MD-Demo-Cart-v0.3.8-Show.bin')
(OUT/rom_name).write_bytes(rom)
report={
 'romSize':len(rom),'checksum':f'{checksum:04X}',
 'show':{'totalSeconds':180,'playMode':'automatic after original menu idle',
         'manualMenu':True,'regionFrameRate':{'NTSC':60,'PAL':50},
         'originalPortraitAndLogo':True,'chromaControls':'A/B/C and START'},
 'music':{'original':True,'tempoBPM':SHOW_BPM,'eventsPerSecond':SHOW_EVENTS_PER_SECOND,
          'steps':SHOW_STEPS,'eventBytes':len(SHOW_MUSIC),'eventStrideBytes':SHOW_EVENT_BYTES,
          'musicLabPreview':HOOK_PREVIEW,'ymLogicalSlotOffsets':list(YM_OPERATOR_OFFSETS),
          'pitchFormula':'YM2612 FNUM = Hz * 144 * 2^(21-BLOCK) / clock',
          'scenes':list(SHOW_SCENES),'lengthSeconds':SHOW_STEPS//SHOW_EVENTS_PER_SECOND,
          'tonality':'major','percussion':['kick','snare','hat','fill'],
          'character':'original scored brass-led ska-punk instrumental',
          'scoreStructure':('100-event original hook audition' if HOOK_PREVIEW else 'ten written musical sections, independent of visual scenes'),
          'writtenSongForm':[(name,steps) for name,steps,_ in SHOW_FORM],
          'keyCentre':'A major / F-sharp minor',
          'heldNoteMarker':255,
          'harmonies':['A','D','E','F#m','Bm'],
          'fmChannels':[0,1,2,3,4,5],'psgNoise':not PLAYBACK_PREVIEW,'patches':[x[0] for x in SHOW_PATCHES],
          'psgDrumAttenuation':{n:a for n,_,a in PSG_DRUMS},
          'psgVblankDecay':True,
          'fmPatchEnvelopeModel':'per-operator AR/D1R/D2R/SL-RR',
          'fmAlgorithms':[patch[1]&7 for patch in SHOW_PATCHES],
          'fmPatchOperators':{name:[list(op) for op in ops] for name,_,ops in SHOW_PATCHES}},
 'sha256':hashlib.sha256(rom).hexdigest(), 'baseKitSHA256':APPROVED_KIT_SHA256,
 'patternTiles':SPRITE_TILE_BASE+SPRITE_TILE_COUNT,'patternBytes':len(ALL_PATTERNS),
 'spriteCount':SPRITE_COUNT,'spriteTileBase':SPRITE_TILE_BASE,'spritePhases':SPRITE_PHASES,
 'spriteSatBytes':len(SPRITE_SAT_FRAMES),'spritePaletteBytes':len(SPRITE_PALETTES),
 'colourPaletteBytes':len(COLOUR_PALETTES),'colourScrollBytes':len(COLOUR_SCROLLS),
 'planeA':0xC000,'planeB':0xE000,'spriteTable':0xF400,'hscrollTable':0xF800,
 'phases':PHASES,'hscrollEntriesPerFrame':30,'hscrollAutoincrement':32,
 'paletteWordsPerFrame':64,'tileMaps':['title','vortex','aurora','sprites','colour','audio'],
 'titleSecondsNTSC':round(10*59.92),'titleSecondsPAL':500,
 'loopScenes':['title','vortex','aurora','sprites','colour','audio'],
 'menuChoices':list(CHOICES),
 'interactiveBend':{'scene':'colour','buttons':{'A':'cycle 0,1,2,3','B':'clean reset','C':'maximum','START':'return to menu'},
  'levels':BEND_LEVELS,'cramBank':1,'cramWordsPerFrame':16,'hscrollRows':BEND_SCROLL_ROWS,
  'hscrollWordsPerFrame':BEND_SCROLL_ROWS,'attractMode':'unmodified unless a player intervenes'},'input':{'up':'previous','left':'previous','down':'next','right':'next','start':'launch or return','A':'launch','B':'launch','C':'launch'},
 'autoAttractIdleNTSCFrames':600,'autoAttractIdlePALFrames':500,
 'cursorTile':ARROW_ID,'uiPatternTiles':len(extra_patterns),
 'assetSHA256':{'title_patterns.bin':hashlib.sha256(PATTERNS).hexdigest(),
                'title_tilemap_viewport.bin':hashlib.sha256(TILEMAP).hexdigest(),
                'title_cram.bin':hashlib.sha256(CRAM).hexdigest()},
 'labelOffsets':{n:hex(addr) for n,addr in asm.labels.items() if n in
                 ['start','whole_demo','poll_buttons','run_vortex','run_aurora','patterns','cram','map_title','scroll_vortex','scroll_aurora']},
 'restrictions':(['Experimental 20-second audition; not an approved built-in cartridge'] if HOOK_PREVIEW else
                 ['Full v0.3.8 approved by the owner on 30 October 2026; see site/cartridges.json'])+[
                 'Rom build and source-based previews are not proof of emulator boot',
                 'Intended hardware scrolling and CRAM writes require Genesis Plus GX validation',
                 'Historical public v0.5.0 unchanged; future builds may autoload this verified original cartridge',
                 '68000 drives YM2612 while Z80 stays halted in this cartridge']}
if PLAYBACK_PREVIEW:
    report['betaVersion']=PLAYBACK_BETA_VERSION
    report['romFile']=rom_name
    report['show']['playMode']='FM starts at boot; visuals start after menu idle'
    report['music']['psgVblankDecay']=False
    report['music']['percussion']=[]
    report['restrictions'][0]=('Local title preview only' if POLISHED else
                               'Lettered playback build; distribution identity is recorded in site/cartridges.json')
if NIGHT_DRIVE:
    report['music'].update(character='Night Drive',tonality='minor',keyCentre='D minor',
        harmonies=list(night_drive.CHORDS),percussion=['FM kick','FM snare'],
        psgDrumAttenuation={},scoreStructure='90 bars, 16 rows per bar',
        writtenSongForm=[(name,bars*16) for name,bars in night_drive.FORM])
    report['restrictions'][0]='Local soundtrack audition only'
if JUKEBOX:
    music=report['music']
    music['defaultTrack']='Brass Transit'
    music['tracks']={'Night Drive':{k:music.pop(k) for k in (
        'character','tonality','keyCentre','harmonies','writtenSongForm','patches',
        'fmAlgorithms','fmPatchOperators')}}
    music['tracks']['Brass Transit']=dict(keyCentre='Bb major',
        writtenSongForm=[(name,32 if name=='tag' else 128) for name in brass_transit.FORM],
        patches=[p[0] for p in brass_transit.PATCHES],
        fmAlgorithms=[p[1]&7 for p in brass_transit.PATCHES],
        fmPatchOperators={name:ops for name,_,ops in brass_transit.PATCHES})
if BLAST:
    assert len(rom)<=(4096 if DECK else 1024 if NEON else 512)*1024
    report['music']['scenes']=[('Afterburn',20),*SHOW_SCENES[1:-1],('Afterburn Night',25)]
    report['loopScenes']=['afterburn','vortex','aurora','sprites','colour','afterburn-night']
    report['afterburn']=dict(frames=afterburn.FRAMES,scrollLines=afterburn.HEIGHT,
        patternBytes=len(road_tiles),sprites=afterburn.SPRITES)
    report['restrictions'][0]='Local Afterburn preview only'
if NEON:
    report['music']['scenes']=[('Afterburn',20),*zip(CHOICES[:4],(30,30,35,40)),('Afterburn Night',25)]
    report['loopScenes']=['afterburn','tunnel','cat','sprites','prism','afterburn-night']
    report['restrictions'][0]='Local PSG scope preview only' if SCOPE else 'Local Neon preview only'
if DECK:
    if SYNC:
        report['music']['scenes']=[('Afterburn',20),*zip(CHOICES[:4],(v for _,v in visual_times)),('Afterburn Night',finale_time)]
    report['payloadBytes']=payload_size
if INTERACTIVE:
    report['show'].update(takeover='A/B/C during a visual, Start exits',service='A+B+C+Start')
    report['music'].update(psgModes=psg_lab.MODES,tempoRangeBPM=[60,180],phraseRows=32)
    report['restrictions'][0]=f'32 Mbit Demo Cart v{PLAYBACK_MODE}'
(OUT/'rom_report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['romSize','checksum','sha256','patternTiles','loopScenes']},indent=2))
