"""Faini Orbit: 0.7 currency drawings. No external outlines.
Master space 1,000 upm; cap height 720. Historical signs are typographic
coverage, not a statement that their associated currencies circulate.
"""
from shapely.geometry import box
from shapely.affinity import scale,translate,skew
from shapely.ops import unary_union

BLOCK = ''.join(map(chr,range(0x20a0,0x20c5)))
OTHER = '֏฿'
NEW = ''.join(c for c in BLOCK + OTHER if c not in '€₫₼₾')
EXISTING = '$¢£¤¥€₫₼₾'

def add_currencies(ns):
    get,add,stroke=ns['get'],ns['add'],ns['stroke']
    def draw(c,*parts):
        # Normalize outside clear space even when a bar sticks out both sides.
        geom=unary_union(parts).buffer(0)
        left,bottom,right,top=geom.bounds
        add(c,translate(geom,xoff=42-left),round(right-left+84))
    def rule(x0,y,x1,h=64):return box(x0,y-h/2,x1,y+h/2)
    def line(w,*p):return stroke(p,w)
    def fit(c,x,y,w,h):
        q=get(c);a,b,u,v=q.bounds
        return translate(scale(translate(q,-a,-b),xfact=w/(u-a),yfact=h/(v-b),origin=(0,0)),x,y)
    def bars(x,y,x2,w=64,delta=135):
        return unary_union([rule(x,y,x2,w),rule(x,y+delta,x2,w)])

    # Relatively familiar live currency or accounting signs.
    draw('₽',fit('P',129,0,444,720),rule(42,181,377,75),rule(42,335,205,72))
    # The T sits under a separate, equally long head rule.
    draw('₸',box(45,632,583,720),box(45,456,583,544),ns['shape']('258,0 258,512 368,512 368,47 321,0'))
    # Hryvnia's cursive hryvnia "g" is a REVERSED S; the two bars cross
    # the oblique (not a pre-existing horizontal spine).
    draw('₴',line(100,(88,610),(163,670),(410,670),(480,598),(480,528),(445,490),(149,254),(96,197),(96,123),(165,50),(422,50),(490,104)),
         bars(44,285,542,57,143))
    # Tugrik vs lira: T head and two rising ticks vs. the bottom-right
    # lift of the anchor, with no T head.
    draw('₮',get('T'),line(64,(120,159),(473,365)),line(64,(120,318),(473,524)))
    draw('₺',line(102,(205,720),(205,51),(320,51),(412,80),(481,149),(514,237),(514,315)),
         line(62,(57,317),(407,493)),line(62,(57,461),(407,637)))
    # Twin horizontal cuts pass through the top bowl of the Indian rupee.
    draw('₹',line(93,(68,671),(245,671),(330,634),(370,569),(370,479),(317,401),(225,358),(100,358),(446,21)),
         rule(50,675,544,90),rule(50,511,503,67))
    # U+20A8 is the compact Rs monogram; distinct from the Indian ₹.
    draw('₨',fit('R',42,0,397,720),fit('s',476,0,297,474))
    # Won: keep the upper white notches sufficiently deep at Bold.
    draw('₩',line(83,(78,707),(196,42),(271,42),(403,683),(468,683),(596,42),(675,42),(815,707)).intersection(box(-200,0,1100,720)),rule(50,362,846,60))
    # New sheqel: interlocking paths with clear top and bottom apertures;
    # the inner strokes stop early, so these must never be two boxed letters.
    draw('₪',line(88,(82,0),(82,670),(337,670),(405,602),(405,211)),
         line(88,(238,520),(238,50),(460,50),(551,140),(551,720)))
    # Bitcoin poles appear at terminals only. In contrast the Thai baht's
    # single pole passes through both counters (as in the traditional sign).
    b=fit('B',120,44,416,636)
    xbars=[box(x-26,-49,x+26,105).union(box(x-26,635,x+26,773)) for x in (234,354)]
    draw('₿',skew(unary_union([b,*xbars,rule(67,635,165,78),rule(67,88,165,78)]),xs=8,origin=(0,358)))
    draw('฿',fit('B',62,48,436,625),box(254,-41,310,763))
    draw('₦',box(102,0,182,720),box(640,0,720,720),line(73,(142,745),(679,-25)).intersection(box(103,0,720,720)),bars(41,299,781,50,122))
    draw('₲',get('G'),box(315,-63,380,785))
    draw('₡',get('C'),line(58,(184,-55),(362,770)),line(58,(335,-55),(513,770)))
    draw('₵',get('C'),box(309,-58,381,779))
    # Cross the kip at its junction with a full crossbar.
    draw('₭',fit('K',124,0,461,720),rule(42,366,576,61))
    # Explicitly open top bowl; two thin horizontal strokes distinguish
    # Philippine peso (₱) from ruble (₽).
    draw('₱',fit('P',130,0,422,720),bars(40,349,615,54,164))
    # Armenian dram: tall asymmetric arch and two bars on the RIGHT stem.
    draw('֏',line(98,(90,445),(90,554),(140,635),(213,671),(336,671),(417,635),(467,558),(467,0)),
         bars(292,218,582,59,139))
    # Kyrgyz som: intentionally an underlined Cyrillic capital Es, not $.
    draw('⃀',fit('С',54,120,500,600),rule(54,34,554,68))

    # Lower-use, accounting or historical forms. Their identities are kept
    # separate from the current €, £ and USD dollar glyphs.
    draw('₠',fit('C',45,159,432,561),fit('E',326,-58,291,427))
    draw('₢',fit('C',42,0,513,720),fit('r',270,37,274,391))
    draw('₣',fit('F',106,0,424,720),rule(39,162,361,71))
    draw('₤',get('£'),rule(42,505,438,66))
    draw('₥',fit('m',48,43,617,472),line(65,(238,-54),(488,673)))
    draw('₧',fit('P',42,0,335,720),fit('t',407,0,161,457),fit('s',596,0,207,345))
    # Distinct rho and angled stem on the drachma, not Latin capital P.
    draw('₯',skew(fit('D',54,121,409,552),xs=9,origin=(230,390)),
         skew(fit('p',499,-86,263,398),xs=9,origin=(575,106)))
    # German penny: the loop and terminal tick of the handwritten pfennig.
    draw('₰',line(72,(44,216),(122,366),(185,291),(290,400),(362,554),(360,644),(314,687),(250,689),(204,639),(208,567),(247,464),(309,334),(373,205),(405,119),(386,77),(339,49),(290,52)))
    # The austral's two cross strokes (A designed without a third inbuilt bar).
    draw('₳',line(88,(83,12),(296,674),(355,674),(570,12)),bars(42,218,605,61,154))
    draw('₶',line(88,(137,652),(99,530),(99,0)),line(88,(365,665),(343,540),(343,112),(404,51),(512,51)),
         rule(46,489,520,73))
    # Spesmilo: small, deliberately joined m at the foot of an S.
    draw('₷',fit('S',226,135,390,580),fit('m',47,-43,412,263))
    # The nordic mark has a loop at the head, a horizontal cap, and a
    # distinct, open zig-zag in the bowl.
    draw('₻',line(75,(241,467),(134,467),(80,521),(80,602),(131,659),(205,659),(252,610),(252,156),(313,89),(396,55),(525,55)),
         line(77,(214,467),(478,467),(548,408),(571,330),(556,270),(519,243),(454,305),(388,240),(336,289),(174,154)))

    # Newer official currency symbols. Arabic/Thaana origins describe the
    # symbol's structure; no claim of full script or shaping support.
    # Saudi: two unequal uprights, a sloping common bar, two opposite feet,
    # and a free lower-right bar. Keep the angle and asymmetry together.
    sh=ns['shape']
    draw('⃁',sh('50,90 73,160 259,199 259,665 337,726 337,193 309,128'),
         sh('403,159 403,631 481,691 481,249 679,291 658,214'),
         sh('72,270 94,347 681,471 658,394'),
         sh('402,2 424,79 681,133 657,56'))
    # Maldivian raa: long rising tail with a short flat hook at the left;
    # its two shorter cross-strokes are diagonal in the opposite direction.
    draw('⃂',line(86,(63,132),(120,132),(193,162),(730,495),(849,556)),
         line(76,(363,378),(566,316)),line(76,(497,467),(698,405)))
    # Dirham: Orbit D with a pair of almost level bars; their outside
    # sloping tips recall the flag motif without a serif or imported paths.
    draw('⃃',fit('D',133,0,563,720),
         sh('39,460 142,431 696,431 751,414 772,372 680,388 139,388 71,401'),
         sh('39,323 142,294 696,294 751,277 772,235 680,251 139,251 71,264'))
    # Omani: open ayn arch settling diagonally into the BOTH low horizontal
    # bars, not a Latin pound sign (which terminates in a vertical shaft).
    draw('⃄',sh('67,61 124,143 529,143 410,247 171,247 228,329 386,329 386,414 433,538 506,605 600,615 672,590 742,532 718,438 643,509 579,535 521,527 484,492 467,440 479,385 524,329 1017,329 956,247 622,247 692,190 782,143 916,143 860,61'))

    assert all(ord(c) in ns['cmap'] for c in BLOCK+OTHER)
    return NEW
