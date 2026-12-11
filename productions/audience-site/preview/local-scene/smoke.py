"""Run the private bridge import smoke against a built observer. Requires Playwright and ffmpeg."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import gzip
import json
from pathlib import Path
import struct
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright, expect

def fixture_files(directory):
    count = 1
    header = struct.pack('<IIIBBBB', 0x5053474e, 2, count, 0, 12, 0, 0)
    # One centered, colored Gaussian with three nonzero axes.
    gaussian = bytes(9) + bytes([240, 255, 15, 25, 150, 145, 155, 128, 128, 128])
    (directory/'scene.spz').write_bytes(gzip.compress(header + gaussian, mtime=0))
    vertices = struct.pack('<9f', 0, 0, 0, 1, 0, 0, 0, 1, 0)
    scene = {'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0]}],
             'nodes':[{'mesh':0}],'meshes':[{'primitives':[{'attributes':{'POSITION':0}}]}],
             'buffers':[{'byteLength':36}],'bufferViews':[{'buffer':0,'byteLength':36}],
             'accessors':[{'bufferView':0,'componentType':5126,'count':3,'type':'VEC3','min':[0,0,0],'max':[1,1,0]}]}
    data = json.dumps(scene).encode()
    data += b' '*(-len(data)%4)
    chunks = struct.pack('<I4s', len(data), b'JSON') + data + struct.pack('<I4s', len(vertices), b'BIN\0') + vertices
    (directory/'prop.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 12+len(chunks)) + chunks)
    subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','sine=frequency=330:duration=0.3',str(directory/'cue.mp3')],check=True)
    return [directory/n for n in ('scene.spz','prop.glb','cue.mp3')]

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('observer', type=Path)
    parser.add_argument('--chromium')
    parser.add_argument('--save-fixtures',type=Path,help='Copy the three successfully imported sample files into this directory')
    parser.add_argument('--software-gpu', action='store_true')
    args = parser.parse_args()
    httpd = ThreadingHTTPServer(('127.0.0.1',0), partial(SimpleHTTPRequestHandler,directory=str(args.observer.parent)))
    Thread(target=httpd.serve_forever,daemon=True).start()
    flags = ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--in-process-gpu'] if args.software_gpu else []
    with sync_playwright() as p, TemporaryDirectory() as tmp:
        files = fixture_files(Path(tmp))
        browser = p.chromium.launch(executable_path=args.chromium,args=flags)
        page = browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce')
        errors, external = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('request', lambda req: external.append(req.url) if req.url.startswith(('http:','https:')) and not req.url.startswith(f'http://127.0.0.1:{httpd.server_port}/') else None)
        page.goto(f'http://127.0.0.1:{httpd.server_port}/'+args.observer.name)
        page.wait_for_function("window.__observerDebug?.state().phase==='EXPLORING'",timeout=90000)
        page.locator('#placesToggle').click()
        page.locator('[data-place="LOC-BRIDGE-MOUNTAIN-LAKE"]').click()
        panel = page.locator('#localSceneReview')
        panel.locator('summary').click()
        picker = panel.locator('input')
        picker.set_input_files(files)
        expect(panel.locator('[role=status]')).to_contain_text('1 splat and 1 GLB mesh',timeout=60000)
        page.wait_for_function("document.querySelector('#localSceneReview audio').readyState>=2")
        assert panel.locator('audio').evaluate("async a=>{await a.play();return !a.paused}")
        expect(page.locator('#fallback')).to_be_hidden()
        picker.set_input_files(files[:2])
        expect(panel.locator('[role=status]')).to_contain_text('previous scene is still loaded')
        broken_audio = Path(tmp)/'broken.mp3'
        broken_audio.write_bytes(b'invalid audio')
        picker.set_input_files([*files[:2],broken_audio])
        expect(panel.locator('[role=status]')).to_contain_text('could not decode',timeout=15000)
        expect(panel.locator('audio')).to_be_visible()
        panel.locator('button').click()
        expect(panel.locator('audio')).to_be_hidden()
        assert page.evaluate("window.__observerDebug.sourceUnchanged()")
        assert not errors and not external, (errors,external)
        print('Bridge import, local audio playback, failed replacement, removal and source preservation passed.')
        browser.close()
        if args.save_fixtures:
            args.save_fixtures.mkdir(parents=True, exist_ok=True)
            for sample in files:
                shutil.copyfile(sample, args.save_fixtures/sample.name)
    httpd.shutdown()
