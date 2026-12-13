"""Original Sakura landscape in Mega Drive 4bpp tiles."""

from math import cos, hypot, sin
from random import Random
from struct import pack

from neon import packed

W, H = 320, 224
HORIZON = 144
DITHER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))

# CRAM channel intensities, from the darkest value 0 to the brightest 7.
# Sky is shared by the canopy and mountain banks. The first six lake inks
# continue into the foreground bank so the shoreline can precede the roof.
SKIES = (
    ('235','346','457','567','657','766','777','776','667'),
    ('113','224','335','536','646','756','765','773','657'),
    ('012','013','124','235','235','346','456','677','346'),
)
CANOPY = (
    ('101','212','413','625','736','767'),
    ('101','202','303','514','625','756'),
    ('001','112','202','313','424','646'),
)
MOUNTAIN = (
    ('457','346','234','566','677','777'),
    ('546','435','324','646','766','777'),
    ('234','123','112','345','456','567'),
)
LAKE = (
    ('235','346','457','567','657','766','776','667','124','345','566','677','777','223','325'),
    ('113','224','335','536','646','756','773','657','102','324','535','646','766','212','423'),
    ('012','013','124','235','235','346','677','346','001','123','234','345','456','112','223'),
)
VILLAGE = (
    ('112','223','334','445','556','654','776','736','767'),
    ('101','212','323','434','545','543','773','625','756'),
    ('001','112','123','234','345','433','773','424','646'),
)


def palette(time):
    banks = (
        SKIES[time] + CANOPY[time],
        SKIES[time] + MOUNTAIN[time],
        LAKE[time],
        LAKE[time][:6] + VILLAGE[time],
    )
    return b''.join(
        pack('>H', (int(b)<<9) | (int(g)<<5) | (int(r)<<1))
        for bank in banks for r,g,b in ('000', *bank)
    )


