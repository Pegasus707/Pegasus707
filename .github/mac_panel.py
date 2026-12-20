"""Render classic Mac statistics windows as standalone SVGs using a tiny pixel typeface."""
from collections import defaultdict
from datetime import date
from html import escape

# Original bitmap type, 7px capital, 5px x-height
a={
'A':'0e11111f111111','B':'1e11111e11111e','C':'0f10101010100f','D':'1e11111111111e','E':'1f10101e10101f','F':'1f10101e101010','G':'0f10101311110f','H':'1111111f111111','I':'07020202020207','J':'0702020202120c','K':'11121418141211','L':'1010101010101f','M':'111b1515111111','N':'11191515131111','O':'0e11111111110e','P':'1e11111e101010','Q':'0e11111115120d','R':'1e11111e141211','S':'0f10100e01011e','T':'1f040404040404','U':'1111111111110e','V':'111111110a0a04','W':'41414149492a14','X':'11110a040a1111','Y':'11110a04040404','Z':'1f01020408101f',
'a':'00000e010f110f','b':'10101e1111111e','c':'00000708080807','d':'01010f1111110f','e':'00000e111f100f','f':'0304040e040404','g':'00000f1111110f010e','h':'10101e11111111','i':'01000101010101','j':'010001010101010106','k':'0808090a0c0a09','l':'01010101010101','m':'00007649494949','n':'00001e11111111','o':'00000e1111110e','p':'00001e1111111e1010','q':'00000f1111110f0101','r':'00000b0c080808','s':'00000f100e011e','t':'04040e04040403','u':'0000111111110f','v':'00001111110a04','w':'00004141492a14','x':'0000110a040a11','y':'0000111111110f010e','z':'00001f0204081f',
'1':'02060202020207','2':'0e11010204081f','3':'1e01010e01011e','4':'02060a121f0202','5':'1f10101e01011e','6':'0e10101e11110e','7':'1f010102040404','8':'0e11110e11110e','9':'0e11110f01010e','0':'0e11111111110e',':':'00010000000100','.':'00000000000001',',':'000000000000020204','&':'0c12120c15120d','/':'01010204081010',' ':'00','-':'0000000f000000','+':'000004041f040400'}
def num(x):return f'{x:.3f}'.rstrip('0').rstrip('.') if x else '0'
K='#121216'; W='#fffffc'
colors=['#65b94a','#ffd042','#ff8b36','#ed4444','#b45ab4','#3597e6']
def start(w,h,title,desc='',style='',extra=''):
 global s
 s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*3}" height="{h*3}" role="img" shape-rendering="crispEdges">',f'<title>{title}</title>',f'<desc>{desc}</desc>']
 if style:s.append('<style>'+style+'</style>')
 s.append('<defs>')
 for id,base,mark in [('desk','#adb2c8','#8488a2'),('shade','#bfbebc','#777778'),('paper','#e5e5e5','#bfbfbf'),('ink','#3e3d41','#18181a'),('mid','#f9f9f9','#99999a'),('dust','#fffdf7','#d3d1cb'),('shell','#dfdacf','#aba599'),('blue','#c7e5fc','#85b5e3')]:
  s.append(f'<pattern id="{id}" patternUnits="userSpaceOnUse" width="2" height="2"><rect width="2" height="2" fill="{base}"/><path fill="{mark}" d="M0 0h1v1H0zM1 1h1v1H1z"/></pattern>')
 s.append(extra+'</defs>')
def end():
 s.append('</svg>');return '\n'.join(s)+'\n'
def col(c):return c if c.startswith('#') or c=='none' else f'url(#{c})'
def box(x,y,w,h,c=K):
 s.append(f'<path fill="{col(c)}" d="M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}z"/>')
def path(d,c=K):s.append(f'<path fill="{col(c)}" d="{d}"/>')
def group(x=0,y=0,m=1,attrs=''):
 s.append(f'<g transform="translate({num(x)} {num(y)}) scale({m})"{attrs}>')
def close():s.append('</g>')
def pxround(x,y,w,h,c=K,r=2):
 d=f'M{x+r} {y}h{w-2*r}'+('v1h1'*(r-1))+f'v1h1v{h-2*r}'+('h-1v1'*r)+f'h{2*r-w}'+('v-1h-1'*r)+f'v{2*r-h}'+('h1v-1'*r)+'z'
 path(d,c)
def frame(x,y,w,h,c=W,b=1,r=2,outline=K):
 pxround(x,y,w,h,outline,r);pxround(x+b,y+b,w-2*b,h-2*b,c,max(1,r-b))
