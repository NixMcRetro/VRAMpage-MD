"""Native PSG Sound Lab: register command records and a compact tile display."""
import random
import struct

import psg_scope
from neon import packed

MODES = ('SQUARE WAVE', 'WHITE NOISE', 'PERIODIC NOISE', 'ASCENDING SWEEP',
         'DESCENDING SWEEP', 'HIGH / LOW TONES', 'PULSED TONE',
         'THREE CHANNEL CHORD', 'REPEATING ARPEGGIO', 'CHANNEL ISOLATION')
ROWS = psg_scope.ROWS
MODE, PITCH, CHANNEL, LEVEL, REPEAT, PHASE, TICK, TRACE, NOISE_LATCH = range(0xFF0700, 0xFF0712, 2)


def records():
    """Sixteen pitches, sixteen phases, eight bytes per PSG record."""
    data = bytearray()
    for mode in range(len(MODES)):
        for pitch in range(16):
            for phase in range(16):
                note = pitch
                if mode == 3: note += phase
                if mode == 4: note += 15-phase
                if mode == 5: note += 12*(phase % 2)
                if mode == 8: note += (0,4,7,12)[phase % 4]
                def divider(semitones):
                    return round(762*2**(-semitones/12))
                middle = high = noise = 0
                low = divider(note)
                trace = 31-min(31,note)
                if mode == 1 or mode == 2:
                    noise = 0xE7 if mode == 1 else 0xE3
                    trace = (33 if mode == 1 else 37)+phase%4
                if mode == 6 and phase%2:
                    low = 0
                    trace = 32
                if mode == 7:
                    middle,high = divider(note+4),divider(note+7)
                data.extend(struct.pack('>4H',low,middle,high,trace<<8|noise))
    return data


