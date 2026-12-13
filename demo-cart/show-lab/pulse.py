"""Pulse Deck: render score events on the Mega Drive's 40-column plane A."""
import struct
from neon import packed

BRASS = ('TRUMPET','BRASS','UPRIGHT','STROKE','KICK','SNARE')
NIGHT = ('GLASS','TINES','BASS','VELVET','KICK','SNARE')
PALETTE = (0x000,0x200,0x420,0x842,0xea2,0xee6,0xeec,0xeee,
           0x60a,0x82e,0xa6e,0xaee,0x6ae,0x26e,0x4e6,0x8e0)
ROWS = range(7,23,3)
WIDTH = 26


def assets(font, pitch, brass, night, sakura_track):
    tiles = {}

    def record(p,x,y):
        data = packed(p,x,y)
        return tiles.setdefault(data,len(tiles))

    def panel(title, names, accent):
        p = [bytearray([1])*320 for _ in range(224)]

        def rect(x,y,w,h,c):
            for row in p[y:y+h]:
                row[x:x+w] = bytes([c])*w

        def text(x,y,s,c,scale=1):
            for ch in s:
                for j,row in enumerate(font[ch]):
                    for i,bit in enumerate(row):
                        if bit=='1':
                            rect(x+i*scale,y+j*scale,scale,scale,c)
                x += 6*scale

        for i in range(6):
            rect(14+i*4,9,2,8,accent if i%2 else 7)
        text(44,10,'YM2612   /   FM MUSIC LOOP',6)
        text(257,10,'120 BPM',11)
        text(14,24,title,7,2)
        for i,(row,name) in enumerate(zip(ROWS,names)):
            y = row*8
            rect(12,y-6,296,20,2)
            rect(12,y-6,3,20,accent if i<4 else 12)
            text(20,y,'0'+str(i+1),accent)
            text(39,y,name,7)
        text(14,192,'VOICE',5)
        text(112,192,'KEY ACTIVITY',5)
        text(217,192,'LOW        HIGH',11)
        rect(12,204,296,1,3)
        text(14,210,'LEFT/RIGHT  TRACK',6)
        text(223,210,'START  RETURN',7)
        return [record(p,x,y) for y in range(0,224,8) for x in range(0,320,8)]

    maps = (panel('BRASS TRANSIT',BRASS,5),panel('NIGHT DRIVE',NIGHT,10),panel('SAKURA06.MID',('REED','PLUCK','BASS','STRINGS','KICK','SNARE'),12))
    notes = {pitch(i):i for i in range(12,108)}
    strips = {}

    # One lit position per sixteenth note, grouped into quarter notes.
    beats = bytearray()
    for step in range(16):
        for i in range(16):
            c = 11 if step==i else 5 if i%4==0 else 3
            cell = [bytearray([1])*8 for _ in range(8)]
            for j in range(0 if i==step else 2,8):
                cell[j][:6] = bytes([c])*6
            beats.extend(struct.pack('>H',record(cell,0,0)))

    def strip(level,key,kind):
        # Instrument silhouettes light up on note attacks.
        icons = (
            (0x0018,0x0038,0x0578,0x3ff8,0x0578,0x07b8,0x0018,0),
            (0,0x1ff8,0x15a8,0x15a8,0x15a8,0x1ff8,0x1248,0),
            (0x0006,0x000e,0x0038,0x04e0,0x0fc0,0x1b80,0x1f00,0x0e00),
            (0,0x0780,0x0840,0x1020,0x1320,0x0840,0x0780,0),
            (0x0010,0x0040,0x0100,0x1ff8,0x1248,0x1248,0x1ff8,0),
        )
        p = [bytearray([2])*(WIDTH*8) for _ in range(8)]
        for y in range(8):
            for x in range(16):
                if icons[kind][y] & (0x8000>>x):
                    p[y][x] = 7 if level==12 else 5 if level else 3
            for j in range(12):
                c = (5 if j<7 else 12 if j<10 else 9) if j<level else 3
                x = 16+j*8
                p[y][x:x+6] = bytes([c if y else 7 if j<level else 3])*6
            for j in range(22):
                x = 120+j*4
                if j==key or y in (3,4):
                    p[y][x:x+3] = bytes([11 if j==key else 3])*3
        return struct.pack('>26H',*(record(p,x,0) for x in range(0,208,8)))

    def program(score,kinds):
        events = bytearray()
        levels = [0]*6
        keys = [-1]*6
        for row in range(0,len(score),16):
            offsets = []
            for ch in range(6):
                i = row+2*ch
                pair = tuple(score[i:i+2])
                if pair[0]==255:
                    levels[ch] = max(5,levels[ch]-2)
                elif pair[0]:
                    levels[ch] = 12
                    keys[ch] = max(0,min(21,(notes[pair]-20)//3))
                else:
                    levels[ch] = max(0,levels[ch]-5)
                    keys[ch] = -1
                state = levels[ch],keys[ch],kinds[ch]
                if state not in strips:
                    strips[state] = strip(*state)
                offsets.append(list(strips).index(state)*WIDTH*2)
            events.extend(struct.pack('>7H2x',*offsets,32*((row//(32 if score is sakura_track else 16))%16)))
        return events

    sequences = program(brass,(0,0,2,2,3,4)),program(night,(1,1,2,1,3,4)),program(sakura_track,(0,1,2,1,3,4))
    lines = b''.join(strips.values())
    assert len(lines)<32768 and len(tiles)<1024
    return maps,b''.join(tiles),struct.pack('>64H',*(PALETTE*4)),lines,sequences,beats


def starlight():
    # Four-point glint in tile 1534, just below the shutter pattern.
    return packed([bytes.fromhex(row) for row in (
        '00 00 00 04 00 00 00 00','00 00 00 08 00 00 00 00',
        '00 00 08 0c 08 00 00 00','04 08 0c 0f 0c 08 04 00',
        '00 00 08 0c 08 00 00 00','00 00 00 08 00 00 00 00',
        '00 00 00 04 00 00 00 00','00 00 00 00 00 00 00 00')],0,0)


def glints(skyline=False):
    from math import cos, sin, tau
    frames=bytearray()
    for f in reversed(range(256)):
        for i in range(8):
            angle=tau*(i/8+f/256)
            if skyline:
                # Two diagonal shooting stars with trailing sparks.
                t=(f+106*(i//4)-2*(i%4))%256
                x,y=(268-3*t-123*(i//4),t-10) if t<49 else (-16,-16)
            else:
                radius=100+6*sin(3*angle+i)
                x=round(156+radius*cos(angle))
                y=round(108+radius*sin(angle))
            frames.extend(struct.pack('>4H',128+y,(i+1)%8,1534,128+x))
    return frames
