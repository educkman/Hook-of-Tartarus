"""Copies the game into this repo, links the files that only exist here (manifest, icons, font)
and writes sw.js, which makes the game work offline.
Usage: python3 build.py /path/to/index.html [--no-moira]
--no-moira makes a build without the returning killers (Moira's Mark), for example for an app store"""
import glob, hashlib, json, os, shutil, sys
here = os.path.dirname(os.path.abspath(__file__))
src = os.path.abspath(sys.argv[1])
os.chdir(here)
s = open(src, encoding='utf-8').read()

def swap(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old)
    s = s.replace(old, new)

if '--no-moira' in sys.argv:
    swap('let MOIRA=true;', 'let MOIRA=false;')
swap('</title>\n', '</title>\n<link rel="manifest" href="manifest.webmanifest">\n'
     '<link rel="icon" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-180.png">\n')
swap('<link href="https://fonts.googleapis.com/css2?family=Bangers&display=swap" rel="stylesheet">',
     "<style>@font-face{font-family:Bangers;font-weight:400;font-display:swap;src:url(fonts/bangers.woff2) format('woff2')}</style>")
i = s.rindex('</body>')
s = s[:i] + """<script>
/* offline: save the game on the phone. The build line on the first screen shows when it is ready */
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).catch(() => {});
  navigator.serviceWorker.ready.then(() => { const b = document.getElementById('buildTxt'); if (b) b.textContent += ' - works offline'; });
}
</script>
""" + s[i:]
open('index.html', 'w', encoding='utf-8').write(s)
music = os.path.join(os.path.dirname(src), 'music')
if os.path.isdir(music):
    shutil.copytree(music, 'music', dirs_exist_ok=True)
files = ['index.html', 'manifest.webmanifest', 'fonts/bangers.woff2'] + sorted(glob.glob('icon-*.png') + glob.glob('music/*.mp3'))
hashes = {f: hashlib.sha256(open(f, 'rb').read()).hexdigest()[:12] for f in files}
open('sw.js', 'w', encoding='utf-8').write(open('sw-template.js', encoding='utf-8').read().replace('__FILES__', json.dumps(hashes, indent=1)))
