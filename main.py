import math, os, struct, zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)
FONT = {
"A": ["01110","10001","10001","11111","10001","10001","10001"],
"E": ["11111","10000","10000","11110","10000","10000","11111"],
"F": ["11111","10000","10000","11110","10000","10000","10000"],
"G": ["01110","10001","10000","10111","10001","10001","01111"],
"H": ["10001","10001","10001","11111","10001","10001","10001"],
"I": ["01110","00100","00100","00100","00100","00100","01110"],
"N": ["10001","11001","10101","10011","10001","10001","10001"],
"O": ["01110","10001","10001","10001","10001","10001","01110"],
"P": ["11110","10001","10001","11110","10000","10000","10000"],
"R": ["11110","10001","10001","11110","10100","10010","10001"],
"S": ["01111","10000","10000","01110","00001","00001","11110"],
"T": ["11111","00100","00100","00100","00100","00100","00100"],
"0": ["01110","10001","10011","10101","11001","10001","01110"],
"3": ["11110","00001","00001","01110","00001","00001","11110"],
":": ["00000","00100","00100","00000","00100","00100","00000"],
" ": ["00000"] * 7,
}

def rect(x, y, w, h, c):
    x, y, w, h = int(x*S), int(y*S), int(w*S), int(h*S)
    x0, x1 = max(0, x), min(W, x+w)
    if x1 <= x0: return
    row = bytes(c) * (x1-x0)
    for yy in range(max(0, y), min(H, y+h)):
        i = (yy*W + x0) * 3
        buf[i:i+len(row)] = row

def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy-ry)*S), int((cy+ry)*S)+1):
        t = (yy/S - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        rect(cx-dx, yy/S, dx*2, 1/S+0.6, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
        y = yy/S; xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]+pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            rect(a, y, b-a, 1/S+0.6, c)

def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2-x1, y2-y1)*S))
    for i in range(n+1):
        t = i/n
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, w/2, c)

def ring(cx, cy, r, w, c, a1=0, a2=360):
    n = 220; prev = None
    for i in range(n+1):
        a = math.radians(a1 + (a2-a1)*i/n)
        p = (cx + r*math.cos(a), cy + r*math.sin(a))
        if prev: line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

def text(x, y, s, scale, c, align="left"):
    w = len(s)*6*scale - scale
    if align == "center": x -= w/2
    for ch in s.upper():
        for r, row in enumerate(FONT.get(ch, FONT[" "])):
            for col, bit in enumerate(row):
                if bit == "1": rect(x+col*scale, y+r*scale, scale, scale, c)
        x += 6*scale

def arc_text(cx, cy, r, s, scale, c, center_deg, spread_deg, flip=False):
    n = len(s)
    for i, ch in enumerate(s.upper()):
        t = 0.5 if n == 1 else i/(n-1)
        ang = center_deg + (t-0.5)*spread_deg*( -1 if flip else 1)
        a = math.radians(ang)
        x = cx + r*math.cos(a); y = cy + r*math.sin(a)
        text(x, y-3.5*scale, ch, scale, c, "center")

def star(cx, cy, r, c):
    pts = []
    for i in range(10):
        a = -math.pi/2 + i*math.pi/5
        rr = r if i % 2 == 0 else r*0.45
        pts.append((cx+rr*math.cos(a), cy+rr*math.sin(a)))
    poly(pts, c)

NAVY = (13, 27, 56); DEEP = (8, 17, 38); CREAM = (250, 238, 205)
ORANGE = (244, 145, 54); RED = (214, 69, 58); TEAL = (52, 168, 164)
GOLD = (250, 196, 76)

