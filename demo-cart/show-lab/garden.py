"""Native scene and performance controls for the private Sakura 06 audition."""
import math
import random
import struct
from fm_lab import read,put
from interactive import A,B,C,LEFT,RIGHT,UP,DOWN,START
import neon

BRIGHT,EXTRA,VIEW,WIND,DENSITY,POS,SEASON,DRIFT=range(0xff0800,0xff0810,2)
INDEX=0xff0002
TRACK=0xff0014
ROWS=1632

def offset(a,label,stride,reg=2):
    read(a,INDEX)
    a.subq(0);a.andiw(0,2047)
    a.w(0xc0fc);a.w(stride)
    a.movea_ref(reg,label);a.w(0xd1c0+(reg<<9)) # ADDA.L

def dynamics(a,ch,bank):
    # A4 is already on the stack. D2 holds the pitch. Only touch carriers.
    end='no_velocity'+str(ch)
    read(a,TRACK);a.cmpiw(0,2);a.bne(end)
    read(a,INDEX);a.subq(0);a.andiw(0,2047)
    read(a,BRIGHT,1);a.beq(end+'_warm')
    a.addiw(0,2048)
    a.label(end+'_warm')
    a.w(0xc0fc);a.w(12)
    a.movea_ref(4,'levels');a.w(0xd9c0)
    for j,slot in enumerate((8,12)):
        a.moveq(1,0);a.w(0x122c);a.w(2*ch+j)
        a.moveq(0,0x40+slot+ch%3);a.bsr(bank)
    a.label(end)

def psg(a):
    read(a,EXTRA,1);a.beq('no_psg')
    a.w(0x2f00) # preserve score offset
    offset(a,'accompaniment',10,4)
    for _ in range(10):a.w(0x1a9c) # MOVE.B (A4)+,(A5)
    a.w(0x201f)
    a.label('no_psg')

def silence(a):
    for level in (159,191,223,255):a.moveb_imm_ai(5,level)

