"""Copies the game into this repo and links the files that only exist here (manifest and icons).
Usage: python3 build.py /path/to/index.html"""
import os, shutil, sys
s = open(sys.argv[1], encoding='utf-8').read()
tags = ('<link rel="manifest" href="manifest.webmanifest">\n'
        '<link rel="icon" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-180.png">\n')
assert s.count('</title>\n') == 1
if 'rel="manifest"' not in s:
    s = s.replace('</title>\n', '</title>\n' + tags)
open('index.html', 'w', encoding='utf-8').write(s)
music = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'music')
if os.path.isdir(music):
    shutil.copytree(music, 'music', dirs_exist_ok=True)
