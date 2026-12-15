/* Build approved cartridges, then run with a runtime core path. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const coreFile = path.resolve(process.argv[2] || 'site/core/genplus.js');
// The optional approved-region selector partitions only independent native
// emulator instances. Without it the original complete CLI remains unchanged.
const approvedRegion = process.argv[3]?.match(/^--approved-region=(ntsc|pal)$/)?.[1];
if (process.argv[3]?.startsWith('--approved-region'))
  assert.ok(approvedRegion, 'Expected --approved-region=ntsc or --approved-region=pal');
const approved = process.argv[3] === undefined || approvedRegion !== undefined;
const candidate = process.argv[3] === '--0.4.1';
const fullInteractive = approved || candidate;
const manifest = JSON.parse(fs.readFileSync('site/cartridges.json'));
const demo = manifest.cartridges.find(cart => cart.id === manifest.defaultCartridge);
const version = approved ? demo.version : candidate ? '0.4.1' : process.argv[3]?.match(/^--(0\.3\.9[j-ms])$/)?.[1];
const interactive = fullInteractive || version === '0.3.9s';
const scope = !!version || process.argv[3] === '--psg-scope';
const neon = scope || fullInteractive || process.argv[3] === '--neon';
const blast = neon || process.argv[3] === '--afterburn';
const rows = fullInteractive ? 8 : blast ? 7 : 6;
const jukebox = blast || process.argv[3] === '--jukebox';
const nightDrive = jukebox || process.argv[3] === '--night-drive';
const polish = nightDrive || process.argv[3] === '--title-preview';
const preview = path.join('demo-cart/show-lab/build', version || (scope ? 'psg-scope' : neon ? 'neon' : blast ? 'afterburn' : jukebox ? 'jukebox' : nightDrive ? 'night-drive' : polish ? 'title-preview' : 'playback-preview'));
const {betaVersion, romFile} = JSON.parse(fs.readFileSync(path.join(preview, 'rom_report.json')));
if (fullInteractive) assert.equal(betaVersion,version); else assert.match(betaVersion, /^\d+\.\d+\.\d+[a-z]$/);
assert.equal(romFile, `VRAMpage-MD-Demo-Cart-v${betaVersion}.bin`);
const rom = fs.readFileSync(path.join(preview, romFile));
if (polish) {
  assert.equal(betaVersion, version || (scope ? '0.3.9i' : neon ? '0.3.9h' : blast ? '0.3.9g' : jukebox ? '0.3.9f' : nightDrive ? '0.3.9e' : '0.3.9d'));
}
if (approved) {
  assert.equal(demo.version, betaVersion);
  assert.deepEqual(rom, fs.readFileSync(path.join('site', demo.path)));
}
assert.equal(rom.toString('ascii', 0x120, 0x150).trimEnd(), `VRAMPAGE MD DEMO CART v${betaVersion}`);
assert.equal(rom.toString('ascii', 0x150, 0x180).trimEnd(), `VRAMPAGE MD DEMO CART v${betaVersion}`);

(async () => {
  const regions = [[1, 60], [2, 50]];
  if (fullInteractive) regions.unshift([1,60,true], [2,50,true]);
  for (const [region, fps, garden] of regions) {
    if (approvedRegion && region !== (approvedRegion === 'ntsc' ? 1 : 2)) continue;
    const core = await require(coreFile)({locateFile: name => path.join(path.dirname(coreFile), name)});
    core._init();
    assert.equal(core._set_region_request(region), 0);
    core.HEAPU8.set(rom, core._get_rom_buffer_ref(rom.length));
    core._start();
    const input = new Float32Array(core.HEAPF32.buffer, core._get_input_buffer_ref(), 32);
    const left = new Float32Array(core.HEAPF32.buffer, core._get_web_audio_l_ref(), 2048);
    const memory = new DataView(core.HEAPU8.buffer);
    const ram = core._get_logic_ram_ref();
    const word = offset => memory.getUint16(ram + offset, true);
    function frame(button) {
      input.fill(0);
      if (button === 'up') input[7] = -1;
      if (button === 'down') input[7] = 1;
      if (button === 'left') input[6] = -1;
      if (button === 'right') input[6] = 1;
      if (button === 'A') input[10] = 1;
      if (button === 'B') input[11] = 1;
      if (button === 'C') input[9] = 1;
      if (button === 'service') input[9] = input[10] = input[11] = input[15] = 1;
      if (button === 'next') input[9] = input[11] = 1;
      if (button === 'START') input[15] = 1;
      core._wasm_input_update();
      core._tick();
      return core._sound();
    }
    function run(frames) { for (let i = 0; i < frames; i++) frame(); }
    function press(button) { frame(button); run(5); }
    function deckRow(y, x, length) {
      const start = core._get_frame_buffer_ref() + 4*(y*640+x);
      return Buffer.from(core.HEAPU8.subarray(start, start+length*4)).toString('hex');
    }
    function checkMusicPanel() {
      if (!version) return checkTitleFrames();
      assert.equal(rom.length, fullInteractive ? 4194304 : 2097152);
      assert.equal(rom.readUInt32BE(0x1a4), rom.length-1);
      const levels = Array.from({length:6},()=>new Set());
      const beats = new Set();
      for (let i=0; i<fps*4; i++) {
        frame();
        beats.add(deckRow(28,176,128));
        levels.forEach((channel,j)=>channel.add(deckRow(60+24*j,112,96)));
      }
      assert.equal(beats.size,16,'one complete bar');
      for (const channel of levels) assert.ok(channel.size>=2,'each FM voice moves');
    }
    function checkTitleFrames(selected = -1) {
      const base = core._get_frame_buffer_ref();
      const pixel = (x, y) => memory.getUint32(base + (y * 640 + x) * 4, true);
      for (const [left, right, top, bottom] of [[8,143,64,167],[10,141,66,165]]) {
        const rail = pixel(left, top);
        assert.notEqual(rail & 0xffffff, 0, 'menu frame must be visible');
        for (let x = left; x <= right; x++) {
          assert.equal(pixel(x, top), rail, 'continuous menu frame top');
          assert.equal(pixel(x, bottom), rail, 'continuous menu frame bottom');
        }
        for (let y = top; y <= bottom; y++) {
          assert.equal(pixel(left, y), rail, 'continuous menu frame left');
          assert.equal(pixel(right, y), rail, 'continuous menu frame right');
        }
      }
      if (polish) {
        assert.equal(pixel(176, 56) & 0xffffff, 0, 'clean subtitle');
        assert.equal(pixel(11, 68) & 0xffffff, 0, 'black gap inside frame');
        if (selected < 0) {
          assert.equal(pixel(12, 127) & 0xffffff, 0, "no cursor in FM mode");
          assert.notEqual(pixel(25, 127) & 0xffffff, 0, "FM artwork visible");
        }
        for (let row = 0; selected >= 0 && row < rows; row++) {
          const y = fullInteractive ? 69 + 10 * row : 67 + 12 * row;
          for (let x = 12; x < 140; x++)
            assert.equal(Boolean(pixel(x, y) & 0xffffff), row === selected, 'single complete selection strip');
          if (row === selected)
            assert.notEqual(pixel(21, y + 3), pixel(20, y + 3), 'number visible over strip');
        }
      } else assert.equal(pixel(12, 68) & 0xffffff, 0, 'artwork stays out of the menu background');
      for (const y of [192, 213, 215]) {
        const rail = pixel(88, y);
        assert.notEqual(rail & 0xffffff, 0, `visible reference rail at row ${y}`);
        for (let x = 89; x < 256; x++)
          assert.equal(pixel(x, y), rail, `continuous footer rail at (${x}, ${y})`);
      }
    }
    if (garden) {
      run(38);
      press('up'); checkTitleFrames(7);
      press('A'); run(30);
      assert.equal(word(20),2);
      press('B'); press('C');
      assert.deepEqual([word(0x800),word(0x802)],[1,1]);
      for (let i=1;i<=5;i++) {
        press('A'); run(20);
        assert.equal(word(0x804),i%5);
        if (version === '0.4.1' && i===4) {
          const base = core._get_frame_buffer_ref();
          const pixel = (x,y) => memory.getUint32(base+4*(640*y+x),true);
          const bg = pixel(165,8);
          let titleInk=0, subtitleInk=0;
          for (let y=10; y<24; y++) {
            for (let x=160; x<174; x++) assert.equal(pixel(x,y),bg,`clear header gap at ${x},${y}`);
            for (let x=16; x<158; x++) titleInk += Number(pixel(x,y)!==bg);
            for (let x=174; x<304; x++) subtitleInk += Number(pixel(x,y)!==bg);
            for (let x=304; x<320; x++) assert.equal(pixel(x,y),bg,'subtitle fits right margin');
          }
          assert.ok(titleInk>100 && subtitleInk>50,'both header labels are actually rendered');
          console.log(`PASS: Sakura piano roll separated header, region ${region}`);
        }
      }
      press('START'); run(40);
      assert.equal(word(0x802),0);
      checkTitleFrames(7);
      console.log(candidate ? 'Candidate native playback completed:' : 'Approved native playback completed:', region === 1 ? 'NTSC' : 'PAL', 'garden');
      continue;
    }
    if (version === '0.3.9m' || interactive) {
      const cuts = [];
      let last = -1;
      for (let i=0; i<193*fps; i++) {
        frame();
        if (word(14) && word(16)!==last) {
          last=word(16);
          cuts.push([last,word(2)]);
        }
      }
      assert.deepEqual(cuts,[[0,81],[1,241],[2,481],[3,721],[4,1009],[5,1329]],
                       'the complete idle show cuts on the same beats in both regions');
      assert.equal(word(14),0);
      checkTitleFrames(0);
    }
    let peak = 0;
    for (let i = 0; i < 25; i++) {
      const count = frame();
      for (const sample of left.subarray(0, count)) peak = Math.max(peak, Math.abs(sample));
    }
    assert.ok(peak > 0.0001, 'FM audio before the idle show');
    assert.equal(word(14), 0);
    checkTitleFrames(0);
    if (interactive) {
      const state = i => word(0x500+2*i);
      for (let scene of [1,2,3,4,0]) {
        if (scene===0) for (let i=0;i<2;i++) press('down');
        press('A'); run(12);
        assert.equal(state(0),0,'launch does not take control');
        assert.equal(word(16),scene);
        press(['A','B','C'][scene%3]);
        assert.equal(state(0),1,'takeover');
        const before = word(2);
        if (scene===1) {
          press('left'); press('left');
          assert.equal(state(2),65535,'reverse spiral');
          press('A'); const paused=state(1); run(18);
          assert.equal(state(1),paused);
          press('B'); press('up');
          assert.equal(state(3),1); assert.equal(state(4),1);
          press('C'); assert.equal(state(2),1);
        } else if (scene===2) {
          for (let i=0;i<18;i++) frame('left');
          assert.equal(state(2),fullInteractive ? 65534 : 65524);
          press('down'); assert.equal(state(4),1);
          press('B'); assert.equal(state(3),1);
          press('A'); assert.equal(state(1),20);
          press('C'); assert.ok(state(2)>=(fullInteractive ? 1 : 10));
        } else if (scene===3) {
          for (let i=0;i<30;i++) frame('right');
          assert.equal(state(6),90);
          press('C'); assert.ok(state(9)>0);
          run(55); assert.equal(state(9),0); assert.equal(state(6),0);
        } else if (scene===4) {
          press('up'); press('C'); press('A');
          assert.deepEqual([state(10),state(4),state(5)],[1,1,1]);
          const paused=state(1); run(15); assert.equal(state(1),paused);
          press('right'); assert.notEqual(state(1),paused);
        } else {
          for (let i=0;i<48;i++) frame('right');
          assert.equal(state(6),104,'steering limit');
          press('A'); const parked=state(1); run(12);
          assert.equal(state(1),parked);
          press('B'); frame('C'); assert.equal(state(9),5);
          press('up'); assert.equal(word(16),5);
          press('down'); assert.equal(word(16),0);
        }
        assert.equal(word(16),scene);
        assert.ok(word(2)>before,'music runs through takeover');
        press('START'); run(12);
        checkTitleFrames(scene===0 ? 6 : scene-1);
        press('down');
        if (fullInteractive && scene===0) press('down');
      }
    }
    if (neon) {
      press('A');
      for (let scene = 1; scene <= 4; scene++) {
        run(8);
        assert.equal(word(16), scene);
        const poses = new Set();
        // The 768-frame helix and lettering move outside the centre crop.
        const swarm = scene === 3 && version && version >= '0.3.9k';
        for (let i = 0; i < (swarm ? 740 : 200); i++) {
          frame();
          const base = core._get_frame_buffer_ref();
          let hash = 0;
          for (let y = swarm ? 0 : 64; y < (swarm ? 224 : 160); y += 3)
            for (let x = swarm ? 0 : 112; x < (swarm ? 320 : 208); x += 3)
              hash = Math.imul(hash, 31) + memory.getUint32(base + 4*(640*y+x), true) | 0;
          poses.add(hash);
        }
        assert.ok(poses.size >= (swarm ? 500 : [0,15,48,150,32][scene]), 'animated scene '+scene+' poses '+poses.size);
        if (scene < 4) press('right');
      }
      press('A'); // Interactive prism bend
      press('START');
      run(8);
      checkTitleFrames(0);
    }
    if (polish) {
      for (let i = 1; i <= rows; i++) {
        press('down');
        checkTitleFrames(i % rows);
      }
    }
    press('up');
    if (blast) {
      if (fullInteractive) { checkTitleFrames(7); press('up'); }
      checkTitleFrames(6);
      press('A');
      run(12);
      function sample(x, y) {
        return memory.getUint32(core._get_frame_buffer_ref() + 4*(y*640+x), true) & 0xffffff;
      }
      const sunset = sample(0,0);
      const frames = new Set();
      for (let i = 0; i < 60; i++) {
        frame();
        const road = [];
        for (let x = 0; x < 320; x += 2) road.push(sample(x, 154), sample(x, 188));
        // The fixed camera keeps the car still. Include approaching traffic and signs.
        if (interactive) for (let y = 106; y < 220; y += 4)
          for (let x = 0; x < 320; x += 4) road.push(sample(x,y));
        frames.add(road.join());
      }
      assert.ok(frames.size > 45, 'road and sprites animate through the curve');
      press('left');
      run(12);
      assert.equal(word(16), 5);
      assert.notEqual(sample(0,0), sunset, 'night palette');
      press('START');
      run(12);
      checkTitleFrames(6);
      press('up');
    }
    if (polish) checkTitleFrames(5);
    press('A');
    checkMusicPanel();
    if (jukebox) {
      function title() {
        if (version) return deckRow(29,14,138);
        const start = core._get_frame_buffer_ref() + (136 * 640 + 16) * 4;
        return core.HEAPU8.slice(start, start + 7 * 640 * 4);
      }
      const brass = title();
      const start = word(2);
      run(10 * fps);
      assert.ok(Math.abs(word(2) - start - 80) <= 1, 'Brass Transit advances at 120 BPM');
      run(170 * fps);
      assert.ok(Math.abs(word(2) - start) <= 2, 'Brass Transit loops in FM mode');
      assert.equal(word(20), 0);
      for (let i = 0; i < 30; i++) frame('right');
      run(5);
      assert.equal(word(20), 1, 'held direction switches only once');
      checkMusicPanel();
      assert.notDeepEqual(title(), brass);
      let nightPeak = 0;
      for (let i = 0; i < fps; i++) {
        const count = frame();
        for (const sample of left.subarray(0, count)) nightPeak = Math.max(nightPeak, Math.abs(sample));
      }
      assert.ok(nightPeak > 0.0001, 'Night Drive plays after switching');
      press('left');
      assert.equal(word(20), 0);
      assert.deepEqual(title(), brass);
      press('right');
      assert.equal(word(20), 1);
    }
    run(11 * fps);
    assert.equal(word(14), 0, 'Music Loop suppresses the idle attract show');
    press('START');
    if (polish) checkTitleFrames(5);
    press('up'); // 06 to 05.
    press('A');
    assert.equal(word(6), 0, 'PSG option pauses FM');
    if (interactive) {
      assert.equal(word(0x708),0);
      run(9*fps);
      assert.equal(word(6),0,'Hold keeps FM off indefinitely');
      assert.equal(word(0x70a),0);
      press('A');
      for (let i=0; i<10; ++i) {
        assert.equal(word(0x700), i);
        let audible = false;
        for (let j=0; j<40; ++j) {
          const count = frame();
          audible ||= left.subarray(0,count).some(v => Math.abs(v)>0.001);
        }
        assert.ok(audible,'PSG signal '+i);
        assert.ok(word(0x70a)>0,'Repeat advances the signal');
        press('down');
      }
      press('right'); press('B'); press('C');
      assert.deepEqual([word(0x702),word(0x704),word(0x706)],[8,1,5]);
      press('A');
      const held = word(0x70a);
      run(fps);
      assert.equal(word(0x70a),held);
    } else if (scope) {
      const trace = new Set(), meter = new Set(), water = new Set();
      const row = y => {
        const start = core._get_frame_buffer_ref() + (y * 640 + 32) * 4;
        return Buffer.from(core.HEAPU8.subarray(start, start + 256 * 4)).toString('hex');
      };
      let audible = false;
      for (let i = 0; i < 68; i++) {
        const samples = frame();
        audible ||= left.subarray(0, samples).some(sample => Math.abs(sample) > 0.001);
        assert.equal(word(6), 0);
        trace.add(row(131));
        meter.add(row(172));
        water.add(row(94));
      }
      assert.ok(audible, 'PSG produces PCM');
      assert.equal(trace.size, 32, 'all square wave widths');
      assert.equal(meter.size, 32, 'all period steps');
      assert.ok(water.size >= 5, 'water ripples');
      press('START');
      run(8);
      checkTitleFrames(4);
      assert.equal(word(6), 1);
      press('A');
      run(7 * fps);
      assert.equal(word(6), 0, 'sweep still playing');
      run(2 * fps);
      checkTitleFrames(4);
      assert.equal(word(6), 1, 'automatic return resumes FM');
      press('A');
    }
    press('START');
    assert.equal(word(6), 1, 'FM resumes when PSG mode exits');
    if (jukebox) assert.equal(word(20), 1, 'PSG preserves Night Drive selection');
    run(11 * fps);
    assert.equal(word(14), 1, 'Idle advances the title to the visual show');
    assert.equal(word(16), 0, 'Intro');
    const songIndex = word(2);
    press('right'); assert.equal(word(16), 1);
    for (let i = 0; i < 30; i++) frame('down');
    assert.equal(word(16), 2, 'Holding a direction skips only one scene');
    press('left'); assert.equal(word(16), 1);
    press('up'); assert.equal(word(16), 0);
    press('left'); assert.equal(word(16), 5, 'Previous wraps from intro to finale');
    press('right'); assert.equal(word(16), 0, 'Next wraps from finale to intro');
    assert.ok(word(2) >= songIndex, 'Scene skip preserves soundtrack position');
    press('START'); assert.equal(word(14), 0);
    const before = word(2);
    if (nightDrive) {
      run(10 * fps);
      assert.ok(Math.abs(word(2) - before - 80) <= 1, '120 BPM sixteenth notes');
      run(170 * fps);
    } else run(180 * fps);
    assert.equal(word(6), 1, 'Music is still active after a full loop');
    assert.ok(Math.abs(word(2) - before) <= 2, 'Tracker wraps after 180 seconds');
    if (interactive) {
      press('START'); run(18);
      press('service'); run(15);
      for (let i=1; i<=7; ++i) {
        press(i===6?'next':'right'); run(10);
        assert.equal(word(0x510),i);
      }
      press('A'); run(15); press('A'); press('C'); run(20);
      assert.equal(word(0x602),1);
      assert.ok(word(0x620)>0);
      assert.equal(word(0x630),word(0x620));
      for (let i=1;i<6;++i) assert.equal(word(0x630+2*i),0);
      const pitch = word(0x620);
      press('right'); assert.equal(word(0x620),pitch+1);
      press('B'); run(10); assert.equal(word(0x630),0);
      press('up'); press('left');
      assert.ok(word(0x606)>0);
      press('up'); press('right'); assert.equal(word(0x604),9);
      run(5*fps);
      assert.ok(word(2)<=word(0x606) && word(2)>word(0x606)-32);
      press('START'); run(10);
      assert.deepEqual([word(0x602),word(0x604),word(0x606)],[0,8,0]);
    }
    console.log({region, peak, songIndex: word(2)});
    if (fullInteractive) console.log(candidate ? 'Candidate native playback completed:' : 'Approved native playback completed:', region === 1 ? 'NTSC' : 'PAL', 'full');
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