def emit(a,p):
    def upload(addr,label,words):
        a.movel_imm_ai(0,addr);a.movea_ref(2,label)
        a.movew_imm_d(0,words-1);a.bsr('copy_words')
    def copy(addr,n):
        a.movel_imm_ai(0,addr);a.movew_imm_d(0,n-1);a.bsr('copy_words')
    a.label('garden_start')
    a.bsr('music_stop');a.bsr('fm_reset')
    for addr,val in ((TRACK,2),(VIEW,0),(BRIGHT,0),(EXTRA,0),(DENSITY,1),(WIND,1),(POS,0),(DRIFT,0)):
        p.put(addr,val)
    a.bsr('disable_display')
    a.movel_imm_ai(0,0x60000003);a.movew_imm_d(0,2047)
    a.label('garden_blank');a.movew_imm_ai(1,1444);a.dbra(0,'garden_blank')
    a.bsr('garden_load');a.bsr('music_start')
    a.label('garden_tick')
    a.bsr('wait_vblank')
    read(a,VIEW);a.cmpiw(0,4);a.beq('roll_frame')
    a.tstw(0);a.bne('pinned_sky')
    offset(a,'season',2)
    a.movew_ai_d(2,0);a.bra('sky_ready')
    a.label('pinned_sky');a.subq(0);a.lslw(0,5)
    a.label('sky_ready');put(a,SEASON);a.lslw(0,7)
    a.movea_ref(2,'garden_colors');a.w(0xd4c0);copy(0xc0000000,64)
    read(a,POS);a.andiw(0,255);a.w(0xc0fc);a.w(5*64)
    a.movea_ref(2,'petals');a.w(0xd5c0);copy(0x74000003,160)
    read(a,DRIFT);a.andiw(0,255);a.w(0xc0fc);a.w(80)
    a.movea_ref(2,'drift_x');a.w(0xd5c0)
    a.movew_imm_ai(0,0x8f08);copy(0x74060003,40);a.movew_imm_ai(0,0x8f02)
    for i,count in enumerate((10,24,40)):
        with p.when(DENSITY,i):
            a.movel_imm_ai(0,0x74000003+((8*count-6)<<16))
            a.movew_imm_ai(1,0)
    read(a,POS);a.andiw(0,127);a.w(0xc0fc);a.w(224*2)
    a.movea_ref(2,'ripples');a.w(0xd5c0)
    a.movew_imm_ai(0,0x8f04);copy(0x78000003,224);a.movew_imm_ai(0,0x8f02)
    read(a,POS);a.addq(0,1);put(a,POS)
    read(a,DRIFT);read(a,WIND,1);a.addw(1,1);a.subq(1);a.addw(1,0)
    read(a,INDEX,2);a.andiw(2,7);a.cmpiw(2,1);a.bne('no_gust')
    a.addw(1,0)
    a.label('no_gust');put(a,DRIFT)
    a.bra('garden_input')
    a.label('roll_frame')
    for addr,x,options in ((BRIGHT,2,("warm","bright")),(EXTRA,22,("fm","plus"))):
        for index,label in enumerate(options):
            with p.when(addr,index):upload(0x40000003+((24*64+x)<<17),"status_"+label,10)
    # Keyboard and 12 upcoming rows of the score. Only write on a music event.
    read(a,INDEX);a.w(0xb046);a.beq('garden_input')
    a.movew_d_d(0,6)
    read(a,EXTRA);a.beq('roll_fm')
    offset(a,'keys_plus',144);a.bra('keys_ready')
    a.label('roll_fm');offset(a,'keys',144)
    a.label('keys_ready')
    for y in (19,20):copy(0x40040003+(y<<23),36)
    read(a,EXTRA);a.beq('notes_fm')
    offset(a,'notes_plus',72);a.bra('notes_ready')
    a.label('notes_fm');offset(a,'notes',72)
    a.label('notes_ready')
    for y in range(18,6,-1):copy(0x40040003+(y<<23),36)
    a.label('garden_input')
    a.bsr('poll_buttons')
    with p.key(START):
        silence(a);p.put(EXTRA,0)
        a.bsr('disable_display');a.bsr('load_pattern');a.bsr('clear_plane_b')
        a.bra('whole_demo')
    with p.key(LEFT):p.put(WIND,0)
    with p.key(RIGHT):p.put(WIND,1)
    p.adjust(DENSITY,0,2,DOWN,UP,held=False)
    with p.key(B):
        p.cycle(BRIGHT,2);a.bsr('paint_sound')
    with p.key(C):
        p.cycle(EXTRA,2);silence(a)
        with p.when(EXTRA):a.moveb_imm_ai(5,0xe5)
        a.moveq(6,-1)
    with p.key(A):
        p.cycle(VIEW,5)
        read(a,VIEW);a.beq('new_view')
        a.cmpiw(0,4);a.bne('view_done')
        a.label('new_view');a.bsr('garden_load');a.moveq(6,-1)
        a.label('view_done')
    a.bra('garden_tick')
    a.label('garden_load')
    a.bsr('disable_display');a.bsr('clear_sprites');a.bsr('clear_hscroll')
    a.movel_imm_ai(0,0x40000010);a.movew_imm_ai(1,0)
    read(a,VIEW);a.cmpiw(0,4);a.beq('load_roll')
    a.movew_imm_ai(0,0x8b03)
    upload(0x40000000,'garden_tiles',1445*16)
    upload(0x75400002,'petal_tiles',16*8) # tile 1450
    upload(0x40000003,'garden_map',2048)
    upload(0xc0000000,'garden_colors',64)
    a.bra('garden_loaded')
    a.label('load_roll')
    a.movew_imm_ai(0,0x8b00)
    upload(0x40000000,'roll_tiles',1024*16)
    upload(0x40000003,'roll_map',2048)
    upload(0xc0000000,'roll_colors',64)
    a.label('garden_loaded');a.bsr('enable_display');a.rts()

