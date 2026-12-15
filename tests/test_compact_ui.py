from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'site/index.html').read_text()
CSS = (ROOT / 'site/style.css').read_text()
JS = (ROOT / 'site/app.js').read_text()

class CompactWorkbenchTests(unittest.TestCase):
    def test_plain_interface_punctuation(self):
        for text in (HTML, JS, (ROOT / 'scripts/website_bundle.py').read_text()):
            self.assertNotRegex(text, r'\u00b7|&middot;|&#183;|&#x[bB]7;')
    def test_native_video_pixel_buffer_unchanged(self):
        self.assertIn('width="320" height="224"', HTML)
        self.assertIn('const GAME_WIDTH = 320, GAME_HEIGHT = 224', JS)
        self.assertIn('const SCREEN_WIDTH = 640, SCREEN_HEIGHT = 480', JS)
    def test_subtle_scanlines_by_default_with_native_pixel_bypass(self):
        self.assertIn('<option value="subtle" selected>Subtle</option>', HTML)
        self.assertIn('<option value="off">Off</option>', HTML)
        self.assertIn('id="scanlineOverlay" aria-hidden="true" hidden', HTML)
        self.assertIn('#scanlineOverlay[hidden]', CSS)
        self.assertEqual(CSS.count('repeating-linear-gradient'), 1)
        self.assertRegex(CSS, r'#scanlineOverlay\s*\{[^}]*repeating-linear-gradient')
        self.assertIn('overlay.hidden = !strength || raw || !sufficient', JS)
    def test_compact_viewport(self):
        self.assertIn('width:min(1680px', CSS)
        # v0.1.4 uses measured space after controls, not a fixed viewport share.
        self.assertIn('--window-display-height', CSS)
        self.assertIn('section.height - frame.height', JS)
        self.assertIn('calc(100vh * var(--picture-ratio, 1.4285714285714286))', CSS)
    def test_clean_restart_is_a_real_reset(self):
        self.assertIn('id="resetBtn"',HTML)
        self.assertEqual(HTML.count('>Clean Restart</button>'), 1)
        self.assertIn('1–9 toggle / Shift+1–9 hold / 0 next chip', HTML)
        self.assertIn('id="keyboardTarget"', HTML)
        self.assertIn('id="ramWriteMode"', HTML)
        self.assertIn('<option value="hold" selected>Hold While Pressed</option>', HTML)
        self.assertIn('<option value="pulse">8-Frame Pulse</option>', HTML)
        self.assertIn("$('resetBtn').addEventListener('click',cleanRestart)", JS)
        reset = re.search(r"async function cleanRestart\(\) \{([\s\S]*?)\n  \}", JS)
        self.assertIsNotNone(reset)
        self.assertIn('++romLoadGeneration;', reset.group(1))
        self.assertRegex(reset.group(1), r"startCartridge\(romBytes,loadedName,\{cleanRestart:true\}\)")
        self.assertIn("$('resetBtn').addEventListener('click',cleanRestart)", JS)
        start = re.search(r"async function startCartridge\([\s\S]*?(?=\n  async function loadLocalRom)", JS)
        self.assertIsNotNone(start)
        self.assertIn('emulator._start();', start.group(0))
        self.assertIn('const wasStarted=started;', start.group(0))
        self.assertIn('possibleVramResidue = false;', JS)
        self.assertIn('id="faultHint"',HTML)
    def test_compact_diagnostics_retain_log(self):
        self.assertIn('<details class="log-block">', HTML)
        self.assertIn('<details class="notes-block">', HTML)
        self.assertIn('id="experimentLog"', HTML)
        self.assertIn('id="clearLogBtn"', HTML)
    def test_fullscreen_does_not_resize_native_pixels(self):
        self.assertIn('document.fullscreenElement === displayViewport', JS)
        self.assertIn('canvas.width = videoWidth', JS)
        self.assertIn('canvas.height = videoHeight', JS)
        self.assertIn('window.addEventListener(\'resize\'', JS)

if __name__ == '__main__':
    unittest.main()
