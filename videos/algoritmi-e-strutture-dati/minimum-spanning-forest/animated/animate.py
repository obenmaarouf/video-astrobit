"""Render the narration-aligned visual track of the Astrobit MSF lesson."""
import argparse
from dataclasses import dataclass
from functools import lru_cache
import json
import math
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

BG, PANEL, BORDER = "#0e1117", "#151d29", "#2a384a"
TEXT, MUTED, BLUE, GREEN, AMBER, RED = "#e7edf5", "#a9b5c5", "#82aaff", "#69e0af", "#ffc583", "#ff8e8e"
ROOT = Path(__file__).parent
FONT_ROOT = Path("/usr/share/fonts/truetype/dejavu")
FPS = 30
SIGLA_FRAMES = 217


@dataclass
class Beat:
    time: float
    title: str
    caption: str
    elements: dict
    code: str | None
    lines: tuple


BEATS = []


def beat(t, title, caption, elements, code=None, lines=()):
    if BEATS and t <= BEATS[-1].time:
        raise ValueError(f"{title}: {t} follows {BEATS[-1].time}")
    BEATS.append(Beat(t, title, caption, dict(elements), code, tuple(lines)))


@lru_cache(maxsize=128)
def font(size, face):
    filename = {"mono": "DejaVuSansMono", "serif": "DejaVuSerif", "bold": "DejaVuSans-Bold",
                "sans": "DejaVuSans"}[face]
    return ImageFont.truetype(str(FONT_ROOT / f"{filename}.ttf"), size)


def chars(d, xy, s, sz=28, color=TEXT, face="sans", anchor="lt"):
    d.text(xy, s, font=font(sz, face), fill=color, anchor=anchor)


def lines_fit(d, value, width, size, face="sans"):
    rows = []
    for line in value.split("\n"):
        segment = ""
        for word in line.split(" "):
            candidate = (segment + " " + word).lstrip()
            if segment and d.textlength(candidate, font=font(size, face)) > width:
                rows.append(segment)
                segment = word
            else:
                segment = candidate
        rows.append(segment)
    return rows


def box(x, y, value, color=BLUE, w=126, h=62, kind="box"):
    return kind, (x, y, w, h), str(value), color


def label(x, y, value, color=MUTED, size=27):
    return "label", (x, y, size), str(value), color


def arrow(a, b, color=MUTED, value="", directed=True):
    return ("arrow" if directed else "edge"), (*a, *b), str(value), color


def get_pos(obj):
    return obj[1][:2]


def connect(elements, key, a, b, color=MUTED, value="", directed=True):
    first, last = elements[a], elements[b]
    x, y = get_pos(first)
    u, v = get_pos(last)
    dx, dy = u-x, v-y
    distance = math.hypot(dx, dy)
    if not distance:
        return
    dx, dy = dx/distance, dy/distance
    p = min(first[1][2] / (2 * max(abs(dx), .01)), first[1][3] / (2 * max(abs(dy), .01))) + 4
    q = min(last[1][2] / (2 * max(abs(dx), .01)), last[1][3] / (2 * max(abs(dy), .01))) + 7
    elements[key] = arrow((x+p*dx, y+p*dy), (u-q*dx, v-q*dy), color, value, directed)


def sequence(values, y, *, x=455, step=87, color=BLUE, prefix="node", w=65, links=True):
    objects = {}
    keys = []
    for i, value in enumerate(values):
        key = f"{prefix}:{value}"
        keys.append(key)
        objects[key] = box(x+(i-(len(values)-1)/2)*step, y, value, color, w=w, h=56)
    if links:
        for a,b in zip(keys, keys[1:]):
            connect(objects, f"{a}:next", a, b)
    return objects


def pointers(objects, tags, yoffset=-55):
    for name, node, color in tags:
        x, y = get_pos(objects[node])
        objects[name] = label(x, y+yoffset, name, color, 24)
        direction = 1 if yoffset < 0 else -1
        objects[name+":arrow"] = arrow((x,y+yoffset+direction*15), (x,y-direction*33), color)
    return objects


