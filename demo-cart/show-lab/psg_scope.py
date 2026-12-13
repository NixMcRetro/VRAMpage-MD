"""Midnight Signal. One 256-byte tilemap record per pair of PSG sweep steps."""
from math import isqrt, sin, tau
from random import Random
import struct

from neon import packed

# Mega Drive CRAM, 0BGR
INK = (0x000,0x200,0x402,0x604,0x808,0x80e,0x46e,0x8ce,
       0x420,0x840,0xe80,0xec0,0xee8,0xeee,0x24e,0xa6c)


# Three rows of trace and a separate row of indicator segments.
ROWS = (16,17,18,21)


def ripples():
    # 32 phases, 16 scanlines at y=88..103. Keep both shoreline rows still.
    return b''.join(struct.pack('>h', 0 if y<2 else round(3*sin(tau*i/32+y)-3))
                    for i in range(32) for y in range(16))


def assets(font):
    rng = Random(5)
    p = [bytearray([1])*320 for _ in range(224)]

    def box(x,y,w,h,c):
        for row in p[y:y+h]:
            row[x:x+w] = bytes([c])*w

    def text(x,y,s,c,scale=1):
        for ch in s:
            for j,row in enumerate(font[ch]):
                for i,bit in enumerate(row):
                    if bit=='1':
                        box(x+i*scale,y+j*scale,scale,scale,c)
            x += 6*scale

    # Striped sunset, skyline and reflections.
    for y in range(104):
        box(0,y,320,1,1+y//26)
    for _ in range(92):
        x,y = rng.randrange(320),rng.randrange(65)
        if y<34 and (x<70 or x>230): continue
        p[y][x] = rng.choice((9,10,12,15))
    for y in range(18,95):
        w = isqrt(38**2-(y-56)**2)
        if y<47 or y%7>=(y-40)//14:
            box(160-w,y,w*2,1,7-(y-18)//26)
    for x in range(0,320,10):
        y = rng.randrange(39,71)+max(0,24-abs(x-160)//2)
        box(x,y,10,90-y,1)
        box(x,y,9,1,5)
        if x%40==0:
            box(x+4,y-13,1,13,1)
            p[y-13][x+4]=7
        for j in range(y+3,89,4):
            for i in (2,6):
                box(x+i,j,2,1,rng.choice((2,2,3,10,6)))
    for y in range(90,104):
        box(0,y,320,1,3)
        for _ in range(14):
            x=rng.randrange(309)
            box(x,y,rng.randrange(2,11),1,6 if abs(x-160)<32 else 4)
    text(12,10,'PSG',13,3)
    text(238,10,'TONE 1',12,2)
    for inset,c in ((0,10),(2,8),(4,1)):
        box(18+inset,106+inset,284-2*inset,84-2*inset,c)
    text(32,113,'PULSE',12)
    text(32,159,'PERIOD',15)
    text(268,159,'MAX',6)
    text(32,201,'SQUARE WAVE',11)
    text(212,201,'START  RETURN',13)

    tiles = {}
    def tile(pixels,x,y):
        data=packed(pixels,x,y)
        return tiles.setdefault(data,len(tiles))

    cells=[tile(p,x,y) for y in range(0,224,8) for x in range(0,320,8)]
    frames=bytearray()
    for step in range(32):
        # Illustrate the programmed period, not sampled audio. At divider
        # zero the tone is above the display range. Cap the trace density.
        trace = [bytearray([1])*256 for _ in range(32)]
        for x in range(256):
            for y in range(24):
                if x%16==0 or y%8==4:
                    trace[y][x]=8
            level = 3 if (x+step*4)//(5+step)%2 else 20
            lo,hi=sorted((level,prev if x else level))
            for y in range(lo-2,hi+3):
                trace[y][x]=11 if lo-1<=y<=hi+1 else 9
            for y in range(lo,hi+1):
                trace[y][x]=13
            prev=level
            for y in range(27,32):
                trace[y][x]=1 if x%8==7 else (6 if x//8==step else 10 if x//8<step else 8)
        for y in range(0,32,8):
            for x in range(0,256,8):
                frames.extend(struct.pack('>H',tile(trace,x,y)))
    for i,row in enumerate(ROWS):
        cells[row*40+4:row*40+36]=struct.unpack_from('>32H',frames,i*64)
    return b''.join(tiles),cells,struct.pack('>64H',*(INK*4)),frames