def landscape():
    rng = Random(1994)
    image = [bytearray(W) for _ in range(H)]

    def point(x,y,ink):
        x,y=round(x),round(y)
        if 0<=x<W and 0<=y<H:
            image[y][x]=ink

    def line(x0,y0,x1,y1,ink,radius=0):
        n=max(1,round(max(abs(x1-x0),abs(y1-y0))))
        for k in range(n+1):
            x,y=x0+(x1-x0)*k/n,y0+(y1-y0)*k/n
            for oy in range(-radius,radius+1):
                for ox in range(-radius,radius+1):
                    if ox*ox+oy*oy<=radius*radius:
                        point(x+ox,y+oy,ink)

    def ridge(points,x):
        for (a,y),(b,z) in zip(points,points[1:]):
            if x<=b:
                t=(x-a)/(b-a)
                return y+(z-y)*t
        return points[-1][1]

    # Long gradient bands with a little ordered dither between adjacent steps.
    for y in range(HORIZON):
        for x in range(W):
            value = 1 + 5.4*y/HORIZON - 0.6*cos((x-234)/87)
            image[y][x] = min(7,max(1,int(value+DITHER[y%4][x%4]/16)))
            if hypot(x-229,y-42) <= 21.5:
                image[y][x] = 8

    # Broken horizontal clouds, denser close to the valley.
    for cx,cy,width,height in (
        (105,33,27,3),(205,54,46,3),(274,62,56,4),(45,76,43,6),
        (63,101,39,3),(259,101,30,5),(307,111,49,5),(134,114,27,2)
    ):
        for oy in range(-height,height+1):
            extent=width*(1-(oy/(height+1))**2)
            left=max(0,round(cx-extent+rng.randrange(6)))
            right=min(W,round(cx+extent-rng.randrange(6)))
            for x in range(left,right):
                d=DITHER[(cy+oy)%4][x%4]
                if d>3+abs(oy)*1.6 or (oy==0 and d>1):
                    point(x,cy+oy,9 if oy<=1 else 7)

    # Fuji: a slight double summit, pale snow tongues, and blue ridges.
    silhouette = ((34,134),(57,126),(78,116),(99,95),(116,72),(129,58),
                  (135,57),(142,59),(149,57),(154,60),(169,78),(192,104),
                  (213,120),(249,136),(267,143))
    snow = ((92,103),(99,100),(105,93),(111,96),(118,82),(124,89),
            (133,81),(137,94),(143,85),(149,90),(155,79),(161,88),
            (166,84),(175,101),(178,93),(190,105))
    snow_shade = ((92,100),(113,87),(119,80),(129,69),(146,61),
                  (152,65),(156,75),(166,78),(176,95),(190,102))
    for x in range(34,268):
        top=round(ridge(silhouette,x))
        base=round(ridge(snow,x)) if 92<=x<=190 else 0
        shadow=round(ridge(snow_shade,x)) if 92<=x<=190 else 0
        for y in range(top,HORIZON):
            texture=DITHER[y%4][x%4]
            slope=sin((x-142)/(3.5+(y-top)*0.19)+y/11)
            if y<=base:
                image[y][x]=15 if y<shadow or x<125 else 14 if slope>-.7 else 13
            else:
                light=0.34*cos((x-95)/42)+0.66*slope-0.008*(y-top)
                image[y][x]=11+(light+texture/32>0.34)-(light+texture/32<-.42)

    # Layered low foothills taper into the central valley.
    for colour,shape in (
        (10,((0,102),(13,102),(27,110),(72,108),(88,115),(109,122),(146,138),
             (188,135),(212,128),(241,111),(261,108),(279,114),(296,102),(319,94))),
        (11,((0,119),(19,119),(29,113),(49,114),(73,126),(102,132),(140,139),
             (191,139),(222,134),(254,123),(271,126),(289,114),(319,108))),
        (12,((0,126),(18,125),(44,133),(65,136),(81,140),(143,142),(198,141),
             (229,139),(252,132),(278,132),(302,124),(319,125))),
    ):
        for x in range(W):
            top=round(ridge(shape,x)+sin(x/4)*0.7+sin(x/13)*1.1)
            for y in range(top,HORIZON):
                image[y][x]=colour if y>top or (x+y)%3 else max(10,colour-1)

    # Reflection follows the source contours with compressed depth and ripples.
    water_ink=(0,1,2,2,3,4,5,6,7,8,10,9,14,11,12,13)
    for y in range(HORIZON,200):
        depth=y-HORIZON
        source=max(0,143-round(depth*2.05))
        shear=round(sin(depth*.88)*(1+depth/15)+sin(depth*.19)*3)
        for x in range(W):
            ink=water_ink[image[source][min(W-1,max(0,x+shear))]]
            if depth>=32:
                ink=(1,1,2,3,4,5,6,6,5,2,3,4,4,5,2,3)[ink]
            if (x+depth*3)%17<4 and depth%3:
                ink=max(1,ink-1)
            image[y][x]=ink
    for _ in range(235):
        y=rng.randrange(145,200)
        x=rng.randrange(W)
        spread=abs(x-227) if y>154 else 120
        ink=(6 if y>=176 else 7) if spread<(y-142)*0.82 else rng.choice((2,3,4))
        for u in range(x,min(W,x+rng.randrange(1,2+(y-141)//3))):
            point(u,y,ink)
    for x in range(W):
        point(x,144,8 if 106<x<254 else 10)

    # The foreground trees are drawn last so their silhouette frames Fuji.
    twigs=(
        ((-8,7),(20,14),(42,17),(63,24),(89,35),(114,37),(125,43)),
        ((9,11),(22,27),(39,38),(59,49),(66,67)),
        ((31,17),(55,9),(77,8),(97,13),(107,17)),
        ((52,21),(72,25),(88,22),(106,21),(125,27)),
        ((17,24),(19,43),(27,53),(31,71)),
        ((68,25),(70,37),(84,44),(101,46)),
        ((213,-6),(243,7),(267,11),(294,8),(322,13)),
        ((250,8),(270,19),(278,27),(300,30),(321,44)),
        ((270,11),(280,7),(299,-4)),
        ((277,27),(285,41),(286,53),(293,65)),
        ((303,17),(308,29),(319,33)),
    )
    for i,branch in enumerate(twigs):
        segments=list(zip(branch,branch[1:]))
        for j,((x0,y0),(x1,y1)) in enumerate(segments):
            radius=max(0,(len(segments)-j)//2-(i not in (0,6)))
            line(x0,y0,x1,y1,10,radius)
            if radius>=2:
                line(x0,y0-radius+1,x1,y1-radius+1,11)
        blooms=branch[1:] if i%3==0 else branch[2:]
        for x,y in blooms:
            for group in range(3):
                cx=x+rng.randrange(-10,11)
                cy=y+rng.randrange(-6,8)
                radius=rng.randrange(3,8)
                for ox in range(-radius,radius+1):
                    for oy in range(-radius,radius+1):
                        if cy+oy>=72 or hypot(ox,oy)>radius*(0.64+rng.random()*.55):
                            continue
                        colour=12+rng.randrange(3)
                        if oy<0 and rng.randrange(4)==0:
                            colour=15
                        point(cx+ox,cy+oy,colour)

    # Reed beds on the far bank and a near-shore tile roof with lit shoji.
    for x in range(W):
        top=round(ridge(((0,189),(25,195),(82,206),(116,204),(174,211),
                         (216,204),(247,197),(289,192),(319,188)),x)+sin(x/3))
        for y in range(top,H):
            image[y][x]=7 if y>top+3 else 8 if (x+y)%3 else 9
    for x in range(2,69,3):
        h=rng.randrange(2,9)
        y=round(190+x/5)
        line(x,y,x+rng.randrange(-4,4),y-h,8)
        if h>=7:
            point(x,y-h,9)
    left_roof=((1,205),(17,202),(29,194),(61,194),(72,201),(86,205))
    right_roof=((180,205),(192,201),(209,198),(223,188),(280,188),
                (296,196),(311,201),(319,201))
    for shape,ceiling,edge in ((left_roof,207,10),(right_roof,208,11)):
        for x in range(shape[0][0],shape[-1][0]+1):
            y=round(ridge(shape,x))
            for v in range(y,ceiling):
                ink=edge if v==y or v==ceiling-1 else 9 if (x+(v-y)*2)%7==0 else 8
                point(x,v,ink)
    for a,b in ((17,72),(197,312)):
        for x in range(a,b+1):
            for y in range(208,H):
                ink=8 if x%12 in (0,1) or y in (208,215,222) else 9
                if x%12 in (4,5,6,7,8) and 210<=y<=219 and (x//12)%4!=0:
                    ink=13 if y<217 else 12
                point(x,y,ink)
    for x in range(31,61):
        point(x,193,11)
    for x in range(225,280):
        point(x,187,11)

    # The cat sits on the roof ridge, looking toward the water.
    cat = (
        '.......#......#...',
        '.......##....##...',
        '.......########...',
        '......##########..',
        '.....#e#######e#..',
        '......#########...',
        '..#.....#######...',
        '.##....#########..',
        '.##....##########.',
        '..###..##########.',
        '...#############..',
    )
    for y,row in enumerate(cat,176):
        for x,ink in enumerate(row,244):
            if ink!='.':
                point(x,y,13 if ink=='e' else 7)
    return image


def assets():
    """Return native tiles, the wrap-padded plane map and three CRAM states."""
    image=landscape()
    tiles={}
    rows=[]
    for y in range(0,256,8):
        row=[1444]*64
        if y<H:
            row_bank=0 if y<56 else 1 if y<HORIZON else 2 if y<176 else 3
            for x in range(0,W,8):
                bank=0 if y<80 and (x<88 or x>=272) else row_bank
                bitmap=packed(image,x,y)
                row[x//8]=(bank<<13)|tiles.setdefault(bitmap,len(tiles))
            row[40:43]=row[0:3]
            row[61:64]=row[37:40]
        rows.extend(row)
    return b''.join(tiles), pack('>2048H',*rows), [palette(time) for time in range(3)]