def draw_object(d, obj, ox, oy, scale):
    mode, coords, value, color = obj
    if mode in {"box", "node"}:
        x,y,w,h = coords
        cx,cy = ox+x*scale, oy+y*scale
        halfw,halfh = w*scale/2, h*scale/2
        rect = (cx-halfw,cy-halfh,cx+halfw,cy+halfh)
        if mode=="node":
            d.ellipse(rect, fill=BG, outline=color, width=4)
        else:
            d.rounded_rectangle(rect, radius=max(4, int(13*scale)), fill=BG, outline=color, width=3)
        face = "mono" if mode == "box" else "bold"
        size = min(int(29*scale), max(int(18*scale), int(w*scale/max(3,len(value)*.65))))
        chars(d,(cx,cy),value,size,TEXT,face,"mm")
    elif mode=="label":
        x,y,size = coords
        chars(d,(ox+x*scale,oy+y*scale),value,int(size*scale),color,
              "mono" if "_" in value or "\\" in value else "sans","mm")
    else:
        x,y,u,v = coords
        x,y,u,v = ox+x*scale,oy+y*scale,ox+u*scale,oy+v*scale
        d.line((x,y,u,v),fill=color,width=max(2,int(4*scale)))
        theta = math.atan2(v-y,u-x)
        if mode=="arrow":
            wing=12*scale
            d.polygon([(u,v), (u-wing*math.cos(theta-.52),v-wing*math.sin(theta-.52)),
                       (u-wing*math.cos(theta+.52),v-wing*math.sin(theta+.52))],fill=color)
        if value:
            mx,my=(x+u)/2+18*scale*math.sin(theta),(y+v)/2-18*scale*math.cos(theta)
            d.rounded_rectangle((mx-20*scale,my-16*scale,mx+20*scale,my+16*scale),
                                radius=5,fill=BG)
            chars(d,(mx,my),value,int(23*scale),color,"bold","mm")


def interpolate(old, new, f):
    result = {}
    ease = f*f*(3-2*f)
    for key in old.keys() | new.keys():
        a,b = old.get(key),new.get(key)
        if a and b and a[0]==b[0]:
            coords = tuple(x+(y-x)*ease for x,y in zip(a[1],b[1]))
            result[key] = (b[0],coords,b[2] if f>=.5 else a[2],b[3] if f>=.35 else a[3])
        elif b and f>=.35:
            result[key] = b
        elif a and f<.44:
            result[key] = a
    return result


@lru_cache(maxsize=64)
def base(title, code, marks):
    image = Image.new("RGB",(1920,1080),BG)
    d = ImageDraw.Draw(image)
    d.line((65,66,103,66),fill=BLUE,width=5)
    chars(d,(127,54),"ASTROBIT  /  ALGORITMI E STRUTTURE DATI",23,MUTED,"bold")
    chars(d,(64,117),title,53,TEXT,"serif")
    d.line((64,204,1856,204),fill=BORDER,width=2)
    if code:
        d.rounded_rectangle((64,239,914,875),radius=22,fill=PANEL,outline=BORDER,width=2)
        excerpt = EXCERPTS[code]
        chars(d,(90,263),f"{excerpt['file']}  ·  righe {excerpt['first']}–{excerpt['last']}",24,BLUE,"mono")
        d.line((90,303,885,303),fill=BORDER,width=1)
        source = excerpt["text"].splitlines()
        maxchars = max(map(len, source))
        size = min(25, int(786/(.603*max(1,maxchars+4))), int(515/(len(source)*1.25)))
        size = max(15,size)
        rowh = min(38,max(size+6,515//len(source)))
        for i, line in enumerate(source, excerpt["first"]):
            y = 322+(i-excerpt["first"])*rowh
            if i in marks:
                d.rounded_rectangle((79,y-4,898,y+rowh-5),radius=6,fill="#283951")
                d.line((79,y-3,79,y+rowh-6),fill=BLUE,width=4)
            chars(d,(92,y),f"{i:3d}  {line}",size,BLUE if i in marks else TEXT,"mono")
    return image


def frame(beat, elements):
    image = base(beat.title,beat.code,beat.lines).copy()
    d = ImageDraw.Draw(image)
    if beat.code:
        ox,oy,scale = 948,260,1
    else:
        ox,oy,scale = 375,218,1.30
    ordered = sorted(elements.items(), key=lambda item: (item[1][0] not in {"edge","arrow"}, item[0]))
    for _,obj in ordered:
        draw_object(d,obj,ox,oy,scale)
    d.rounded_rectangle((64,907,1856,1024),radius=19,fill=PANEL)
    d.line((89,933,89,996),fill=GREEN,width=5)
    rows=lines_fit(d,beat.caption,1695,30)
    assert len(rows)<=2, beat.caption
    for i,row in enumerate(rows):
        chars(d,(116,949-17*(len(rows)-1)+35*i),row,30,TEXT)
    return image


def command(*args):
    subprocess.run(args,check=True)


def video_frames(path):
    info = subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
                                    "stream=nb_frames","-of","csv=p=0",str(path)],text=True)
    return int(info.strip())