def dots(q,c=K,w=1):
 rows=defaultdict(set)
 for x,y in q:
  for i in range(w):rows[y+i].update(x+j for j in range(w))
 d=''
 for y in sorted(rows):
  xs=sorted(rows[y]);b=e=xs[0]
  for i in xs[1:]+[999999]:
   if i>e+1:
    d+=f'M{num(b)} {num(y)}h{num(e-b+1)}v1h{num(b-e-1)}z';b=i
   e=i
 if d:path(d,c)
def sprite(x,y,raw,palette={},scale=1):
 group(x,y,scale)
 pal={'#':K,'w':W,**palette}
 for symbol,c in pal.items():dots([(i,j) for j,row in enumerate(raw.strip('\n').splitlines()) for i,a in enumerate(row) if a==symbol],c)
 close()
def label(t,x,y,m=1,bold=0,space=1,c=K,center=False,sx=None):
 q=[];i=0
 for char in t:
  if char==' ':i+=3+space;continue
  rows=bytes.fromhex(a[char]);width=max(rows).bit_length()
  for j,v in enumerate(rows):
   for k in range(width):
    if v&(1<<(width-k-1)):
     q.append((i+k,j))
  i+=width+space
 w=(i-space+bold)*(sx or m)

 if center:x-=w/2
 group(x,y,str(sx or m)+' '+str(m),' shape-rendering="geometricPrecision"')
 if bold:
  s.append(f'<g stroke="{c}" stroke-width="{bold}" stroke-linejoin="miter" transform="translate({bold/2} 0)">')
 dots(q,c)
 if bold:close()
 close()
 return w
a.update({'%':'19190204081313','(':'01020202020201',')':'02010101010102',
          '#':'0a0a1f0a1f0a0a','<':'01020408040201','?':'0e110102040004'})
PURPLE = '#47518a'
MUTED = '#47495d'


def width(t, size, spacing=1.12):
    return (sum((3 if ch == ' ' else max(bytes.fromhex(a[ch])).bit_length()) + spacing for ch in t)
            - spacing + .12) * size


def text(t, x, y, size=1.5, *, align='left', color=K, limit=640, weight=.10):
    t = str(t)
    if not all(char in a for char in t):
        anchor = {'right': 'end', 'center': 'middle', 'left': 'start'}[align]
        s.append(f'<text x="{x}" y="{y+7*size}" font-family="monospace" font-size="{size*9}" '
                 f'text-anchor="{anchor}" fill="{color}">{escape(t)}</text>')
        return
    size = min(size, size * limit / max(1, width(t, size)))
    if align == 'right':
        x -= width(t, size)
    label(t, x, y, size, bold=weight, space=1.12, center=align == 'center', c=color)


def window(x, y, w, h, title):
    group(x, y)
    box(0, 0, w, h)
    box(1, 1, w-2, h-2, W)
    for j in range(6):
        box(4, 5+2*j, w-8, 1)
    box(0, 19, w, 1)
    for u in [12, w-24]:
        box(u-3, 3, 18, 15, W)
        box(u, 5, 12, 11)
        box(u+1, 6, 10, 9, W)
    box(w-23, 9, 6, 1)
    box(w-18, 6, 1, 4)
    pad = int(width(title, 1.55) / 2 + 10)
    box(w/2-pad, 2, pad*2, 16, W)
    text(title, w/2, 5, 1.55, align='center', weight=.14)


def stats(data, w):
    window(0, 0, w, 172, 'GitHub Stats')
    rows = [('Public repos', 'repositories'), ('Stars earned', 'stars'),
            ('Commits', 'commits'), ('Pull requests', 'pull_requests'),
            ('Issues opened', 'issues'), ('Active days', 'active_days')]
    for i, (name, key) in enumerate(rows):
        y = 31+i*20
        frame(14, y, 10, 10, colors[i], 1, 1)
        box(16, y+1, 6, 1, W)
        text(name, 32, y, 1.52)
        text(f'{data[key]:,}', w-16, y, 1.55, align='right', weight=.21, limit=w-171)
    box(1, 150, w-2, 1)
    text('Public activity since '+data['since'][:4], w/2, 156, 1.22, align='center', color=MUTED)
    close()


def language_rows(amounts):
    ranked = sorted(((k,v) for k,v in amounts.items() if v), key=lambda kv: (-kv[1],kv[0]))
    if len(ranked)>6:
        ranked = ranked[:5] + [('Other',sum(n for _,n in ranked[5:]))]
    total = sum(n for _,n in ranked)
    return [(name, n/total) for name,n in ranked]


