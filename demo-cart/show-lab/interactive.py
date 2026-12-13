"""Three-button takeover. Emit 68000 code against the existing show assembler."""
from contextlib import contextmanager
import struct
import math
import neon

MODE,PHASE,SPEED,STYLE,ZOOM,HOLD,X,Y,AGE,BOOST,AXIS=range(0xff0500,0xff0516,2)
UP,DOWN,LEFT,RIGHT,B,C,A,START=(1<<i for i in range(8))
ATTRACTION=58
SCRATCH=0xff0900

class Controls:
    def __init__(self,asm):
        self.a=asm
        self.serial=0

    def tag(self):
        self.serial+=1
        return 'play_'+str(self.serial)

    def get(self,addr,r=0):
        self.a.movea(4,addr)
        self.a.movew_ai_d(4,r)

    def put(self,addr,v):
        self.a.movea(4,addr)
        self.a.movew_imm_ai(4,v)

    def save(self,addr,r=0):
        self.a.movea(4,addr)
        self.a.movew_d_ai(r,4)

    @contextmanager
    def when(self,addr,value=None):
        end=self.tag()
        self.get(addr)
        if value is None: self.a.beq(end)
        else:
            self.a.cmpiw(0,value)
            self.a.bne(end)
        yield
        self.a.label(end)

    @contextmanager
    def key(self,mask,held=False):
        a=self.a
        end=self.tag()
        a.movew_d_d(3 if held else 2,1)
        a.andiw(1,mask)
        a.beq(end)
        yield
        a.label(end)

    def clamp(self,lo,hi):
        a=self.a
        low,high=self.tag(),self.tag()
        a.cmpiw(0,lo); a.branch(0x6c00,low) # BGE
        a.movew_imm_d(0,lo); a.label(low)
        a.cmpiw(0,hi); a.branch(0x6f00,high) # BLE
        a.movew_imm_d(0,hi); a.label(high)

    def adjust(self,addr,lo,hi,dec,inc,step=1,held=True):
        a=self.a
        self.get(addr)
        with self.key(dec,held): a.addiw(0,-step)
        with self.key(inc,held): a.addiw(0,step)
        self.clamp(lo,hi)
        self.save(addr)

    def cycle(self,addr,n):
        a=self.a
        done=self.tag()
        self.get(addr)
        a.addq(0); a.cmpiw(0,n); a.bne(done)
        a.moveq(0,0); a.label(done)
        self.save(addr)

    def reset(self):
        for addr in range(MODE,AXIS+2,2):
            self.put(addr,1 if addr==SPEED else 0)

    def input(self,end_label):
        a=self.a
        scene=end_label.split('_')[-1]
        leave,auto=self.tag(),self.tag()
        with self.key(START): a.bra(leave)
        # Ignore takeover during the last half-second of a closing shutter.
        a.cmpiw(6,28); a.branch(0x6500,auto)
        with self.when(MODE,0):
            a.movew_d_d(2,1); a.andiw(1,A|B|C); a.beq(auto)
            self.put(MODE,1)
            self.put(0xff000e,0)
            # Continue from the frame the viewer was watching.
            n={'vortex':96,'aurora':192,'colour':96,'sprites':768,'end':384}[scene]
            a.movew_imm_d(0,n-1); a.w(0x9044) # SUB.W D4,D0
            self.save(PHASE)
            a.movel_imm_ai(0,0x7dc00002) # tiles 1518 through 1533
            a.movea_ref(4,'manual_badge'); a.movew_imm_d(0,255); a.bsr('copy_words_a4')
            a.moveq(2,0) # First press only takes control.
        a.w(0x0046); a.w(0x4000) # ORI.W prevents time-out, keeps low orbit bits
        self.badge(scene)
        if scene=='end': self.drive()
        elif scene=='sprites': self.gravity()
        else: self.turn(scene)
        a.moveq(2,0) # directions belong to the scene now
        a.bra(auto)
        a.label(leave)
        a.moveq(2,-128)
        a.label(auto)

    def badge(self,scene):
        a=self.a
        count,size={'end':(14,7),'sprites':(48,5),'aurora':(8,0)}.get(scene,(0,0))
        # Road SAT uploads happen after input. Link its badge in car().
        if scene=='end': return
        if count:
            a.movel_imm_ai(0,0x74000003+((8*count-6)<<16))
            a.movew_imm_ai(1,size*256+count)
        a.movel_imm_ai(0,0x74000003+(8*count<<16))
        for w in (136,0xd00+count+1,0x8000+1518,256,136,0xd00,0x8000+1526,288): a.movew_imm_ai(1,w)

    def advance(self,n):
        a=self.a
        self.get(PHASE)
        self.get(SPEED,1)
        a.addw(1,0)
        ok,done=self.tag(),self.tag()
        a.bpl(ok); a.addiw(0,n); a.label(ok)
        a.cmpiw(0,n); a.branch(0x6500,done)
        a.addiw(0,-n); a.label(done)
        self.save(PHASE)

    def point(self,reg,label,stride):
        a=self.a
        self.get(PHASE)
        a.w(0xc0fc); a.w(stride) # MULU.W #stride,D0
        a.movea_ref(reg,label)
        a.w(0xd1c0+(reg<<9)) # ADDA.L D0,An

    def drive(self):
        a=self.a
        self.adjust(X,-104,104,LEFT,RIGHT,3)
        self.adjust(SPEED,0,3,A,B,1,False)
        with self.key(UP|DOWN):
            self.get(0xff0010)
            a.w(0x0a40); a.w(5) # EORI.W #5,D0 swaps the two roads
            self.save(0xff0010)
        self.get(SPEED)
        with self.key(A,True): a.moveq(0,0)
        with self.key(C,True): a.moveq(0,5)
        self.save(BOOST)
        self.get(PHASE,1); a.addw(1,0)
        a.cmpiw(0,384); a.branch(0x6500,'drive_position')
        a.addiw(0,-384); a.label('drive_position')
        self.save(PHASE)
        a.movew_imm_d(4,384); a.w(0x9840) # DBRA follows
        self.point(2,'road_motion',594)

    def car(self):
        a=self.a
        with self.when(MODE):
            self.get(X)
            for i,base in enumerate((256,288,270,298)):
                a.movel_imm_ai(0,0x74060003+(i<<19))
                a.movew_d_d(0,1); a.addiw(1,base); a.movew_d_ai(1,1)
            # Preserve the last sprite size from the motion record.
            a.w(0x302a); a.w(-6) # MOVE.W -6(A2),D0
            a.addiw(0,14)
            a.movel_imm_ai(0,0x746a0003); a.movew_d_ai(0,1)
            a.movel_imm_ai(0,0x74700003)
            for w in (136,0xd00+14+1,0x8000+1518,256,136,0xd00,0x8000+1526,288): a.movew_imm_ai(1,w)

    def turn(self,scene):
        a=self.a
        cat=scene=='aurora'
        prism=scene=='colour'
        n=192 if cat else 96
        if cat:
            self.adjust(ZOOM,0,1,UP,DOWN,held=False)
            with self.key(B): self.cycle(STYLE,3)
            with self.key(C): self.put(SPEED,2)
            with self.key(A):
                self.put(PHASE,20); self.put(SPEED,0); self.put(HOLD,9)
            with self.when(HOLD):
                a.subq(0); self.save(HOLD)
                a.bne('blink_wait'); self.put(PHASE,0)
                a.label('blink_wait')
            self.adjust(SPEED,-2,2,LEFT,RIGHT)
            # Angular drag when the pad is released.
            a.movew_d_d(3,1); a.andiw(1,12); a.bne('cat_spin')
            a.movew_d_d(6,1); a.andiw(1,7); a.bne('cat_spin')
            self.get(SPEED); a.beq('cat_spin')
            a.bpl('cat_forward'); a.addq(0,2); a.label('cat_forward')
            a.subq(0); self.save(SPEED); a.label('cat_spin')
            self.advance(n)
        else:
            self.adjust(SPEED,-5,5,LEFT,RIGHT,held=False)
            with self.key(A): self.cycle(HOLD,2)
            with self.key(B): self.cycle(STYLE,3)
            if prism:
                with self.key(C): self.cycle(ZOOM,2)
                with self.key(UP|DOWN): self.cycle(AXIS,2)
                with self.when(HOLD):
                    self.adjust(PHASE,0,95,LEFT,RIGHT,6,False)
            else:
                with self.key(UP|DOWN|C):
                    with self.key(UP|DOWN): self.cycle(ZOOM,2)
                    with self.key(C):
                        for addr in (ZOOM,HOLD,STYLE): self.put(addr,0)
                        self.put(SPEED,1)
                    a.bsr('swap_spiral')
            with self.when(HOLD,0): self.advance(n)
        a.movew_imm_d(4,n-1) # avoid linear pointer reset at DBRA
        self.point(2,'scroll_'+scene,60 if scene=='vortex' else 66)
        self.point(6,'palframes_'+scene,128)
        if cat:
            with self.when(ZOOM): self.point(2,'small_cat',66)
        else:
            for style in (1,2):
                with self.when(STYLE,style): self.point(6,scene+'_ink'+str(style),128)
            if prism:
                for axis in (0,1):
                    with self.when(AXIS,axis):
                        for trail in (0,1):
                            if axis or trail:
                                with self.when(ZOOM,trail):
                                    self.point(2,'wire'+str(axis)+str(trail),66)

    def eyes(self):
        for style,colour in ((1,0x0ce),(2,0x4e2)):
            with self.when(STYLE,style):
                self.a.movel_imm_ai(0,0xc0320000)
                self.a.movew_imm_ai(1,colour)
                self.a.movew_imm_ai(1,colour|0x444)

    def gravity(self):
        a=self.a
        for addr,limit,minus,plus in ((X,108,LEFT,RIGHT),(Y,78,UP,DOWN)):
            self.adjust(addr,-limit,limit,minus,plus,3)
            # Let the formation drift back to centre after the pad is released.
            skip=self.tag()
            a.movew_d_d(3,1); a.andiw(1,minus|plus|A|B); a.bne(skip)
            self.get(addr,1); a.w(0xe641) # ASR.W #3,D1
            a.w(0x9041); self.clamp(-limit,limit)
            a.cmpiw(0,8); a.branch(0x6c00,skip+'_save')
            a.cmpiw(0,-8); a.branch(0x6f00,skip+'_save')
            a.moveq(0,0); a.label(skip+'_save')
            self.save(addr); a.label(skip)
        with self.key(C): self.put(BOOST,48)
        self.get(BOOST); a.beq('no_burst')
        a.subq(0); self.save(BOOST)
        a.label('no_burst')

    def particles(self):
        # Project all 48 SAT centres into a moving field before VBlank.
        a=self.a
        with self.when(MODE):
            a.w(0x2f0e) # save A6
            a.movea(6,SCRATCH)
            a.moveq(2,64)
            with self.key(A,True): a.moveq(2,ATTRACTION)
            with self.key(B,True): a.moveq(2,84)
            self.get(BOOST); a.addw(0,2)
            a.moveq(5,47)
            a.label('project_dot')
            for addr,base in ((Y,232),(X,280)):
                a.w(0x301a); a.addiw(0,-base)
                # Pull horizontally tighter than vertically to respect the
                # twenty-sprite scanline limit. Stretch wide on repulsion.
                if addr==X:
                    with self.key(A,True): a.addiw(2,-16)
                a.w(0xc1c2) # MULS.W D2,D0
                if addr==X:
                    with self.key(A,True): a.addiw(2,16)
                a.w(0xec80) # ASR.L #6,D0
                self.get(addr,1); a.addw(1,0); a.addiw(0,base)
                self.clamp(1,511)
                a.w(0x3cc0) # MOVE.W D0,(A6)+
                if addr==Y: a.w(0x2cda) # MOVE.L (A2)+,(A6)+
            a.dbra(5,'project_dot')
            a.w(0x2c5f) # restore A6
            a.w(0x2f0a); a.movea(2,SCRATCH)

    def restore_sat(self):
        with self.when(MODE): self.a.w(0x245f) # restore advanced A2

    def shortcut(self):
        a=self.a
        a.movew_d_d(3,1); a.andiw(1,240); a.cmpiw(1,240)
        a.beq('service_start')

    def service(self):
        a=self.a
        a.label('swap_spiral')
        a.bsr('disable_display')
        for i,(tiles,cells) in enumerate((('tiles_vortex','map_vortex'),('zoom_tiles','zoom_map'))):
            with self.when(ZOOM,i):
                for cmd,label,count in ((0x40000000,tiles,560*16),(0x40000003,cells,2048)):
                    a.movel_imm_ai(0,cmd); a.movea_ref(4,label)
                    a.movew_imm_d(0,count-1); a.bsr('copy_words_a4')
        a.bsr('enable_display'); a.rts()
        a.label('service_start')
        self.put(AGE,0)
        a.label('service_draw')
        a.bsr('disable_display'); a.bsr('clear_sprites'); a.bsr('clear_hscroll')
        for cmd,label,count in ((0x40000000,'diag_tiles',256*16),(0xc0000000,'diag_palette',64)):
            a.movel_imm_ai(0,cmd); a.movea_ref(4,label)
            a.movew_imm_d(0,count-1); a.bsr('copy_words_a4')
        self.get(AGE); a.w(0xc0fc); a.w(4096)
        a.movea_ref(4,'diag_maps'); a.w(0xd8c0)
        a.movel_imm_ai(0,0x40000003)
        a.movew_imm_d(0,2047); a.bsr('copy_words_a4')
        with self.when(AGE,3):
            a.movel_imm_ai(0,0x74000003)
            for word in (224,0xf01,0x8001,258,236,0xf00,17,274):
                a.movew_imm_ai(1,word)
        a.bsr('enable_display')
        a.label('service_tick')
        a.bsr('wait_vblank'); a.bsr('poll_buttons')
        with self.key(START): a.bra('whole_demo')
        with self.when(AGE,5):
            for i in range(8):
                a.movel_imm_ai(0,0x40000003+((13*128+18+i*6)<<16))
                a.moveq(0,34)
                with self.key(1<<i,True): a.moveq(0,33)
                a.movew_d_ai(0,1)
            with self.key(C):
                with self.key(B,True): a.bra('service_next')
            a.bra('service_tick')
        with self.when(AGE,4):
            # Write and read a dedicated 256-word test window each frame.
            a.movea(4,0xff1000); a.movew_imm_d(0,255)
            a.label('ram_fill'); a.w(0x38c0); a.dbra(0,'ram_fill')
            a.movea(4,0xff1000); a.movew_imm_d(0,255)
            a.movel_imm_ai(0,0x43260003)
            a.label('ram_check'); a.w(0x321c); a.w(0xb240) # CMP.W D0,D1
            a.bne('ram_fail'); a.dbra(0,'ram_check')
            a.movew_imm_ai(1,33); a.bra('ram_result')
            a.label('ram_fail'); a.movew_imm_ai(1,34)
            a.label('ram_result')
        with self.key(A):
            with self.when(AGE,6): a.bra('manual_psg')
            with self.when(AGE,7): a.bra('manual_fm')
        with self.key(LEFT|UP):
            self.get(AGE); a.addiw(0,6); a.andiw(0,7); self.save(AGE)
            a.bra('service_next')
        with self.key(RIGHT|DOWN): a.bra('service_next')
        a.bra('service_tick')
        a.label('service_next'); self.cycle(AGE,8); a.bra('service_draw')

    def assets(self,font,blank,dma):
        a=self.a
        def text_tile(c):
            rows=[bytearray(8) for _ in range(8)]
            for y,line in enumerate(font[c]):
                for x,b in enumerate(line):
                    if b=='1': rows[y][x+1]=15
            return neon.packed(rows,0,0)
        pixels=[bytearray([2])*64 for _ in range(16)]
        for y in range(16):
            pixels[y][0]=pixels[y][-1]=14
        for i,c in enumerate('MANUAL'):
            for y,line in enumerate(font[c]):
                for x,b in enumerate(line[:5]):
                    if b=='1':
                        for dy in (0,1):
                            for dx in (0,1):
                                pixels[1+2*y+dy][5+9*i+x*3//2+dx]=15
        a.append('manual_badge',b''.join(neon.packed(pixels,x,y) for x in range(0,64,8) for y in (0,8)))
        tiles,cells=neon.backdrop('vortex',blank,zoom=True)
        a.append('zoom_tiles',tiles.ljust(560*32,b'\0'))
        a.append('zoom_map',struct.pack('>2048H',*cells))
        for name in ('vortex','colour'):
            for style in (1,2):
                buf=bytearray()
                for f in range(96):
                    for c in struct.unpack('>64H',neon.palette(name,f,pulse=name=='colour')):
                        v=((c&14)+2*((c>>4)&14)+((c>>8)&14))//4&14
                        buf.extend(struct.pack('>H',v*(0x111 if style==1 else 0x10)))
                a.append(name+'_ink'+str(style),buf)

        def poses(label,frames,steps):
            stream=bytearray()
            for i,p in enumerate(frames):
                tag=label+str(i)
                dma(tag,b''.join(neon.packed(p,x,y) for y in range(0,96,8) for x in range(0,96,8)))
                addr=a.labels[tag]//2
                regs=struct.pack('>3H',*(0x9500+256*j+((addr>>(8*j))&255) for j in range(3)))
                stream.extend((regs+bytes(60))*steps)
            a.append(label,stream)
        def small(i):
            head=neon.cat(math.tau*i/24,pulse=True,play=True)
            p=[bytearray([1])*96 for _ in range(96)]
            for y in range(64):
                for x in range(64): p[16+y][16+x]=head[3*y//2][3*x//2]
            return p
        poses('small_cat',map(small,range(24)),8)
        for axis,trail in ((0,1),(1,0),(1,1)):
            poses('wire'+str(axis)+str(trail),(wire(i,axis,trail) for i in range(16)),6)
        solids=[bytes([17*k])*32 for k in range(16)]
        tiles=[solids[1]]+[solids[3]]*16+[solids[4]]*16+[solids[5],solids[3]]+solids
        ids={}
        pages=bytearray()
        for i,title in enumerate(('VRAM CHECKER','RGB BARS','TILE ADDRESS','SPRITE PRIORITY',
                                  'WORK RAM','CONTROLLER','PSG ISOLATION','FM ISOLATION')):
            cells=[0]*2048
            def text(y,s):
                for x,c in enumerate(s,(40-len(s))//2):
                    if c not in ids:
                        ids[c]=len(tiles); tiles.append(text_tile(c))
                    cells[y*64+x]=ids[c]
            text(2,'0'+str(i+1)+' / '+title)
            text(25,'B AND C NEXT   START EXIT' if i==5 else 'DPAD SELECT   START EXIT')
            for y in range(5,23):
                for x in range(40):
                    if i==0: cells[y*64+x]=35+15*((x+y)%2)
                    if i==1: cells[y*64+x]=35+(3,5,4,6,7,8,15,0)[x//5]
                    if i==2: cells[y*64+x]=35+((64*y+x)>>((y-5)//2))%16
                    if i==3: cells[y*64+x]=(0x8000 if x>=20 else 0)|40
            if i==4:
                text(9,'FF1000 TO FF11FF'); text(12,'GREEN PASS   RED FAIL')
                text(16,'256 WORD COUNTDOWN')
            if i==5: text(11,'U  D  L  R  B  C  A  S')
            if i>=6: text(13,'A OPEN SOUND LAB')
            pages.extend(struct.pack('>2048H',*cells))
        assert len(tiles)<=256
        a.append('diag_tiles',b''.join(tiles).ljust(8192,b'\0'))
        a.append('diag_maps',pages)
        a.append('diag_palette',struct.pack('>16H',0,0x200,0x422,14,0xe00,0xe0,0xee,0xe0e,
                                             0xee0,0x444,0x666,0x888,0xaaa,0xccc,0xeee,0xeee)*4)

def wire(i,axis,trail):
    t=math.tau*i/16
    if not axis:
        p=neon.cube(t,pulse=True)
        old=neon.cube(t-math.tau/16,pulse=True)
        return [[v if v!=1 or old[y][x]==1 else 5 for x,v in enumerate(row)] for y,row in enumerate(p)]
    p=[bytearray([1])*96 for _ in range(96)]
    for k in reversed(range(3 if trail else 1)):
        u=t-k*0.24
        vertices=[(0,-38,0),(0,38,0)]+[(34*math.cos(u+j*math.pi/2),0,34*math.sin(u+j*math.pi/2)) for j in range(4)]
        pts=[]
        for x,y,z in vertices:
            y,z=y*math.cos(u)-z*math.sin(u),y*math.sin(u)+z*math.cos(u)
            pts.append((48+x*125/(140-z),48+y*125/(140-z)))
        for j in range(4):
            x,y=pts[j+2]
            for b in (0,1,2+(j+1)%4):
                xx,yy=pts[b]
                for h in range(65):
                    p[round(y+(yy-y)*h/64)][round(x+(xx-x)*h/64)]=5-k if k else (9,13,15)[min(2,b)]
    return p
