#!/usr/bin/env python3
"""Make the movie for a case with no TESS event to film: a screen recording of the nested-orbits player.

    python3 site/tools/make_system_movie.py TTC-0043

Builds nothing itself: it serves site/_site (run `python3 site/build.py` first), opens the case page, scrolls to the
player's panels and eases the time-speed slider from 1 day a second up to about 80,000 years a second over ~30 seconds,
so the slow orbits finally move. Writes site/content/case-images/<folder>/movie.mp4, movie-poster.png and
movie.json (with "animation": true, which the case page captions as a player recording, not TESS images).
Needs playwright and ffmpeg.
"""
import datetime
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import functools

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SITE = os.path.join(ROOT, 'site', '_site')
SECONDS, W, H = 30, 1100, 860


def main():
    from playwright.sync_api import sync_playwright
    cid = sys.argv[1]
    folder = cid
    slug = cid.lower()
    out = os.path.join(ROOT, 'site', 'content', 'case-images', folder)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SITE)
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    tmp = tempfile.mkdtemp()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None)
        ctx = b.new_context(viewport={'width': W, 'height': H}, record_video_dir=tmp, record_video_size={'width': W, 'height': H})
        pg = ctx.new_page()
        pg.goto(f'http://127.0.0.1:{srv.server_port}/cases/{slug}/')
        pg.wait_for_selector('#system-sim .sysctl')
        pg.evaluate("document.querySelector('#system-sim .sysctl').scrollIntoView({block:'start'})")
        pg.evaluate("document.querySelectorAll('header,.sticky,.casebar,nav').forEach(function(e){if(getComputedStyle(e).position==='sticky'||getComputedStyle(e).position==='fixed')e.style.display='none'})")
        pg.evaluate("document.querySelector('#system-sim .sysctl').scrollIntoView({block:'start'})")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(out, 'movie-poster.png'))
        pg.evaluate("""(function(s){var sp=document.querySelector('#system-sim [data-sys=speed]');var t0=performance.now();
          (function f(){var u=Math.min(1,(performance.now()-t0)/(s*1000));sp.value=0+u*u*(3-2*u)*7.5;if(u<1)requestAnimationFrame(f)})()})(%d)""" % SECONDS)
        pg.wait_for_timeout(SECONDS * 1000 + 1500)
        ctx.close()
        b.close()
    srv.shutdown()
    webm = [f for f in os.listdir(tmp) if f.endswith('.webm')][0]
    mp4 = os.path.join(out, 'movie.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1.0', '-i', os.path.join(tmp, webm), '-an', '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p', '-crf', '28', '-movflags', '+faststart', mp4], check=True)
    shutil.rmtree(tmp)
    meta = {'file': 'movie.mp4', 'poster': 'movie-poster.png', 'width': W, 'height': H, 'animation': True,
            'seconds': SECONDS, 'source': 'screen recording of the nested-orbits player (site/static/system.js) on the case page',
            'made_by': f'python3 site/tools/make_system_movie.py {cid}',
            'fetched_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
    json.dump(meta, open(os.path.join(out, 'movie.json'), 'w'), indent=1)
    print('wrote', mp4, os.path.getsize(mp4) // 1024, 'KB')


if __name__ == '__main__':
    main()