def languages(data, x, y, w):
    window(x, y, w, 172, 'Most Used Languages')
    items = language_rows(data['language_bytes'])
    frame(13, 31, w-26, 16, 'paper', 1, 1)
    edge = 14
    cumulative = 0
    for i, (name, fraction) in enumerate(items):
        cumulative += fraction
        stop = 14+round((w-28)*cumulative)
        if stop > edge:
            box(edge, 32, stop-edge, 14, colors[i])
            box(edge, 33, stop-edge, 1, '#ffffff66')
        edge = stop
        yy = 55 + i*15
        box(14, yy, 9, 9, K)
        box(15, yy+1, 7, 7, colors[i])
        text(name, 31, yy, 1.36, limit=w-110)
        percent = '<0.1%' if fraction < .001 else f'{fraction:.1%}'
        text(percent, w-15, yy, 1.36, align='right', weight=.18)
    box(1, 150, w-2, 1)
    text('Code bytes / public projects', w/2, 156, 1.22, align='center', color=MUTED)
    close()


CALENDAR = """
...##.......##...
.##ww#######ww##.
#rr##rrrrrrr##rr#
#rrrrrrrrrrrrrrr#
#################
#wwwwwwwwwwwwwww#
#wwbbwwbbwwbbwww#
#wwbbwwbbwwbbwww#
#wwwwwwwwwwwwwww#
#wwbbwwbbwwbbwww#
#wwbbwwbbwwbbwww#
#wwwwwwwwwwwwwww#
#wwbbwwbbwwbbwww#
#ggggggggggggggg#
.###############.
"""
FIRE = """
.......##.......
.......#r#......
......#rrr#.....
.....#rror#.....
..#..#roorr#....
.#r##rooorr#.#..
.#rrrooyyorr#r#.
#rrrooyyyyoorr#.
#rrooyyyyyyoorr#
#rooyyywyyyyoor#
#rooyywwwyyyoor#
#rooyywwwyyyoor#
.#roywwwwwyyor#.
..#roywwwyyor#..
...##oyyyoo##...
.....######.....
"""
CUP = """
...###########...
...#wwyyyyyyo#...
####wyyyyyyyo####
#yy#wyyyyyyyo#yy#
#y##wyyyyyyyo##y#
#yy#wyyyyyyyo#yy#
.#yy#yyyyyyo#yy#.
..####yyyyo####..
......#yyo#......
.......#y#.......
.......#y#.......
.....##yyy##.....
....#########....
...#bbbbbbbbb#...
...###########...
"""


def short_date(value):
    return date.fromisoformat(value).strftime('%d %b %Y') if value else 'No activity'


def streak(data, y, w, mobile):
    window(0, y, w, 126, 'Contribution Streak')
    palette = dict(r='#e65038', y='#ffcf3f', o='#ff8725', b=PURPLE, g='#adaeba')
    def duration(n):
        return str(n)+' day'+('' if n==1 else 's')
    best = short_date(data['best_to']) if data['best_to'] else 'No activity'
    last = short_date(data['last_active'])
    columns = [(CALENDAR, f'{data["contributions"]:,}', 'Contributions', 'Since '+data['since'][:4]),
               (FIRE, duration(data['current']), 'Current streak', last),
               (CUP, duration(data['longest']), 'Longest streak', best)]
    for i,(picture, count, title, caption) in enumerate(columns):
        cx = round((i+.5)*w/3)
        if i:
            box(round(i*w/3), 29, 1, 86, 'shade')
        sprite(cx-13, 29, picture, palette, 1.55)
        text(count, cx, 60, 2.70, align='center', weight=.25, color=PURPLE if i==1 else K, limit=w/3-12)
        text(title, cx, 86, 1.52, align='center', limit=w/3-10)
        prefix = '' if not i else ('Last ' if i==1 else 'Ended ')
        text(prefix+caption if data['last_active'] else 'No activity', cx, 105, 1.17, align='center', color=MUTED, limit=w/3-8)
    close()


def render(data, mobile=False):
    w = 374 if mobile else 640
    yy = 364 if mobile else 182
    start(w, yy+144, 'GitHub stats, most used languages and contribution streak',
          escape(f'{data["contributions"]} contributions. Current streak {data["current"]} days. '
                 f'Longest streak {data["longest"]} days. As of {data["as_of_utc"]} UTC.'))
    stats(data, w if mobile else 315)
    languages(data, 0 if mobile else 325, 182 if mobile else 0, w if mobile else 315)
    streak(data, yy, w, mobile)
    box(0, yy+125, w, 19)
    box(1, yy+126, w-2, 17, '#e2e2e7')
    text('Updated '+data['updated_utc']+' UTC', w/2, yy+130, 1.24, align='center', color=MUTED)
    return end()
