"""Native 4bpp art and animation tables for the four neon showcases."""
from math import cos, sin, tau, sqrt, atan2, hypot, log
from random import Random
import struct

SIZE = 96
FRAME_BYTES = SIZE*SIZE//2
POSES = {'aurora':48, 'colour':32}
SCENES = ('vortex','aurora','sprites','colour')
BALLS = 48


def packed(pixels,x,y):
    return bytes((row[u]<<4)|row[u+1] for row in pixels[y:y+8] for u in range(x,x+8,2))


def cat(t,*,pulse=False,play=False):
    # Orthographic projection of a turning head. Intersect the camera ray
    # with each elliptical cross-section and keep the nearest surface.
    # A blink lasts three poses, just before the face turns away.
    opening=min(1,abs(t*POSES['aurora']/tau-5)*0.55)
    bell_x=4*sin(3*t) if pulse else 0
    gaze=sin(t)*3 if play else 0
    twitch=max(0,cos(4*t))**12*4 if play else 0
    t -= 0.64*sin(t)  # Linger face-on.
    a,b = cos(t),sin(t)
    pixels = [bytearray([1])*SIZE for _ in range(SIZE)]
    if play:
        # The orbiting spark leads the gaze through the front-facing poses.
        sx,sy=round(48+40*gaze/3),round(7+3*cos(2*t))
        for i in range(7):
            for dy in range(-1,2):
                pixels[sy+dy][sx-i]=15 if i==0 else 11 if dy==0 else 1
        for i in range(-3,4):
            pixels[sy+i][sx]=pixels[sy][sx+i]=15 if abs(i)<2 else 14
        # Curled tail, behind the cheek and the collar.
        for i in range(64):
            u=i/63
            tx=round(64+24*sin(2.1*u)+3*u*sin(3*t))
            ty=round(74+13*sin(4.6*u))
            for dy in range(-4,5):
                for dx in range(-4,5):
                    if dx*dx+dy*dy<=16:
                        pixels[ty+dy][tx+dx]=5 if dy>2 else 3 if dy>0 else 2
    depth = [[-100]*SIZE for _ in range(SIZE)]
    for v in range(SIZE):
        y = v-48
        shapes = []
        if abs(y)<30:
            k = sqrt(1-(y/30)**2)
            shapes.append((0,0,36*k,30*k,'head'))
        if -43<=y<-9:
            h = (y+44)/35
            for sign in (-1,1):
                shapes.append((sign*(33-11*h+twitch*(1-h)),0,14*h,11*h,'ear'))
        if 26<=y<34:
            shapes.append((0,0,19,17,'collar'))
        if abs(y-37)<7:
            r=sqrt(49-(y-37)**2)
            shapes.append((bell_x,16,r,r,'bell'))
        if abs(y-10)<6:
            r=sqrt(36-(y-10)**2)
            for sign in (-1,1):
                shapes.append((sign*5,28,1.3*r,r,'muzzle'))
        for cx,cz,w,d,part in shapes:
            radius=hypot(w*a,d*b)
            for u in range(SIZE):
                dx=u-48-cx*a-cz*b
                if abs(dx)>=radius:
                    continue
                surface=sqrt(1-(dx/radius)**2)
                z=(d*d-w*w)*a*b*dx/radius**2+w*d/radius*surface
                if z+cz*a-cx*b<=depth[v][u]:
                    continue
                depth[v][u]=z+cz*a-cx*b
                x=dx*a-z*b
                front=dx*b+z*a
                ink=5 if surface<0.31 else 4 if surface<0.53 or y<-21 else 3 if y<0 else 2
                if part=='ear' and front>0.63*d and y<-15:
                    ink=7 if front>0.84*d else 6
                if part=='head' and front>0:
                    eye=abs(x)-15
                    ey=y+2+eye*0.28
                    # A gold crescent on the forehead.
                    if x*x+(y+17)**2<28 and (x-2)**2+(y+19)**2>20:
                        ink=13
                    if pulse:
                        if abs(eye)<9 and abs(ey)<1 and not opening:
                            ink=11
                        if opening and (eye/9)**2+(ey/(7*opening))**2<1:
                            ink=14 if ey<0 else 9 if ey<4 else 10
                            if abs(eye-(gaze if x>0 else -gaze))<3.6-abs(ey)*0.32: ink=2
                            offset=(x-15 if x>0 else x+15)-gaze
                            if (offset+2)**2+(ey+2)**2<5 or (offset-3)**2+(ey-2)**2<1.6:
                                ink=15
                        if 6<y<11 and 17<abs(x)<24 and (int(abs(x))+y//2)%4<2:
                            ink=7
                    elif (eye/9)**2+(ey/6)**2<1:
                        ink=9 if ey<0 else 10
                        if abs(eye)<2.5-abs(ey)*0.28: ink=2
                        if (eye+2)**2+(ey+2)**2<3: ink=15
                if part=='collar':
                    ink=6 if y>28 else 7
                    if abs(x)<3 and front>0: ink=12
                if part=='bell':
                    ink=13 if y<38 else 12
                    if y==37 or (y>37 and abs(x)<1): ink=4
                    if pulse:
                        if surface<0.5: ink=6
                        if x*x+(y-39)**2<4 or y==36: ink=4
                    if (x+2)**2+(y-34)**2<4: ink=15
                if part=='muzzle': ink=4 if y<11 else 3
                pixels[v][u]=ink
    def point(x,y,z,c):
        u=round(48+x*a+z*b)
        if 0<=u<SIZE and z*a-x*b>=depth[48+y][u]-0.7:
            pixels[48+y][u]=c
    for side in (-1,1):
        for i in range(5):
            for j in range(5-i):
                point(side*j,6+i,35,8 if i<2 else 7)
        for j in range(9):
            point(side*j,12+round(2*sin(j*tau/16)),35,5)
        for slope in (-0.23,0.02,0.28):
            for j in range(31):
                if pulse:
                    curve=round(j*slope*1.35+2*(j/30)**2*sin(3*t))
                    point(side*(11+j),10+curve,29-j*0.44,15 if j<8 else 11 if j<25 else 5)
                else:
                    point(side*(12+j),10+round(j*slope),27-j*0.44,11)
    return pixels


def cube(t,*,pulse=False):
    pixels=[bytearray([1])*SIZE for _ in range(SIZE)]
    # A quarter turn closes each cube, with opposite angular velocities.
    for r,angle,colour in ((25,t/4,9),(13,-t/2,13)):
        points=[]
        tilt=0.57+0.29*sin(t)
        if pulse:
            tilt+=0.22*sin(2*t) if r==25 else 0.64*cos(t)
            roll=0.26*sin(t) if r==25 else -t
        for i in range(8):
            x,y,z=[r if i&(1<<j) else -r for j in range(3)]
            x,z=x*cos(angle)-z*sin(angle),x*sin(angle)+z*cos(angle)
            y,z=y*cos(tilt)-z*sin(tilt),y*sin(tilt)+z*cos(tilt)
            if pulse:
                x,y=x*cos(roll)-y*sin(roll),x*sin(roll)+y*cos(roll)
            scale=140/(150-z)
            points.append((48+x*scale,48+y*scale,z))
        for i,(x,y,z) in enumerate(points):
            for bit in (1,2,4):
                if i&bit: continue
                u,v,w=points[i|bit]
                for j in range(65):
                    px,py=round(x+(u-x)*j/64),round(y+(v-y)*j/64)
                    for off,oy in ((0,1),(0,-1),(1,0),(-1,0),(0,0)):
                        ink=colour-3 if off or oy else colour-(z+w<0)
                        if pulse:
                            front=z+(w-z)*j/64
                            ink=(colour-2 if front<0 else colour) if off==oy==0 else colour-4
                        pixels[py+oy][px+off]=max(ink,pixels[py+oy][px+off])
        for x,y,depth in points:
            if pulse and depth>20:
                for d in range(2,2+int((depth-20)/6)):
                    for dx,dy in ((d,0),(-d,0),(0,d),(0,-d)):
                        pixels[round(y)+dy][round(x)+dx]=colour
            for dx,dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                pixels[round(y)+dy][round(x)+dx]=15
    return pixels


def pose(scene,frame,*,pulse=False,play=False):
    t=tau*frame/POSES[scene]
    pixels=cat(t,pulse=pulse,play=play) if scene=='aurora' else cube(t,pulse=pulse)
    return b''.join(packed(pixels,x,y) for y in range(0,SIZE,8) for x in range(0,SIZE,8))


def backdrop(scene,blank,*,pulse=False,zoom=False):
    pixels=[bytearray(320) for _ in range(224)]
    for y,row in enumerate(pixels):
        for x in range(320):
            dx,dy=x-159.5,y-111.5
            r=hypot(dx,dy)
            if scene=='vortex':
                theta=atan2(dy,dx)
                if zoom: r*=0.54
                lane=theta*8/tau+log(r)*0.68
                if pulse:
                    lane+=0.65*sin(3*log(r))+0.16*sin(6*theta)
                k=int(30*log(r)+lane*3.75)%15
                row[x]=0 if r<11 or lane%1<0.044 else 1+k
            elif scene=='aurora':
                row[x]=1 if r<73 else 12 if r<75 else 5 if r<80 else 2 if r<88 else 0
                if 83<r<84 or (96<r<97 and abs(dx)>62): row[x]=10
            elif scene=='colour':
                ring=max(abs(dx)*0.76,abs(dy),0.55*abs(dx)+0.67*abs(dy))
                if ring<55: row[x]=1
                elif ring%14<2 or (int(atan2(dy,dx)*32/tau)%4==0 and ring%14<6):
                    row[x]=2+int(ring//14)%12
            else:
                # A distant ringed planet behind the hardware sprites.
                if r<43:
                    row[x]=3+int((dy+43+6*sin(dx/20))//9)%9 if dx+dy<28 else 2
                band=hypot(dx,(dy+dx*0.29)*4)
                if (r>=43 or dy+dx*0.29>0) and 58<band<78:
                    row[x]=14 if band<62 or band>75 else 8
    if scene!='vortex':
        rng=Random(2612)
        for _ in range(210):
            x,y=rng.randrange(2,318),rng.randrange(2,222)
            if pixels[y][x]:continue
            pixels[y][x]=rng.choice((4,8,12,15))
            if rng.randrange(14)==0:
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    pixels[y+dy][x+dx]=7
    tiles=bytearray(pose(scene,0,pulse=pulse) if scene in POSES else b'')
    cells=[blank]*2048
    ids={}
    for y in range(28):
        for x in range(40):
            if scene in POSES and 14<=x<26 and 8<=y<20:
                cell=0x2000+(y-8)*12+x-14
            elif scene=='vortex' and y>=14:
                cell=cells[(27-y)*64+39-x]^0x1800
            else:
                data=packed(pixels,x*8,y*8)
                if data not in ids:
                    ids[data]=len(tiles)//32
                    tiles.extend(data)
                cell=ids[data]
            cells[y*64+x]=cell
    assert len(tiles)<=blank*32,(scene,len(tiles))
    return tiles,cells


def palette(scene,f,*,pulse=False):
    from afterburn import colours
    if scene=='vortex':
        ramp=colours('001 012 024 036 067 477 777 756 625 403 303 202 102 002 001')
        at=(f*15//48)%15
        if pulse:
            at=round(11*(1-cos(tau*f/96)))%15
        return struct.pack('>64H',*(([0]+ramp[at:]+ramp[:at])*4))
    if scene=='aurora':
        sky=colours('001 427 103 214 315 326 437 547 657 767 737 757 777 377 177 777')
        sky[1]=colours('427 437 447 437')[f//24]
        sky[10]=sky[10+f//12%2]
        face=colours('001 427 000 001 112 346 502 725 757 370 675 567 740 772 177 777')
        if pulse:
            face[9:11]=colours('057 477')
        face[1]=sky[1]
        return struct.pack('>64H',*(sky+face)*2)
    if scene=='colour':
        ring=colours('012 023 034 045 056 067 377 067 046 035 024 013')
        k=f//4%12
        if pulse:
            k=round(9*(1-cos(tau*f/96)))%12
        sky=colours('001 001')+ring[k:]+ring[:k]+colours('357 777')
        wire=colours('001 001 002 003 014 025 036 057 177 577 501 703 740 772 775 777')
        return struct.pack('>64H',*(sky+wire)*2)
    sky=colours('001 102 103 214 215 315 326 427 437 547 657 647 657 767 754 777')
    cold=colours('000 012 013 024 035 046 057 067 077 177 277 377 477 577 677 777')
    hot=colours('000 201 301 502 603 703 723 733 742 752 763 774 775 776 777 777')
    if pulse:
        sky[2:15]=colours('001 002 012 013 014 024 025 035 036 047 057 046 145')
    return struct.pack('>64H',*(sky*2+cold+hot))


# One 16x16 hardware sprite per illuminated dot. The odd widths of the V
# and M leave room for the stems of the two narrower middle letters.
LOGO=tuple((x-10,y-2) for y,row in enumerate((
    '#...#.###...##..#...#',
    '#...#.#..#.#..#.##.##',
    '#...#.###..####.#.#.#',
    '.#.#..#.#..#..#.#...#',
    '..#...#..#.#..#.#...#',
)) for x,c in enumerate(row) if c=='#')
assert len(LOGO)+2==BALLS


def formation(shape,i,t):
    if shape==0:
        if i>=len(LOGO):
            sign=1 if i%2 else -1
            return sign*130*sin(t), sign*68, -10
        x,y=LOGO[i]
        return x*14, y*18+6*sin(t+0.4*x), 10
    if shape==1:
        rung=i//2
        angle=t*2+rung*tau/14+(i%2)*tau/2
        return (rung-11.5)*12, 66*sin(angle), 66*cos(angle)
    # Six latitude rings turning about an inclined axis.
    latitude=((i//8)-2.5)*tau/14
    angle=t+(i%8)*tau/8+(i//8)*tau/16
    x=92*cos(latitude)*cos(angle)
    y=92*sin(latitude)
    z=92*cos(latitude)*sin(angle)
    return 0.96*x-0.28*y, 0.28*x+0.96*y, z


def swarm(f,base,frames,*,pulse=False):
    t=tau*f/frames
    particles=[]
    if pulse:
        stage=3*f/frames
        shape=int(stage)%3
        t=tau*stage
        # Hold each figure in motion, then ease into the next one.
        mix=max(0,3*(stage%1)-2)
        mix=mix*mix*(3-2*mix)
    for i in range(BALLS):
        if pulse:
            start=formation(shape,i,t)
            end=formation((shape+1)%3,i,t)
            x,y,z=(a+(b-a)*mix for a,b in zip(start,end))
            particles.append((z,round(152+x),round(104+y),i))
            continue
        a=i*tau/BALLS
        b=3*a+t*2
        radius=101+31*cos(b)
        x=radius*cos(2*a+t)
        y=radius*sin(2*a+t)
        z=45*sin(b)
        tilt=0.98+0.36*sin(t)
        y,z=y*cos(tilt)-z*sin(tilt),z*cos(tilt)+y*sin(tilt)
        size=300/(350-z)
        particles.append((z,round(152+x*size),round(104+y*size),i))
    words=[]
    for idx,(z,x,y,i) in enumerate(sorted(particles,reverse=True)):
        assert -16<x<320 and -16<y<224
        kind=0 if z>0 else 1
        words.extend((128+y,0x500|(idx+1)%BALLS,((2+i%2)<<13)|base+4*kind,128+x))
    return struct.pack('>'+str(len(words))+'H',*words)
