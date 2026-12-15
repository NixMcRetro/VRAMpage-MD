#!/usr/bin/env python3
"""Build the original Demo Cart with the playback controls enabled."""
import os
from pathlib import Path
import runpy


if __name__ == '__main__':
    os.environ.pop('VRAMPAGE_HOOK_PREVIEW', None)
    os.environ['VRAMPAGE_PLAYBACK_PREVIEW'] = '0.4.1'
    runpy.run_path(str(Path(__file__).with_name('build_stable.py')), run_name='__main__')
