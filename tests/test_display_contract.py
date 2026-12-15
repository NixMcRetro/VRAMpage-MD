"""Regression checks for video canvas sizing and fullscreen wiring (stdlib only)."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DisplayContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / 'site' / 'index.html').read_text()
        cls.css = (ROOT / 'site' / 'style.css').read_text()
        cls.js = (ROOT / 'site' / 'app.js').read_text()

    def test_native_canvas_geometry(self):
        self.assertRegex(self.html, r'<canvas\s+id="screen"\s+width="320"\s+height="224"')
        self.assertIn('const GAME_WIDTH = 320, GAME_HEIGHT = 224;', self.js)
        self.assertIn('const SCREEN_WIDTH = 640, SCREEN_HEIGHT = 480;', self.js)
        # v0.1.3 routes pixels through the tested display adapter, not direct copying.
        self.assertIn('src="framebuffer.js"', self.html)
        self.assertIn('frameAdapter.copyActiveFrame(', self.js)

    def test_fullscreen_targets_container_not_canvas(self):
        self.assertIn('id="displayViewport"', self.html)
        self.assertIn('displayViewport.requestFullscreen()', self.js)
        self.assertNotIn('canvas.requestFullscreen()', self.js)
        self.assertIn('#displayViewport:fullscreen', self.css)
        self.assertIn('aspect-ratio:var(--picture-ratio, 1.4285714285714286)', self.css)

    def test_resize_restores_native_buffer(self):
        for text in ['canvas.width = videoWidth', 'canvas.height = videoHeight',
                     "window.addEventListener('resize', scheduleDisplayRefresh)",
                     "document.addEventListener('fullscreenchange', scheduleDisplayRefresh)",
                     'ResizeObserver(scheduleDisplayRefresh)', 'drawActiveVideo()']:
            self.assertIn(text, self.js)

    def test_optional_scanlines_are_presentation_only_and_core_inputs_intact(self):
        self.assertIn('id="scanlineOverlay" aria-hidden="true" hidden', self.html)
        self.assertIn('<option value="subtle" selected>Subtle</option>', self.html)
        self.assertIn('<option value="off">Off</option>', self.html)
        self.assertIn('pointer-events:none', self.css)
        self.assertIn('#screenPlaceholder:not([hidden]) + #scanlineOverlay', self.css)
        presentation = self.js.split('function updateScanlines() {', 1)[1].split('function updateFullscreenDisplay()', 1)[0]
        self.assertNotIn('ctx.', presentation)
        self.assertNotIn('emulator.', presentation)
        self.assertNotIn('imageData', presentation)
        self.assertIn('period * (window.devicePixelRatio || 1) >= 2', presentation)
        self.assertIn('overlay.hidden = !strength || raw || !sufficient', presentation)
        self.assertIn('image-rendering:pixelated', self.css)
        for element_id in ['screenPlaceholder', 'romFile', 'resetBtn', 'pauseBtn',
                           'soundBtn', 'fullscreenBtn', 'pinGrid', 'presetGrid',
                           'disconnectBtn', 'experimentLog', 'powerLed', 'powerLabel',
                           'connectionLabel', 'readCount', 'writeCount', 'fpsIndicator']:
            self.assertIn(f'id="{element_id}"', self.html)


if __name__ == '__main__':
    unittest.main()
