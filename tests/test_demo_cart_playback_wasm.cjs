/* Build approved cartridges, then run with a runtime core path. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const coreFile = path.resolve(process.argv[2] || 'site/core/genplus.js');
const preview = 'demo-cart/show-lab/build/playback-preview';
const {betaVersion, romFile} = JSON.parse(fs.readFileSync(path.join(preview, 'rom_report.json')));
assert.match(betaVersion, /^\d+\.\d+\.\d+[a-z]$/);
assert.equal(romFile, `VRAMpage-MD-Demo-Cart-v${betaVersion}.bin`);
const rom = fs.readFileSync(path.join(preview, romFile));
const manifest = JSON.parse(fs.readFileSync('site/cartridges.json'));
const demo = manifest.cartridges.find(cart => cart.id === manifest.defaultCartridge);
assert.equal(demo.version, betaVersion);
assert.deepEqual(rom, fs.readFileSync(path.join('site', demo.path)));
assert.equal(rom.toString('ascii', 0x120, 0x150).trimEnd(), `VRAMPAGE MD DEMO CART v${betaVersion}`);
assert.equal(rom.toString('ascii', 0x150, 0x180).trimEnd(), `VRAMPAGE MD DEMO CART v${betaVersion}`);

(async () => {
  for (const [region, fps] of [[1, 60], [2, 50]]) {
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
      if (button === 'START') input[15] = 1;
      core._wasm_input_update();
      core._tick();
      return core._sound();
    }
    function run(frames) { for (let i = 0; i < frames; i++) frame(); }
    function press(button) { frame(button); run(5); }
    function checkTitleFrames() {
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
      assert.equal(pixel(12, 68) & 0xffffff, 0, 'artwork stays out of the menu background');
      for (const y of [192, 213, 215]) {
        const rail = pixel(88, y);
        assert.notEqual(rail & 0xffffff, 0, `visible reference rail at row ${y}`);
        for (let x = 89; x < 256; x++)
          assert.equal(pixel(x, y), rail, `continuous footer rail at (${x}, ${y})`);
      }
    }
    let peak = 0;
    for (let i = 0; i < 25; i++) {
      const count = frame();
      for (const sample of left.subarray(0, count)) peak = Math.max(peak, Math.abs(sample));
    }
    assert.ok(peak > 0.0001, 'FM audio before the idle show');
    assert.equal(word(14), 0);
    checkTitleFrames();
    press('up'); // Wrap 01 to 06.
    press('A');
    checkTitleFrames();
    run(11 * fps);
    assert.equal(word(14), 0, 'Music Loop suppresses the idle attract show');
    press('START');
    press('up'); // 06 to 05.
    press('A');
    assert.equal(word(6), 0, 'PSG option pauses FM');
    press('START');
    assert.equal(word(6), 1, 'FM resumes when PSG mode exits');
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
    run(180 * fps);
    assert.equal(word(6), 1, 'Music is still active after a full loop');
    assert.ok(Math.abs(word(2) - before) <= 2, 'Tracker wraps after 180 seconds');
    console.log({region, peak, songIndex: word(2)});
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
