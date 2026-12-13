"""Pulse Deck controls. Keep the YM2612, score clock and controller on the 68000."""
import struct

SEL, SOLO, RATE, END = 0xff0600, 0xff0602, 0xff0604, 0xff0606
MUTE, HOLD, LIVE = 0xff0610, 0xff0620, 0xff0630
INDEX = 0xff0002
LOW, HIGH = 24, 95


def indexed(score, pitch):
    # Pack each voice as a single byte. Use a MIDI note as a shared index into
    # the YM pitch table and the note/Hz readout. Keep holds distinct from rests.
    notes = {bytes(pitch(n)):n for n in range(LOW,HIGH+1)}
    notes.update({b'\0\0':0,b'\xff\0':255})
    result = bytearray(score)
    for row in range(0,len(score),16):
        for pos in range(row,row+12,2):
            struct.pack_into('>H',result,pos,notes[score[pos:pos+2]])
    return b"".join(result[i+1:i+13:2]+bytes(2) for i in range(0,len(result),16))


def assets(maps, tiles, font, pitch):
    """Add HUD cells to the existing Pulse Deck graphics without changing meter IDs."""
    from neon import packed
    cells = {tiles[i:i+32]:i//32 for i in range(0,len(tiles),32)}
    glyphs = dict(font)
    glyphs['#'] = ['01010','01010','11111','01010','11111','01010','01010']
    glyphs['>'] = ['10000','11000','11100','11110','11100','11000','10000']

    def label(s, fg=7, bg=1):
        result = []
        for ch in s:
            pixels = [[bg]+[fg if bit=='1' else bg for bit in row]+[bg,bg] for row in glyphs[ch]]
            pixels.append([bg]*8)
            data = packed(pixels,0,0)
            result.append(cells.setdefault(data,len(cells)))
        return result

    for m in maps:
        for y in (1,2,24,25,26,27):
            m[40*y:40*y+40] = label(' '*40)
        def write(x,y,s,fg):
            assert x+len(s)<=40
            m[40*y+x:40*y+x+len(s)] = label(s,fg)
        write(2,1,'YM2612 / PULSE DECK',5)
        write(26,1,'FM LAB',11)
        write(3,24,'TEMPO',6)
        write(22,24,'2 BAR LOOP',6)
        # Render both help lines with enough space between baselines.
        help_rows = [bytearray([1])*320 for _ in range(24)]
        for y,line,colour in ((3,'A SOLO   B MUTE   C HOLD   START BACK',7),
                              (14,'U/D SELECT   L/R TRACK OR EDIT',5)):
            for i,ch in enumerate(line):
                for dy,row in enumerate(glyphs[ch]):
                    for dx,bit in enumerate(row):
                        if bit=='1': help_rows[y+dy][17+8*i+dx]=colour
        for row in range(3):
            for x in range(40):
                tile = packed(help_rows,x*8,row*8)
                m[40*(25+row)+x] = cells.setdefault(tile,len(cells))

    data = {}
    def table(name, entries):
        assert len({len(line) for line in entries})==1
        data['fm_'+name] = b''.join(struct.pack('>'+str(len(line))+'H',*line) for line in entries)
    table('cursor',[label(' '),label('>',11)])
    table('arrow',[label(' ',bg=2),label('>',11,2)])
    table('no_meter',[label(' '*14,bg=2)])
    table('held_meter',[label('  PITCH LOCK  ',14,2)])
    table('loops',[label('OFF ',3),label('ON  ',14)])
    table('sakura_track_tempo',[label(f'{18*i:3d} BPM ',11) for i in range(16)])
    table('tempo',[label(f'{15*i:3d} BPM ',11) for i in range(16)])
    table('S',[label('  ',bg=2),label('S ',11,2)])
    entries=[]
    for n in range(128):
        if LOW<=n<=HIGH:
            name = 'C C# D D# E F F# G G# A A# B'.split()[n%12]+str(n//12-1)
            hz = round(440*2**((n-69)/12))
            entries.append([int.from_bytes(bytes(pitch(n)),'big')]+
                           label(f'{name:3} {hz:4d}HZ',6,2)+[0]*5)
        else:
            entries.append([0]+label('   REST   ',3,2)+[0]*5)
    entries[1]=[0]+label('   MUTED  ',10,2)+[0]*5
    entries[2]=[0]+label('   OFF    ',3,2)+[0]*5
    table('notes',entries)
    return b''.join(cells),data


def read(a,addr,d=0):
    a.w(0x3039+(d<<9));a.l(addr)  # MOVE.W absolute long,Dn


def put(a,addr,d=0):
    a.w(0x33c0+d);a.l(addr)  # MOVE.W Dn,absolute long


def reset(a):
    a.moveq(0,0)
    for addr in (SEL,SOLO,END):
        put(a,addr)
    for base in (MUTE,HOLD,LIVE):
        for i in range(6):
            put(a,base+i*2)
    a.moveq(0,8);put(a,RATE)
    a.rts()


def clock(a):
    read(a,0xff0014,1);a.cmpiw(1,2);a.bne('normal_clock')
    read(a,RATE,1);a.w(0xc2fc);a.w(288);a.bra('sum_clock')
    a.label('normal_clock');read(a,RATE,1);a.w(0xc2fc);a.w(120)
    a.label('sum_clock');a.addw(1,0)


def loop(a):
    # Tracker points at the next row. Check before the full-song wrap.
    read(a,END,1)
    a.beq('fm_no_loop')
    a.w(0xb041)  # CMP.W D1,D0
    a.bne('fm_no_loop')
    read(a,0xff0014,1);a.cmpiw(1,2);a.bne('base_loop')
    a.addiw(0,-32)
    a.label('base_loop');a.addiw(0,-32)
    a.label('fm_no_loop')


def voice(a,ch,ym_reg):
    """D0-D2 are scratch. A4 stays on the score, one byte per voice."""
    suffix = str(ch)
    key = ch if ch<3 else ch+1
    bank = 'ym_write_high' if ch>=3 else 'ym_write'
    offset = 2*ch
    a.moveq(2,0);a.w(0x141c)  # MOVE.B (A4)+,D2
    read(a,MUTE+offset);a.bne('fm_silent'+suffix)
    read(a,SOLO);a.beq('fm_enabled'+suffix)
    a.cmpiw(0,ch+1);a.bne('fm_silent'+suffix)
    a.label('fm_enabled'+suffix)
    read(a,HOLD+offset)
    a.beq('fm_score'+suffix)
    a.movew_d_d(0,2)
    # Retrigger decaying patches once a beat while the frequency is locked.
    read(a,LIVE+offset);a.w(0xb042)  # CMP.W D2,D0
    a.bne('fm_note'+suffix)
    read(a,INDEX);read(a,0xff0014,1);a.cmpiw(1,2);a.bne('normal_hold'+suffix)
    a.andiw(0,7);a.bra('hold_beat'+suffix)
    a.label('normal_hold'+suffix);a.andiw(0,3)
    a.label('hold_beat'+suffix);a.cmpiw(0,1);a.bne('fm_done'+suffix)
    a.bra('fm_note'+suffix)
    a.label('fm_silent'+suffix);a.moveq(2,0)
    a.label('fm_score'+suffix)
    a.cmpiw(2,255);a.beq('fm_done'+suffix)
    a.label('fm_note'+suffix)
    a.andiw(2,127);put(a,LIVE+offset,2)
    ym_reg(0x28,key)
    a.tstw(2);a.beq('fm_done'+suffix)
    # 32-byte note entries. Preserve A4 across lookup and YM writes.
    a.w(0x2f0c)  # MOVE.L A4,-(SP)
    import garden
    garden.dynamics(a,ch,bank)
    a.lslw(2,5);a.movea_ref(4,'fm_notes');a.w(0xd8c2)
    for reg in (0xa4,0xa0):
        a.moveq(1,0);a.w(0x121c)
        a.moveq(0,reg+ch%3);a.bsr(bank)
    a.w(0x285f)  # MOVEA.L (SP)+,A4
    ym_reg(0x28,0xf0+key)
    a.label('fm_done'+suffix)


def display(a):
    def draw(name,x,y,width,shift):
        a.lslw(0,shift)
        a.movea_ref(2,'fm_'+name);a.w(0xd4c0)  # ADDA.W D0,A2
        if name=='notes': a.w(0x548a)  # ADDQ.L #2,A2
        a.movel_imm_ai(0,0x40000003+((y*64+x)<<17))
        a.moveq(0,width-1);a.bsr('copy_words')

    def match(addr,value):
        read(a,addr);a.cmpiw(0,value)
        a.w(0x57c0);a.andiw(0,1)  # SEQ D0

    for i in range(8):
        x,y = (11,7+3*i) if i<6 else (1 if i==6 else 20,24)
        match(SEL,i);draw('arrow' if i<6 else 'cursor',x,y,1,1)
        if i>=6: continue
        suffix = str(i)
        match(SOLO,i+1);draw('S',26,y,2,2)
        read(a,MUTE+i*2);a.bne('fm_hide'+suffix)
        read(a,SOLO);a.beq('fm_active'+suffix)
        a.cmpiw(0,i+1);a.beq('fm_active'+suffix)
        a.label('fm_hide'+suffix)
        a.moveq(0,0);draw('no_meter',12,y,14,1)
        match(MUTE+i*2,0);a.addq(0);a.bra('fm_readout'+suffix)
        a.label('fm_active'+suffix)
        read(a,HOLD+i*2);a.beq('fm_normal'+suffix)
        a.moveq(0,0);draw('held_meter',12,y,14,1)
        a.label('fm_normal'+suffix)
        read(a,LIVE+i*2);a.andiw(0,127)
        a.label('fm_readout'+suffix)
        draw('notes',28,y,10,5)
    read(a,0xff0014);a.cmpiw(0,2);a.bne('base_speed')
    read(a,RATE);a.andiw(0,15);draw('sakura_track_tempo',9,24,8,4);a.bra('speed_done')
    a.label('base_speed');read(a,RATE);a.andiw(0,15);draw('tempo',9,24,8,4)
    a.label('speed_done')
    read(a,END);a.w(0x56c0);a.andiw(0,1);draw('loops',33,24,4,3)
    a.rts()


def controls(a):
    """Called by branch after poll_buttons. Track switches reuse the deck path."""
    def test(mask,label):
        a.movew_d_d(2,1);a.andiw(1,mask);a.bne(label)
    test(128,'fm_exit')
    test(1,'fm_up');test(2,'fm_down')
    read(a,SEL)
    a.cmpiw(0,6);a.beq('fm_speed')
    a.cmpiw(0,7);a.beq('fm_phrase')
    a.andiw(0,7);a.addw(0,0)
    # Voice selection is always 0..5. A4/A6 index the per-channel tables.
    a.movea(4,HOLD);a.w(0xd8c0)
    a.movea(6,MUTE);a.w(0xdcc0)
    test(64,'fm_solo');test(16,'fm_mute');test(32,'fm_hold')
    a.andiw(2,12);a.beq('music_menu_tick')
    a.movew_ai_d(4,0);a.beq('fm_switch')
    a.cmpiw(2,4);a.beq('fm_lower')
    a.cmpiw(0,HIGH);a.beq('music_menu_tick')
    a.addq(0);a.bra('fm_set_hold')
    a.label('fm_lower');a.cmpiw(0,LOW);a.beq('music_menu_tick')
    a.subq(0);a.bra('fm_set_hold')
    a.label('fm_exit')
    a.bsr('fm_reset');a.bra('whole_demo')
    a.label('fm_switch')
    a.bsr('fm_reset');a.bra('fm_change_track')
    a.label('fm_up');a.moveq(1,-1);a.bra('fm_select')
    a.label('fm_down');a.moveq(1,1)
    a.label('fm_select')
    read(a,SEL);a.addw(1,0);a.andiw(0,7);put(a,SEL);a.bra('music_menu_tick')
    a.label('fm_speed')
    a.andiw(2,12);a.beq('music_menu_tick')
    read(a,RATE);a.cmpiw(2,4);a.beq('fm_slower')
    a.cmpiw(0,12);a.beq('music_menu_tick')
    a.addq(0);a.bra('fm_set_rate')
    a.label('fm_slower');a.cmpiw(0,4);a.beq('music_menu_tick')
    a.subq(0)
    a.label('fm_set_rate');put(a,RATE);a.bra('music_menu_tick')
    a.label('fm_phrase')
    a.andiw(2,12);a.beq('music_menu_tick')
    read(a,END);a.bne('fm_clear_phrase')
    read(a,INDEX);a.subq(0)
    read(a,0xff0014,1);a.cmpiw(1,2);a.bne('base_phrase')
    # One bar of pickup, then groups of 64 rows. Include pickup on first loop.
    a.cmpiw(0,32);a.branch(0x6400,'after_pickup')
    a.moveq(0,64);a.bra('fm_set_phrase')
    a.label('after_pickup');a.addiw(0,-32);a.andiw(0,0xffc0);a.addiw(0,96)
    a.bra('fm_set_phrase')
    a.label('base_phrase');a.andiw(0,0xffe0);a.addiw(0,32)
    a.bra('fm_set_phrase')
    a.label('fm_clear_phrase');a.moveq(0,0)
    a.label('fm_set_phrase');put(a,END);a.bra('music_menu_tick')
    a.label('fm_solo')
    read(a,SEL);a.addq(0);read(a,SOLO,1)
    a.w(0xb041);a.bne('fm_set_solo')
    a.moveq(0,0)
    a.label('fm_set_solo');put(a,SOLO);a.bra('music_menu_tick')
    a.label('fm_mute')
    a.w(0x0a56);a.w(1)  # EORI.W #1,(A6)
    a.bra('music_menu_tick')
    a.label('fm_hold')
    a.movew_ai_d(4,0);a.bne('fm_release')
    a.w(0x302c);a.w(LIVE-HOLD)  # MOVE.W displacement(A4),D0
    a.bne('fm_set_hold');a.moveq(0,69);a.bra('fm_set_hold')
    a.label('fm_release');a.moveq(0,0)
    a.label('fm_set_hold');a.movew_d_ai(0,4);a.bra('music_menu_tick')
