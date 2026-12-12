"""Afterburn: 512-pixel wraparound skyline, raster highway and hardware sprites."""
import math
import random
import struct

FRAMES = 384
HEIGHT = 224
HORIZON = 104
SPRITES = 14
WORDS = HEIGHT + 16 + SPRITES*4


def colours(s):
    # Three digits are the red, green and blue DAC levels.
    return [2*int(r)+32*int(g)+512*int(b) for r,g,b in s.split()]


def palette(night):
    sky = ('001 002 012 013 024 035 046 057 067 277 477 677 777 467 437 777'
           if night else '102 203 304 405 514 623 733 742 752 763 774 776 777 536 757 777')
    city = ('001 012 023 034 013 025 046 057 177 567 777 315 637 606 737 777'
            if night else '001 102 213 324 435 536 636 745 764 777 777 205 427 703 737 777')
    car = '000 001 112 224 346 577 777 301 501 702 724 755 740 770 067 147'
    return struct.pack('>48H', *colours(sky+' '+city+' '+car))


def assets(blank):
    rng = random.Random(68000)
    image = [bytearray(512) for _ in range(HEIGHT)]

    def line(y, x, end, colour):
        image[y][x:end] = bytes([colour])*(end-x)

    for y in range(64):
        line(y,0,512,1+y//8)
    for _ in range(100):
        x,y = rng.randrange(512),rng.randrange(56)
        image[y][x] = rng.choice((13,14,15))
    for y in range(16,64):
        radius = int(math.sqrt(37**2-(y-53)**2))
        if y<40 or (y-40)%6>=(y-40)//9+1:
            line(y,256-radius,257+radius,12-(y-16)//13)
    for y in range(64,HORIZON):
        line(y,0,512,8)
    # Three silhouettes, including radio spires and lit office floors.
    for layer in range(3):
        x = 0
        while x<512:
            w = min(512-x,rng.randrange(7,23))
            top = rng.randrange(65+layer*10,83+layer*10)
            for y in range(top,HORIZON):
                line(y,x,x+w, (4,2,1)[layer])
                image[y][x] = (6,5,3)[layer]
                if (y-top)%3==1:
                    for u in range(x+2,x+w-1,3):
                        if rng.random()<0.45:
                            line(y,u,u+2,rng.choice((3,5,7,8,12,14)))
            if top>70 and rng.random()<0.4:
                for y in range(top-5,top):
                    image[y][x+w//2]=2
                image[top-6][x+w//2]=13
            x += w
    for y in range(99,104):
        line(y,0,512,(1,7,2,1,9)[y-99])

    for y in range(HORIZON,HEIGHT):
        z = y-HORIZON+1
        phase = int(2650/(z+6))%8
        for x in range(512):
            d = abs(x-256)
            c = 1
            if d < z*1.72:
                c = 2 if d < z*1.46 else 3
                if abs(d-z*0.55)<max(0.6,z*0.025):
                    c = 8+phase
                elif abs(d-z*1.42)<max(0.6,z*0.016):
                    c = 5
                elif d>z*1.52:
                    c = 8+phase
            elif d < z*1.77:
                c = 7
            elif int(d/z*24)%8==0:
                c = 4
            elif phase==0:
                c = 6
            image[y][x]=c

    tiles = []
    ids = {}
    cells = []
    def tile(bitmap,x,y):
        return bytes((row[u]<<4)|row[u+1] for row in bitmap[y:y+8] for u in range(x,x+8,2))

    for y in range(0,HEIGHT,8):
        bank = 0 if y<64 else 1 if y<HORIZON else 3
        for x in range(0,512,8):
            data=tile(image,x,y)
            if data not in ids:
                if len(tiles)==blank: tiles.append(bytes(32))
                ids[data]=len(tiles)
                tiles.append(data)
            cells.append(bank<<13|ids[data])
    cells.extend([blank]*(2048-len(cells)))

    # Draw half the car, then mirror it with the sprite flip bit.
    body = [bytearray(32) for _ in range(32)]
    for y in range(32):
        for x in range(32):
            c=0
            if y>=26 and x>=2: c=1
            if 3<=x<=11 and 18<=y<31: c=1 if x%3 else 2
            if y<11 and x>=15-y:
                c=11 if y==0 else 9 if x<18-y else 4 if y<4 else 3 if y<7 else 2
                if x==21-y or x==23-y: c=5
            if 10<=y<=26 and x>=max(1,6-(y-10)):
                c=(10,8,9,11,9,7,1,1,1,1,7,8,9,10,8,7,1)[y-10]
                if 16<=y<=19 and 4<=x<=21:
                    c=11 if y==17 else 9 if x%6 else 7
                if 16<=y<=19 and x>=24: c=2 if y%2 else 3
                if 21<=y<=24 and x>=26: c=5 if y<24 else 3
            if 8<=y<=9 and x>=2: c=10 if y==8 else 7
            if 9<=y<=13 and x in (7,8): c=7
            if 25<=y<=30 and 14<=x<=21:
                c=3 if y==25 else 14 if y<29 else 15
                if 16<=x<=19 and y<=28: c=6
            body[y][x]=c
    car=len(tiles)
    tiles.extend(tile(body,x,y) for x in range(0,32,8) for y in range(0,32,8))
    lamps=len(tiles)
    for size in (5,10,18,31):
        light=[bytearray(16) for _ in range(32)]
        for y in range(32-size,32):
            light[y][7]=5 if y==32-size else 4
            if size>12: light[y][8]=2
            if y<33-size+size//12:
                for x in range(7-size//5,9+size//5):
                    light[y][x]=6 if y==32-size else 14
        tiles.extend(tile(light,x,y) for x in (0,8) for y in range(0,32,8))
    # Smaller blue traffic cars, with four apparent distances.
    traffic=len(tiles)
    for width in (8,14,22,32):
        rival=[bytearray(32) for _ in range(16)]
        for y in range(width//2):
            for x in range(width):
                u=min(x,width-1-x)*64//width
                ink=body[y*64//width][u]
                rival[16-width//2+y][16-width//2+x]={7:3,8:15,9:14,10:5}.get(ink,ink)
        tiles.extend(tile(rival,x,y) for x in range(0,32,8) for y in (0,8))
    flare=len(tiles)
    for length in (6,11,15):
        jet=[bytearray(8) for _ in range(16)]
        for y in range(length):
            for x in range(8):
                if abs(x-3.5)<4*(1-y/length):
                    jet[y][x]=6 if y<3 else 14 if y<7 else 15
        tiles.extend(tile(jet,0,y) for y in (0,8))
    assert tiles[blank]==bytes(32) and len(tiles)*32<=0xC000
    return b''.join(tiles),struct.pack('>2048H',*cells),car,lamps,traffic,flare


def motion(car,lamps,traffic,flare):
    data=bytearray()
    for f in range(FRAMES):
        t=math.tau*f/FRAMES
        bend=68*math.sin(t)+22*math.sin(3*t+0.6)
        drift=23*math.sin(2*t)
        def centre(z):
            return round(160+bend*(1-z/120)**2+drift*z/120+26*math.sin(2*t)*math.sin(z*math.pi/120))
        scroll=[round(-96+bend*0.3)]*64+[round(-96+bend)]*40
        scroll.extend(centre(z)-256 for z in range(1,121))
        road=colours('001 102 112 223 315 577 204 177')
        stripe=colours('777 777 557 223 112 112 703 702')
        phase=(f//2)%8
        road.extend(stripe[phase:]+stripe[:phase])
        sat=[]
        def sprite(x,y,size,attr):
            link=(len(sat)//4+1)%SPRITES
            sat.extend((128+y,size<<8|link,0x4000|attr,128+x))
        x=round(160+drift+26*math.sin(3*t-0.5))
        y=167+round(2*math.sin(t*8))
        sprite(x-32,y,15,car)
        sprite(x,y,15,car|0x800)
        jet=flare+2*((f//3)%3)
        for offset in (-18,10):
            sprite(x+offset,y+29,1,jet)
        for i in range(4):
            u=((f+48*i)%192)/192
            z=round(7/(1-0.95*u))
            stage=sum(z>=n for n in (13,23,39))
            side=1 if i%2 else -1
            sprite(centre(z)-16+side*round(z*1.17),HORIZON+z-16,13,traffic+stage*8)
        for i in range(3):
            u=((f+32*i)%96)/96
            z=round(9/(1-0.93*u))
            stage=sum(z>=n for n in (16,30,54))
            for side in (-1,1):
                sprite(centre(z)-8+side*round(z*1.85),HORIZON+z-32,7,lamps+stage*8)
        assert len(sat)==SPRITES*4
        data.extend(struct.pack('>'+str(WORDS)+'H',*(v&1023 for v in scroll),*road,*sat))
    return data