def accompaniment(data):
    out=bytearray()
    last=[0]*3
    for i in range(ROWS):
        for k in range(3):
            n=data[4*i+k]
            if n!=255:last[k]=n
            freq=440*2**((last[k]-69)/12)
            div=min(1023,round(3579545/(32*freq)))
            out.extend((128+32*k+(div&15),div>>4,144+32*k+(10+k if last[k] else 15)))
        atten=data[4*i+3]
        out.append(240+atten)
    return out.ljust(2048*10,b'\xff')

def levels(s):
    out=bytearray()
    for patches in (s.PATCHES,s.BRIGHT):
        for i in range(2048):
            for k,(_,alg,ops) in enumerate(patches):
                v=s.VELOCITY[i*8+k] if i<ROWS else 0
                for j in (1,3):
                    delta=round((98-v)/5) if v else 0
                    out.append(max(4,min(127,ops[j][1]+delta)))
    return out

def scenery(a):
    import blossom
    tiles,cells,pals=blossom.assets()
    assert len(tiles)<=1440*32
    a.append('garden_tiles',tiles.ljust(1445*32,b'\0'))
    a.append('garden_map',cells)
    inks=[struct.unpack('>64H',p) for p in pals]
    colors=bytearray()
    for i in range(96):
        level=i//32
        for x,y in zip(inks[level],inks[(level+1)%3]):
            def interp(shift):
                u=(x>>shift)&7;v=(y>>shift)&7
                return round(u+(v-u)*(i%32)/32)<<shift
            colors.extend(struct.pack('>H',sum(map(interp,(1,5,9)))))
    a.append('garden_colors',colors)
    def season(i):
        t=(i%ROWS)/ROWS
        if t<.17:return 0
        if t<.42:return round((t-.17)*128)
        if t<.50:return 32
        if t<.75:return round(32+(t-.5)*128)
        if t<.9:return 64
        return round(64+(t-.9)*320)%96
    a.append('season',struct.pack('>2048H',*(season(i) for i in range(2048))))
    ripple=bytearray()
    for f in range(128):
        t=math.tau*f/128
        for y in range(224):
            sway=(2*math.sin(t)*max(0,1-y/56) if y<144 else
                  (math.sin(y*0.71+2*t)+math.sin(y*1.81-3*t))*min(1,(y-144)/8)*min(1,max(0,(176-y)/6))*2)
            ripple.extend(struct.pack('>H',round(sway)&1023))
    a.append('ripples',ripple)
    flakes=bytearray()
    for frame in range(8):
        p=[bytearray(8) for _ in range(8)]
        theta=math.tau*frame/8
        for y in range(8):
            for x in range(8):
                dx,dy=x-3.5,y-3.5
                u=dx*math.cos(theta)+dy*math.sin(theta)
                v=dy*math.cos(theta)-dx*math.sin(theta)
                if (u/3)**2+(v/(1+abs(math.cos(theta))))**2<1:
                    p[y][x]=15 if v<-.3 else 14
        flakes.extend(neon.packed(p,0,0))
    a.append('petal_tiles',flakes)
    rng=random.Random(0x2612)
    seeds=[(rng.randrange(336),rng.randrange(240),rng.random()*math.tau) for _ in range(40)]
    sat=bytearray();drift=bytearray()
    for f in range(256):
        t=math.tau*f/256
        for j,(x,y,phase) in enumerate(seeds):
            flutter=math.sin(t*3+phase)
            sx=round(x+336*f/256+15*flutter+7*math.sin(t*2))%336-8
            drift.extend(struct.pack('>H',128+sx))
            sy=round(y+240*f/256+8*math.cos(phase+t*4))%240-8
            sat.extend(struct.pack('>4H',128+sy,(j+1)%40,0xe000+1450+((f//5+j)%8),128+sx))
    a.append('petals',sat)
    a.append('drift_x',drift)

def piano(a,font,s,score,*,spaced_header=False):
    from afterburn import colours
    palette=colours('001 012 123 234 456 777 567 756 735 762 377 176 437 647 775 527')
    a.append('roll_colors',struct.pack('>64H',*(palette*4)))
    tiles={}
    def tile(p,x=0,y=0):
        return tiles.setdefault(neon.packed(p,x,y),len(tiles))
    bg=[bytearray([1])*320 for _ in range(224)]
    def text(x,y,string,c,scale=1):
        for ch in string:
            for j,line in enumerate(font[ch]):
                for i,b in enumerate(line):
                    if b=='1':
                        for k in range(scale):
                            bg[y+j*scale+k][x+i*scale:x+(i+1)*scale]=bytes([c])*scale
            x+=6*scale
    text(16,10,'SAKURA06.MID',5,2)
    if spaced_header:
        # 2x title ends before x=160. Reserve 14 clear pixels before the subtitle.
        text(174,12,'PIANO ROLL / 144 BPM',10)
    else:
        text(158,12,'PIANO ROLL   /   144 BPM',10)  # Preserve historical ROM bytes.
    text(16,36,'REED   PLUCK   BASS   STRINGS   KICK   SNARE',5)
    for x,w,c in zip((16,58,106,148,208,250),(27,32,26,43,25,32),range(7,13)):
        for y in (47,48):bg[y][x:x+w]=bytes([c])*w
    for k in range(6):text(16+k*48,173,'C'+str(1+k),6)
    text(16,205,'A  VIEW     B  TONE     C  PSG     START  MENU',5)
    cells=[0]*2048
    for y in range(28):
        for x in range(40):cells[y*64+x]=tile(bg,x*8,y*8)
    a.append('roll_map',struct.pack('>2048H',*cells))
    from functools import lru_cache
    @lru_cache(None)
    def pair(x,c,d,k):
        p=[bytearray([1])*8 for _ in range(8)]
        for j,colour in enumerate((c,d)):
            note=(x*2+j)%12
            black=note in (1,3,6,8,10)
            for y in range(8):
                t=j*4
                if k<2:
                    key=colour or (2 if black and (k==0 or y<2) else 5)
                    p[y][t:t+3]=bytes([key])*3
                else:
                    p[y][t:t+3]=bytes([colour or (1 if black else 2)])*3
                    if not note:p[y][t]=colour or 3
        return tile(p)
    for plus in (False,True):
        rows,keys=bytearray(),bytearray()
        active=[0]*9
        for i in range(ROWS):
            lanes=[0]*72
            for j in reversed(range(9 if plus else 6)):
                if j<6:
                    note=int.from_bytes(score[8*i+j:8*i+j+1],'big')
                else:note=s.PERCUSSION[4*i+j-6]
                if note!=255:active[j]=note
                if 24<=active[j]<=95:
                    lanes[active[j]-24]=7+j
            for k in range(3):
                data=struct.pack('>36H',*(pair(x%6,*lanes[2*x:2*x+2],k) for x in range(36)))
                (keys if k<2 else rows).extend(data)
        suffix='_plus' if plus else ''
        a.append('keys'+suffix,keys.ljust(2048*144,b'\0'))
        a.append('notes'+suffix,(rows+rows[:12*72]).ljust(2060*72,b'\0'))
    # Four indicators for quick A/B comparisons.
    for name,title in (('warm','WARM'),('bright','BRIGHT'),('fm','FM ONLY'),('plus','FM AND PSG')):
        bg[:]=[bytearray([1])*320 for _ in range(224)]
        text(0,0,title,10 if name in ('warm','fm') else 7)
        a.append('status_'+name,struct.pack('>10H',*(tile(bg,x*8,0) for x in range(10))))
    assert len(tiles)<=1024,len(tiles)
    a.append('roll_tiles',b''.join(tiles).ljust(1024*32,b'\0'))

def assets(a,font,s,track,*,spaced_header=False):
    a.append('levels',levels(s))
    a.append('accompaniment',accompaniment(s.PERCUSSION))
    scenery(a)
    piano(a,font,s,track,spaced_header=spaced_header)