def encode(master, out):
    total = video_frames(master)
    first = round(BEATS[0].time*FPS)+SIGLA_FRAMES
    assert 0<first<total
    source_rows = [(max(first, round(b.time*FPS)+SIGLA_FRAMES),b) for b in BEATS]
    assert all(a<c for (a,_),(c,_) in zip(source_rows,source_rows[1:]))
    with tempfile.TemporaryDirectory(prefix="msf-v2-") as work:
        work = Path(work)
        manifest = []
        last_frame = first
        png_index = 0

        def add(img, hold):
            nonlocal png_index, last_frame
            name=f"{png_index:05}.png"
            png_index+=1
            img.save(work/name,compress_level=1)
            while hold>0:
                count=min(60,hold)
                manifest.extend((f"file {name}","option framerate 30",f"duration {count/FPS:.9f}"))
                last_frame+=count
                hold-=count

        previous=None
        for i,(start,b) in enumerate(source_rows):
            end=source_rows[i+1][0] if i+1<len(source_rows) else total
            assert last_frame==start
            transition=min(16,end-start-1) if previous and previous.title==b.title else 0
            for n in range(transition):
                stage=interpolate(previous.elements,b.elements,(n+1)/transition)
                add(frame(b,stage),1)
            hold=end-start-transition
            still=frame(b,b.elements)
            if i+1==len(source_rows):
                add(still,hold-1)
                add(still,1)
            else:
                add(still,hold)
            previous=b
        assert last_frame==total
        playlist=work/"visuals.ffconcat"
        playlist.write_text("ffconcat version 1.0\n"+"\n".join(manifest)+"\n")
        command("ffmpeg","-v","warning","-nostats","-y","-i",str(master),
                "-f","concat","-safe","0","-i",str(playlist),"-filter_complex_threads","2",
                "-filter_complex",
                f"[0:v]trim=end_frame={first},setpts=PTS-STARTPTS[opening];"
                "[1:v]format=yuv420p,setpts=PTS-STARTPTS[lesson];"
                f"[opening][lesson]concat=n=2:v=1:a=0,fps={FPS},"
                f"tpad=stop_mode=clone:stop_duration=0.1,trim=end_frame={total}[v]",
                "-map","[v]","-map","0:a:0","-c:a","copy","-c:v","libx264","-preset","superfast",
                "-crf","17","-pix_fmt","yuv420p","-bf","0","-fps_mode","cfr","-enc_time_base","1:30",
                "-g",str(2*FPS),"-keyint_min",str(2*FPS),"-sc_threshold","0",
                "-movflags","+faststart","-threads","5",str(out))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--master",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--stills",action="store_true")
    args=parser.parse_args()
    EXCERPTS=json.loads((ROOT/"source_excerpts.json").read_text())
    import sys
    sys.modules["animate"] = sys.modules[__name__]
    from storyboard import build
    build()
    if args.stills:
        args.output.mkdir(parents=True,exist_ok=True)
        for i,b in enumerate(BEATS):
            frame(b,b.elements).save(args.output/f"{i:03}.png",compress_level=1)
    else:
        encode(args.master,args.output)
