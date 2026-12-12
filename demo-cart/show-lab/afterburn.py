"""Afterburn: 512-pixel wraparound skyline, raster highway and hardware sprites."""
import math
import random
import struct

FRAMES = 384
HEIGHT = 224
HORIZON = 104
SPRITES = 14
WORDS = HEIGHT + 16 + SPRITES*4
RAIN_TILES = 16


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


def _pulse_image(image):
    rng = random.Random(1532)

    def line(y, x, end, colour):
        image[y][x:end] = bytes([colour])*(end-x)

    for y in range(64):
        line(y,0,512,1+y//8)
    for _ in range(82):
        x,y = rng.randrange(512),rng.randrange(48)
        image[y][x] = rng.choice((13,14,15))
    for y in range(9,64):
        radius=math.isqrt(35**2-(y-44)**2)
        if y<39 or (y-39)%7>=(y-39)//8:
            line(y,259-radius,260+radius,12-min(4,(y-9)//11))
    for x in range(512):
        crest=round(56+3*math.sin(math.tau*x/128)+2*math.cos(math.tau*x/64))
        image[crest][x]=5
        if x%4<2: image[crest+1][x]=4

    # Terraced foothills and a city with roof fixtures, glazing, signs and traffic.
    for x in range(512):
        ridge=round(74+3*math.sin(math.tau*x/256)+4*math.cos(math.tau*x/96))
        for y in range(64,HORIZON):
            image[y][x]=6 if y<ridge else (5 if y==ridge else 4)
    for layer in range(2):
        x=0
        while x<512:
            width=min(512-x,rng.randrange(9,25))
            roof=rng.randrange(68+layer*9,90+layer*7)
            for y in range(roof,96):
                line(y,x,x+width,(3,2)[layer])
                image[y][x]=(5,4)[layer]
                if y>roof and (y-roof)%4==2:
                    for pane in range(x+2,x+width-2,4):
                        if rng.random()<0.64:
                            line(y,pane,pane+2,rng.choice((5,7,8,9,12)))
            if width>=14:
                line(roof,x+1,x+width-1,(6,5)[layer])
                spire=x+width//2
                for y in range(max(64,roof-4),roof): image[y][spire]=3
                image[max(64,roof-5)][spire]=13
                if layer and roof<90:
                    line(roof+4,x+3,x+width-2,rng.choice((8,11,13)))
            x+=width
    for y in range(96,HORIZON):
        line(y,0,512,(7,6,1,1,2,1,7,3)[y-96])
    for x in range(2,512,8):
        image[98][x]=8+x//8%8
        image[99][x+1]=8+x//8%8
        image[101][x]=5 if x%16==2 else 7

    for y in range(HORIZON,HEIGHT):
        depth=y-HORIZON+1
        # Two shallow crests compress the spacing of the edge and lane markings.
        width=depth*(1.64+0.035*math.sin(depth/15))
        phase=int(2700/(depth+6)+2*math.sin(depth/10))%8
        for x in range(512):
            distance=abs(x-256)
            ink=1
            if distance<width:
                ink=2 if distance<width*0.88 else 3
                if abs(distance-width*0.34)<max(0.65,depth*0.022):
                    ink=8+phase
                elif abs(distance-width*0.86)<max(0.55,depth*0.014):
                    ink=5
                elif distance>width*0.93:
                    ink=8+phase
                elif depth>36 and ((x+y)&31)==0:
                    ink=3
            elif distance<width+max(1,depth*0.028):
                ink=7
            elif int(distance/depth*16)%9==0:
                ink=4
            elif phase in (0,1):
                ink=6
            image[y][x]=ink


def assets(blank, *, pulse=False):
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

    if pulse:
        _pulse_image(image)
    tiles = []
    ids = {}
    cells = []
    def tile(bitmap,x,y):
        return bytes((row[u]<<4)|row[u+1] for row in bitmap[y:y+8] for u in range(x,x+8,2))

    for y in range(0,HEIGHT,8):
        bank = 0 if y<64 else 1 if y<HORIZON else 3
        if pulse and y==96: bank=3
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
    if pulse:
        # Two rain sheets, then four sizes of the left half of a tunnel gantry.
        # The right half reuses the same native sprite with its flip bit set.
        for phase in (0,3):
            rain=[bytearray(16) for _ in range(32)]
            for x,y in ((4,4),(13,12),(8,25)):
                for i in range(5):
                    rain[(y+i+phase)%32][x-i]=4 if i<2 else 5
            tiles.extend(tile(rain,x,y) for x in (0,8) for y in range(0,32,8))
        for size in (8,13,21,31):
            steel=[bytearray(32) for _ in range(32)]
            base=31-size
            thickness=1+size//9
            for y in range(base,32):
                for x in range(thickness+3):
                    steel[y][x]=4 if x==0 else 3 if x==1 else 2
                if (y-base)%6==1: steel[y][thickness+2]=14
            for x in range(size):
                for y in range(base,base+thickness+1):
                    steel[y][x]=5 if y==base else 3
                if x%7<2: steel[base+thickness+1][x]=6
            tiles.extend(tile(steel,x,y) for x in range(0,32,8) for y in range(0,32,8))
    assert tiles[blank]==bytes(32) and len(tiles)*32<=0xC000
    return b''.join(tiles),struct.pack('>2048H',*cells),car,lamps,traffic,flare


def _blend_palette(source, target, amount):
    return [sum(round((first >> shift & 7)*(1-amount)+(last >> shift & 7)*amount)<<shift
                for shift in (1,5,9)) for first,last in zip(source,target)]


def motion(car,lamps,traffic,flare, *, pulse=False, hills=False, calm=False):
    data=bytearray()
    for f in range(FRAMES):
        t=math.tau*f/FRAMES
        bend=68*math.sin(t)+22*math.sin(3*t+0.6)
        drift=23*math.sin(2*t)
        if pulse:
            bend=78*math.sin(t)+26*math.sin(3*t+0.6)
            drift=30*math.sin(2*t)
        crest=math.sin(3*t) if pulse else 0
        rain_mix=min(1,(f-142)/20,(250-f)/20) if pulse and 142<f<250 else 0
        tunnel_mix=min(1,(f-282)/16,(352-f)/16) if pulse and 282<f<352 else 0
        if calm:
            # Cruise straight for half the journey. Ease into each long arc
            # with zero lateral velocity where the road meets the car.
            bend=math.copysign(36*max(0, (abs(math.sin(t))-0.7)/0.3)**2,math.sin(t))
            crest=drift=0
        def centre(z):
            if calm: return round(160+bend*(1-z/120)**2)
            return round(160+bend*(1-z/120)**2+drift*z/120+26*math.sin(2*t)*math.sin(z*math.pi/120)
                         +17*crest*math.sin(z*math.pi/60))
        scroll=[round(-96+bend*0.3)]*64+[round(-96+bend)]*40
        if pulse:
            scroll=([round(-96+bend*0.19)]*64
                    +[round(-96+bend*0.5)]*16+[round(-96+bend*0.75)]*16
                    +[round(-96+bend)]*8)
        scroll.extend(centre(z)-256 for z in range(1,121))
        hill=round(7*crest) if hills else 0
        if hills:
            # VSRAM shifts plane A upwards. Sample the matching road offsets
            # and pin roadside objects to the same moving horizon.
            scroll=[scroll[max(0,min(223,y+hill))] for y in range(HEIGHT)]
            data.extend(struct.pack('>H',hill&1023))
        road=colours('001 102 112 223 315 577 204 177')
        stripe=colours('777 777 557 223 112 112 703 702')
        phase=(f//2)%8
        if pulse:
            road=colours('001 102 213 324 426 664 204 277')
            stripe=colours('776 777 566 435 203 203 637 726')
            phase=(f//2+round(2*crest))%8
            if calm: phase=f%8
            if rain_mix:
                road=_blend_palette(road,colours('001 012 124 236 347 477 025 467'),rain_mix)
                stripe=_blend_palette(stripe,colours('177 777 477 247 124 025 037 147'),rain_mix)
            if tunnel_mix:
                road=_blend_palette(road,colours('000 001 112 223 311 653 102 536'),tunnel_mix)
                stripe=_blend_palette(stripe,colours('764 777 643 422 112 001 603 723'),tunnel_mix)
        road.extend(stripe[phase:]+stripe[:phase])
        sat=[]
        def sprite(x,y,size,attr):
            link=(len(sat)//4+1)%SPRITES
            # A wrapped zero X can mask following sprites in the SAT chain.
            sprite_x=max(1,min(511,128+x)) if pulse else 128+x
            sat.extend((128+y,size<<8|link,0x4000|attr,sprite_x))
        x=round(160+drift+26*math.sin(3*t-0.5))
        y=167+round(2*math.sin(t*8))
        if pulse: y+=round(5*crest)
        if calm: x,y=160,167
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
            sprite(centre(z)-16+side*round(z*1.17),HORIZON+z-hill-16,13,traffic+stage*8)
        for i in range(3):
            u=((f+32*i)%96)/96
            z=round(9/(1-0.93*u))
            stage=sum(z>=n for n in (16,30,54))
            for side in (-1,1):
                if (i+0.5)/3<rain_mix:
                    j=i*2+(1+side)//2
                    sprite((56*j-3*f)%336-8,(43*j+7*f)%190-12,7,
                           flare+6+8*((f//2+j)%2))
                elif (i+0.5)/3<tunnel_mix:
                    x=centre(z)-16+side*round(z*1.57+8)
                    sprite(x,HORIZON+z-hill-32,15,flare+6+RAIN_TILES+stage*16|(0x800 if side>0 else 0))
                else:
                    sprite(centre(z)-8+side*round(z*1.85),HORIZON+z-hill-32,7,lamps+stage*8)
        assert len(sat)==SPRITES*4
        data.extend(struct.pack('>'+str(WORDS)+'H',*(v&1023 for v in scroll),*road,*sat))
    return data


def weather(night):
    """First two CRAM banks, stored in reverse order for the DBRA counter."""
    sky = struct.unpack('>32H',palette(night)[:64])
    frames=bytearray()
    for f in reversed(range(FRAMES)):
        wet=max(0,min(1,(f-142)/20,(250-f)/20))
        tunnel=max(0,min(1,(f-282)/16,(352-f)/16))
        storm=colours('001 001 002 012 013 024 024 035 046 046 057 167 267 457 577 777')
        ramp=_blend_palette(sky[:16],storm,wet)
        # A brief distant glow behind the buildings, confined to the sky.
        glow=max(0,1-abs(f-199)/6)
        ramp=_blend_palette(ramp,colours('345 345 456 456 457 567 567 567 577 577 677 677 777 777 777 777'),glow)
        ceiling=colours('000 001 112 001 001 112 001 112 001 001 001 112 112 422 311 643')
        portals=colours('001 001 001 001 112 112 112 213 001 001 001 311 311 321 642 777')
        frames.extend(struct.pack('>32H',*_blend_palette(ramp,ceiling,tunnel),
                                  *_blend_palette(sky[16:],portals,tunnel)))
    return frames