def scene():
    rect(0, 0, 1024, 1024, DEEP)
    # background stars outside patch
    for (x, y, r) in [(70,90,7),(950,80,8),(60,930,8),(960,940,7),(120,520,5),(905,500,5)]:
        star(x, y, r, GOLD)
    # patch disc
    ellipse(512, 512, 452, 452, CREAM)
    ellipse(512, 512, 430, 430, RED)
    ellipse(512, 512, 408, 408, NAVY)
    # stitched ring
    for i in range(72):
        a = math.radians(i*5)
        x, y = 512+388*math.cos(a), 512+388*math.sin(a)
        ellipse(x, y, 7, 7, CREAM)
    # inner stars
    for (x, y, r) in [(250,360,12),(790,340,14),(205,610,10),(825,620,11),
                      (330,250,9),(700,245,9),(512,205,10)]:
        star(x, y, r, GOLD)
    # crescent moon top-left of emblem
    ellipse(318, 430, 62, 62, GOLD)
    ellipse(348, 412, 56, 56, NAVY)
    # orbit ring behind robot
    prev = None
    for i in range(181):
        a = math.radians(i*2)
        x = 512 + 300*math.cos(a); y = 545 + 105*math.sin(a) - 55*math.cos(a)
        if prev: line(prev[0], prev[1], x, y, 10, ORANGE)
        prev = (x, y)
    ellipse(800, 452, 20, 20, RED)  # satellite dot on orbit
    ellipse(800, 452, 9, 9, CREAM)

    # ---- robot operator ----
    # shoulders / suit
    poly([(365, 790), (660, 790), (620, 660), (405, 660)], TEAL)
    poly([(465, 660), (560, 660), (545, 790), (480, 790)], CREAM)
    ellipse(512, 725, 26, 26, RED)
    star(512, 725, 16, GOLD)
    rect(480, 640, 65, 42, (196, 205, 212))  # neck
    # head
    rect(372, 360, 280, 285, CREAM)
    ellipse(512, 360, 140, 42, CREAM)
    ellipse(512, 645, 140, 42, CREAM)
    rect(392, 385, 240, 235, NAVY)  # face screen
    ellipse(512, 385, 120, 34, NAVY)
    ellipse(512, 620, 120, 34, NAVY)
    # antenna with star
    line(512, 330, 512, 262, 12, ORANGE)
    star(512, 238, 34, GOLD)
    # ears / headset
    rect(338, 455, 42, 110, RED); rect(644, 455, 42, 110, RED)
    ring(512, 500, 178, 20, RED, 180, 360)
    # mic boom to mouth
    line(665, 560, 590, 605, 11, ORANGE)
    ellipse(582, 608, 17, 17, ORANGE)
    # glowing eyes, calm night-shift look
    ellipse(455, 485, 30, 36, TEAL); ellipse(570, 485, 30, 36, TEAL)
    ellipse(455, 485, 14, 18, CREAM); ellipse(570, 485, 14, 18, CREAM)
    line(420, 438, 490, 438, 10, GOLD); line(535, 438, 605, 438, 10, GOLD)
    # mouth: small flat line, unbothered
    line(478, 572, 545, 572, 11, CREAM)
    ellipse(425, 545, 22, 12, (244, 154, 140)); ellipse(600, 545, 22, 12, (244, 154, 140))
    # coffee cup, right of emblem
    rect(690, 665, 72, 84, CREAM)
    rect(690, 665, 72, 22, RED)
    ring(774, 708, 26, 11, CREAM, -80, 80)
    star(726, 716, 16, ORANGE)
    # wrench / tool left
    line(275, 745, 330, 665, 19, ORANGE)
    ring(338, 653, 28, 16, ORANGE, 40, 330)

    # lettering: arched top, straight banner bottom (legible at patch size)
    arc_text(512, 512, 330, "NIGHT SHIFT", 7.5, CREAM, -90, 92)
    poly([(255, 812), (769, 812), (735, 878), (289, 878)], RED)
    poly([(255, 812), (205, 832), (255, 858)], (170, 48, 42))
    poly([(769, 812), (819, 832), (769, 858)], (170, 48, 42))
    text(512, 826, "AI OPERATOR", 5.6, CREAM, "center")
    star(292, 845, 14, GOLD); star(732, 845, 14, GOLD)

def save(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y*S+dy)*W + x*S)*3
                for dx in range(S):
                    i = base + dx*3
                    r += buf[i]; g += buf[i+1]; b += buf[i+2]
            raw += bytes((r//4, g//4, b//4))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f: f.write(png)

def main():
    scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    save(os.path.join(out_dir, "entry.png"))

if __name__ == "__main__":
    main()
