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


def cat(t):
    # Orthographic projection of a turning head. Intersect the camera ray
    # with each elliptical cross-section and keep the nearest surface.
    t -= 0.64*sin(t)  # Linger face-on.
    a,b = cos(t),sin(t)
    pixels = [bytearray([1])*SIZE for _ in range(SIZE)]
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
                shapes.append((sign*(33-11*h),0,14*h,11*h,'ear'))
        if 26<=y<34:
            shapes.append((0,0,19,17,'collar'))
        if abs(y-37)<7:
            r=sqrt(49-(y-37)**2)
            shapes.append((0,16,r,r,'bell'))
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
                    if (eye/9)**2+(ey/6)**2<1:
                        ink=9 if ey<0 else 10
                        if abs(eye)<2.5-abs(ey)*0.28: ink=2
                        if (eye+2)**2+(ey+2)**2<3: ink=15
                if part=='collar':
                    ink=6 if y>28 else 7
                    if abs(x)<3 and front>0: ink=12
                if part=='bell':
                    ink=13 if y<38 else 12
                    if y==37 or (y>37 and abs(x)<1): ink=4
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
                point(side*(12+j),10+round(j*slope),27-j*0.44,11)
    return pixels


def cube(t):
    pixels=[bytearray([1])*SIZE for _ in range(SIZE)]
    # A quarter turn closes each cube, with opposite angular velocities.
    for r,angle,colour in ((25,t/4,9),(13,-t/2,13)):
        points=[]
        tilt=0.57+0.29*sin(t)
        for i in range(8):
            x,y,z=[r if i&(1<<j) else -r for j in range(3)]
            x,z=x*cos(angle)-z*sin(angle),x*sin(angle)+z*cos(angle)
            y,z=y*cos(tilt)-z*sin(tilt),y*sin(tilt)+z*cos(tilt)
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
                        pixels[py+oy][px+off]=max(ink,pixels[py+oy][px+off])
        for x,y,_ in points:
            for dx,dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                pixels[round(y)+dy][round(x)+dx]=15
    return pixels


def pose(scene,frame):
    pixels=(cat if scene=='aurora' else cube)(tau*frame/POSES[scene])
    return b''.join(packed(pixels,x,y) for y in range(0,SIZE,8) for x in range(0,SIZE,8))


def backdrop(scene,blank):
    pixels=[bytearray(320) for _ in range(224)]
    for y,row in enumerate(pixels):
        for x in range(320):
            dx,dy=x-159.5,y-111.5
            r=hypot(dx,dy)
            if scene=='vortex':
                theta=atan2(dy,dx)
                lane=theta*8/tau+log(r)*0.68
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
    tiles=bytearray(pose(scene,0) if scene in POSES else b'')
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


def palette(scene,f):
    from afterburn import colours
    if scene=='vortex':
        ramp=colours('001 012 024 036 067 477 777 756 625 403 303 202 102 002 001')
        at=(f*15//48)%15
        return struct.pack('>64H',*(([0]+ramp[at:]+ramp[:at])*4))
    if scene=='aurora':
        sky=colours('001 427 103 214 315 326 437 547 657 767 737 757 777 377 177 777')
        sky[1]=colours('427 437 447 437')[f//24]
        sky[10]=sky[10+f//12%2]
        face=colours('001 427 000 001 112 346 502 725 757 370 675 567 740 772 177 777')
        face[1]=sky[1]
        return struct.pack('>64H',*(sky+face)*2)
    if scene=='colour':
        ring=colours('012 023 034 045 056 067 377 067 046 035 024 013')
        k=f//4%12
        sky=colours('001 001')+ring[k:]+ring[:k]+colours('357 777')
        wire=colours('001 001 002 003 014 025 036 057 177 577 501 703 740 772 775 777')
        return struct.pack('>64H',*(sky+wire)*2)
    sky=colours('001 102 103 214 215 315 326 427 437 547 657 647 657 767 754 777')
    cold=colours('000 012 013 024 035 046 057 067 077 177 277 377 477 577 677 777')
    hot=colours('000 201 301 502 603 703 723 733 742 752 763 774 775 776 777 777')
    return struct.pack('>64H',*(sky*2+cold+hot))


def swarm(f,base,frames):
    t=tau*f/frames
    particles=[]
    for i in range(BALLS):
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