def assets(font):
    tile_data,cells,palette,frames=psg_scope.assets(font)
    tiles=[tile_data[i:i+32] for i in range(0,len(tile_data),32)]
    indices={data:i for i,data in enumerate(tiles)}

    def tile(pixels,x,y):
        pattern=packed(pixels,x,y)
        if pattern not in indices:
            indices[pattern]=len(tiles)
            tiles.append(pattern)
        return indices[pattern]

    def text(pixels,x,y,value,colour):
        for ch in value:
            for dy,row in enumerate(font[ch]):
                for dx,bit in enumerate(row):
                    if bit=='1': pixels[y+dy][x+dx]=colour
            x+=6

    def strip(text_value,width,colour):
        pixels=[bytearray([1])*width*8 for _ in range(8)]
        for i,glyph in enumerate(text_value): text(pixels,i*8,0,glyph,colour)
        return struct.pack('>'+str(width)+'H',*(tile(pixels,x,0) for x in range(0,width*8,8)))

    ui=[bytearray([1])*320 for _ in range(224)]
    for inset,colour in ((0,10),(2,8)):
        left,right=16+inset,303-inset
        top,bottom=104+inset,219-inset
        for x in range(left,right+1): ui[top][x]=ui[bottom][x]=colour
        for y in range(top+1,bottom): ui[y][left]=ui[y][right]=colour
    text(ui,14,14,'PSG SOUND LAB',13)
    text(ui,238,14,'SN76489',12)
    text(ui,32,183,'D-PAD: MODE / PITCH',12)
    text(ui,32,195,'A: HOLD / REPEAT',15)
    text(ui,152,195,'B: CHANNEL',15)
    text(ui,232,195,'C: LEVEL',15)
    text(ui,32,207,'START: RETURN',13)
    for y in (*range(0,32,8),104,112,120,*range(176,224,8)):
        for x in range(0,320,8): cells[(y//8)*40+x//8]=tile(ui,x,y)

    # Continue the crest rails beside the preserved scope and period rows.
    for y in range(128,176,8):
        for x in (*range(0,32,8),*range(288,320,8)):
            cells[(y//8)*40+x//8]=tile(ui,x,y)

    rng=random.Random(76489)
    noise=[rng.randrange(3,21) for _ in range(16)]
    for frame in range(9):
        waveform=[bytearray([1])*256 for _ in range(32)]
        level=last=11
        for x in range(256):
            if x%16==0 or x%8==4:
                for y in range(0,24,4): waveform[y][x]=8
            if frame in range(1,5): level=noise[(x+frame*8)//3%16]
            if frame>=5: level=5 if (x+frame*3)%32<7 else 18
            for y in range(min(last,level),max(last,level)+1): waveform[y][x]=13
            last=level
            for y in range(27,32):
                if x%8!=7: waveform[y][x]=10 if frame and x//8<frame*3 else 8
        for y in range(0,32,8):
            for x in range(0,256,8): frames.extend(struct.pack('>H',tile(waveform,x,y)))

    labels=b''.join(strip(f'{i+1:02d} {name}',32,13) for i,name in enumerate(MODES))
    fields={
        'psg_lab_repeat':b''.join(strip(value,8,12) for value in ('HOLD','REPEAT')),
        'psg_lab_channel':b''.join(strip(value,8,12) for value in ('CH 1','CH 2','CH 3','NOISE','ALL 3')),
        'psg_lab_pitch':b''.join(strip(f'FREQ {i:02d}',8,12) for i in range(16)),
        'psg_lab_level':b''.join(strip(f'ATTN {i:02d}',8,12) for i in range(16)),
    }
    return b''.join(tiles),cells,palette,frames,labels,fields


def emit(asm,glints):
    """Emit the isolated player. A5 is PSG, A0/A1 are VDP, and D3 is input history."""
    def read(address,reg=0):
        asm.movea(4,address);asm.movew_ai_d(4,reg)

    def put(address,value):
        asm.movea(4,address);asm.movew_imm_ai(4,value)

    def lsr(reg,bits):
        asm.w(0xE048+((bits&7)<<9)+reg)

    def mute():
        for volume in (0x9F,0xBF,0xDF,0xFF): asm.moveb_imm_ai(5,volume)

    def tone(channel,label,with_level=True):
        asm.w(0x341E) # MOVE.W (A6)+,D2
        asm.tstw(2);asm.beq(label+'_mute')
        asm.movew_d_d(2,1);asm.andiw(1,15);asm.addiw(1,0x80+32*channel)
        asm.moveb_d_ai(1,5);lsr(2,4);asm.moveb_d_ai(2,5)
        if with_level:
            read(LEVEL);asm.addiw(0,0x90+32*channel);asm.moveb_d_ai(0,5)
        asm.bra(label+'_done')
        asm.label(label+'_mute');asm.moveb_imm_ai(5,0x9F+32*channel)
        asm.label(label+'_done')

    def field(label,col,row,words,offset_shift,reg=0):
        asm.lslw(reg,offset_shift)
        asm.movea_ref(2,label);asm.w(0xD4C0+reg) # ADDA.W Dn,A2
        asm.movel_imm_ai(0,0x40000003+col*0x20000+row*0x800000)
        asm.movew_imm_d(0,words-1);asm.bsr('copy_words')

    asm.label('psg_lab_start')
    asm.bsr('load_audio')
    for address,value in ((MODE,0),(PITCH,7),(CHANNEL,0),(LEVEL,4),(REPEAT,0),
                          (PHASE,0),(TICK,0),(TRACE,0)):
        put(address,value)
    asm.moveq(6,0)
    asm.bra('psg_lab_changed')

    asm.label('psg_lab_tick')
    asm.bsr('wait_vblank')
    asm.addq(6,1);glints('shooting_stars')
    asm.bsr('poll_buttons')
    asm.movew_d_d(2,1);asm.andiw(1,128);asm.bne('psg_lab_return')
    for mask,address,count,delta,label in (
        (1,MODE,len(MODES),-1,'prev_mode'),(2,MODE,len(MODES),1,'next_mode'),
        (4,PITCH,16,-1,'prev_pitch'),(8,PITCH,16,1,'next_pitch'),
        (64,REPEAT,2,1,'toggle_repeat'),(16,CHANNEL,4,1,'next_channel'),
        (32,LEVEL,16,1,'next_level')):
        prefix='psg_lab_'+label
        asm.movew_d_d(2,1);asm.andiw(1,mask);asm.beq(prefix+'_skip')
        read(address)
        if delta>0:
            asm.addq(0,1);asm.cmpiw(0,count);asm.bne(prefix+'_store')
            asm.moveq(0,0)
        else:
            asm.subq(0,1);asm.bpl(prefix+'_store');asm.moveq(0,count-1)
        asm.label(prefix+'_store');asm.movew_d_ai(0,4)
        if address==MODE: put(PHASE,0)
        asm.bra('psg_lab_changed')
        asm.label(prefix+'_skip')
    read(REPEAT);asm.tstw(0);asm.beq('psg_lab_water')
    read(TICK);asm.addq(0,1)
    asm.movea(2,0xA10001);asm.moveb_ai_d(2,1);asm.andib(1,0x40)
    asm.beq('psg_lab_ntsc')
    asm.cmpiw(0,7);asm.bra('psg_lab_tick_test')
    asm.label('psg_lab_ntsc');asm.cmpiw(0,8)
    asm.label('psg_lab_tick_test');asm.beq('psg_lab_phase')
    asm.movew_d_ai(0,4);asm.bsr('psg_lab_play');asm.bra('psg_lab_water')
    asm.label('psg_lab_phase')
    asm.movew_imm_ai(4,0)
    read(PHASE);asm.addq(0,1);asm.andiw(0,15);asm.movew_d_ai(0,4)
    asm.tstw(0);asm.bne('psg_lab_phase_play')
    put(NOISE_LATCH,0)
    asm.label('psg_lab_phase_play')
    asm.bsr('psg_lab_play');asm.bsr('psg_lab_draw_trace');asm.bra('psg_lab_water')

    asm.label('psg_lab_changed')
    put(TICK,0);put(NOISE_LATCH,0);mute();asm.bsr('psg_lab_play');asm.bsr('psg_lab_draw_trace')
    read(MODE);field('psg_lab_labels',4,14,32,6)
    read(REPEAT);field('psg_lab_repeat',4,15,8,4)
    read(MODE,1);read(CHANNEL)
    asm.cmpiw(1,7);asm.bne('psg_lab_label_noise');asm.moveq(0,4)
    asm.label('psg_lab_label_noise');asm.cmpiw(1,1);asm.beq('psg_lab_label_force_noise')
    asm.cmpiw(1,2);asm.bne('psg_lab_label_channel')
    asm.label('psg_lab_label_force_noise');asm.moveq(0,3)
    asm.label('psg_lab_label_channel');field('psg_lab_channel',12,15,8,4)
    read(PITCH);field('psg_lab_pitch',20,15,8,4)
    read(LEVEL);field('psg_lab_level',28,15,8,4)

    asm.label('psg_lab_water')
    asm.movew_d_d(6,0);asm.andiw(0,31);asm.lslw(0,5)
    asm.movea_ref(2,'scope_water');asm.w(0xD4C0)
    asm.movew_imm_ai(0,0x8F04);asm.movel_imm_ai(0,0x79600003)
    asm.movew_imm_d(0,15);asm.bsr('copy_words');asm.movew_imm_ai(0,0x8F02)
    asm.bra('psg_lab_tick')
    asm.label('psg_lab_return');mute();asm.rts()

    asm.label('psg_lab_play')
    read(MODE);asm.lslw(0,4);read(PITCH,1);asm.addw(1,0)
    asm.lslw(0,4);read(PHASE,1);asm.addw(1,0);asm.lslw(0,3)
    asm.movea_ref(6,'psg_lab_records');asm.w(0xDCC0)
    asm.w(0x302E);asm.w(6) # MOVE.W 6(A6),D0
    asm.movew_d_d(0,1);lsr(1,8);asm.movea(4,TRACE);asm.movew_d_ai(1,4)
    asm.andiw(0,255);asm.bne('psg_lab_noise')
    read(MODE);asm.cmpiw(0,7);asm.beq('psg_lab_chord')
    read(CHANNEL)
    for channel in range(3):
        asm.cmpiw(0,channel);asm.bne(f'psg_lab_channel_{channel}_skip')
        tone(channel,f'psg_lab_tone_{channel}');asm.rts()
        asm.label(f'psg_lab_channel_{channel}_skip')
    # Noise channel is clocked by muted Tone 3. Its pitch knob still applies.
    asm.w(0x3416) # MOVE.W (A6),D2
    asm.beq('psg_lab_noise_silence')
    read(PHASE);asm.andiw(0,3);asm.addiw(0,33)
    asm.movea(4,TRACE);asm.movew_d_ai(0,4)
    asm.movew_imm_d(0,0xE7)
    asm.label('psg_lab_noise')
    # Rewriting noise control resets the LFSR. Leave it running between
    # control changes and full pattern wraps so its slow clocks can be heard.
    read(NOISE_LATCH,1);asm.w(0xB041) # CMP.W D1,D0
    asm.beq('psg_lab_noise_clock_update')
    asm.movew_d_ai(0,4);asm.moveb_d_ai(0,5)
    asm.label('psg_lab_noise_clock_update');asm.moveb_imm_ai(5,0xDF)
    tone(2,'psg_lab_noise_clock',False)
    read(LEVEL);asm.addiw(0,0xF0);asm.moveb_d_ai(0,5);asm.rts()
    asm.label('psg_lab_noise_silence');asm.moveb_imm_ai(5,0xFF);asm.rts()
    asm.label('psg_lab_chord')
    for channel in range(3): tone(channel,f'psg_lab_chord_{channel}')
    asm.rts()

    asm.label('psg_lab_draw_trace')
    read(TRACE);asm.lslw(0,4);asm.lslw(0,4)
    asm.movea_ref(2,'scope_frames');asm.w(0xD4C0)
    for row in ROWS:
        asm.movel_imm_ai(0,0x40080003+row*0x800000)
        asm.movew_imm_d(0,31);asm.bsr('copy_words')
    asm.rts()
