#!/usr/bin/env python3
"""Apply TV Livre's small, reproducible branding patch to a pinned Kodi checkout."""
from pathlib import Path
import sys
import struct
import zlib

root = Path(sys.argv[1]).resolve()
version = root / "version.txt"
old = version.read_text()
assert "APP_PACKAGE org.xbmc.kodi" in old
version.write_text(old.replace("APP_PACKAGE org.xbmc.kodi", "APP_PACKAGE br.com.tvlivre.kodi"))

# Keep internal application/library name and addon API identical to upstream.
strings = root / "tools/android/packaging/xbmc/strings.xml.in"
s = strings.read_text()
assert '<string name="app_name">@APP_NAME@</string>' in s
strings.write_text(s.replace('<string name="app_name">@APP_NAME@</string>', '<string name="app_name">TV Livre</string>'))

colors = root / "addons/skin.estuary/colors/defaults.xml"
s = colors.read_text()
for a,b in {"FF0E597E":"FF0D1422","330BAA8E":"33223D42","FF1A2123":"FF182335","FF7ACAFE":"FF46E1B4","FF12A0C7":"FF19765E","8012A0C7":"8019765E","FFFFB70F":"FF46E1B4"}.items():
    assert a in s
    s = s.replace(a,b)
colors.write_text(s)

def chunk(name, data):
    return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name+data)&0xffffffff)

def icon(path, w, h):
    bg=(13,20,34,255)
    fg=(70,225,180,255)
    side=min(w,h)
    rows=bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            u=(x-(w-side)/2)/side
            v=(y-(h-side)/2)/side
            dx=max(.14-u,0,u-.86)
            dy=max(.27-v,0,v-.73)
            screen=dx*dx+dy*dy<=.055**2 and .085<=u<=.915 and .215<=v<=.785
            triangle=.41<=u<=.69 and abs(v-.5)<=(.69-u)*.56
            rows.extend(fg if screen and not triangle else bg)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(rows,9))+chunk(b"IEND",b""))

for p in (root/"tools/android/packaging/media").glob("drawable*/ic_launcher.png"):
    w,h=struct.unpack(">II",p.read_bytes()[16:24])
    icon(p,w,h)
for p in [root/"media/applaunch_screen.png",root/"media/icon80x80.png",root/"tools/android/packaging/media/drawable-xhdpi/banner.png"]:
    if p.exists():
        w,h=struct.unpack(">II",p.read_bytes()[16:24]);icon(p,w,h)
print("TV Livre branding applied; native Kodi runtime and addon API unchanged.")
