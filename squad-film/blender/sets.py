"""Ray-traced locations. Each has two cameras; characters stand about 2.2 m from the lens, so that space stays clear.
Light groups: A = base light and sky, B = the light the engine animates (neon, fire, alarms, lightning)."""
import math, random
from kit import *
W = lambda: random.Random(5)
def flame(o, size): o["flame"] = size; o.hide_viewport = False; return o

def office():
    scans(wall=("plastered_wall", 3), wood=("dark_wood", 1.1), floor=("dark_wooden_planks", 1.8))
    [prop("book_encyclopedia_set_01", (-4.32, 1.9+i*.6, z+.015), math.pi/2) for z in (.8, 1.3, 1.8, 2.3) for i in range(8)]; prop("ArmChair_01", (-1.9, 5.3, 0), .5); prop("GreenChair_01", (3.6, 4.6, 0), -.9); prop("desk_lamp_arm_01", (2.0, 5.2, .82), 2.6); prop("Television_01", (-3.6, 6.2, .62), .5); prop("wooden_crate_02", (-3.6, 6.2, 0), 1.7, 1.3)
    world((.02, .035, .07), .5); dark = mat("wall", (.09, .085, .08), rough=(.4, .7)); wood = mat("wood", (.16, .07, .03), (.06, .025, .012), 2.2, (.2, .42), bump=.12, coat=.4); br = mat("brass", (.7, .42, .14), rough=(.18, .4), metal=1, bump=.05)
    box((0, 3, -.05), (12, 14, .1), mat("floor", (.05, .045, .04), rough=(.06, .22), bump=.04)); box((0, 3, 3.3), (12, 14, .1), dark); box((-4.6, 3, 1.6), (.1, 14, 3.4), dark); box((4.6, 3, 1.6), (.1, 14, 3.4), dark)
    for x in np.arange(-4.4, 4.5, 1.1): box((x, 7.0, 1.6), (.09, .16, 3.4), dark)
    for z in np.arange(.25, 3.2, .1): box((0, 6.8, z), (9, .085, .006), mat("slat", (.35, .33, .3), rough=(.3, .5), bump=0, dirt=False) if z < .26 else D.materials["slat"], (.5, 0, 0))
    r = W(); wm = glow("win", (1, .72, .4), 5); cm = glow("winc", (.5, .75, 1), 4)
    for _ in range(420): box((r.uniform(-26, 26), r.uniform(24, 46), r.uniform(-7, 13)), (.35, .05, .24), r.choice([wm, wm, cm]), g="A")
    box((1.6, 5.0, .4), (2.6, 1.1, .75), wood, bevel=.02); box((1.6, 5.0, .8), (2.8, 1.25, .05), wood, bevel=.01)
    for x, s in ((.7, 1), (2.5, .8)): cyl((x, 5, .95), .05*s, .28, br); cyl((x, 5, 1.2), .2*s, .24, glow("shade%s" % x, (1, .55, .2), 5), r2=.12*s, g="B"); lamp("POINT", (x, 4.9, 1.1), 26, (1, .56, .25), .12, g="B")
    for z in (.8, 1.3, 1.8, 2.3): box((-4.35, 4, z), (.4, 5, .03), wood)
    lamp("AREA", (1.5, 12, 6), 1500, (.55, .72, 1), 1.2, (-.6, 1, .6)); lamp("AREA", (-3.6, 1.2, 3.0), 60, (.6, .74, 1), 1.4, (0, 6, .5)); lamp("AREA", (2.4, 2.6, 3.1), 45, (1, .74, .48), 1.2, (1.6, 6, .4)); fog((0, 3, 1.6), (9, 9, 3.3), .035)
    return [((-.4, -1.5, 1.5), (.1, 5, 1.5), 34, 2.3), ((1.8, -.6, 1.35), (-2.4, 5, 1.6), 38, 2.3)]

def garage():
    scans(conc=("concrete_wall_008", 3), steel=("green_metal_rust", 1.6), floor=("concrete_floor_02", 2.6), brickX=("red_brick_03", 1.5))
    prop("covered_car", (-3.4, 6.0, 0), .5); prop("metal_tool_chest", (-1.3, 7.4, .9), 0, 1.3); prop("wooden_crate_01", (-1.3, 7.4, 0), 0, 1.5); prop("wooden_crate_01", (-1.3, 7.4, .5), 0, 1.3); [prop(n, p, a) for n, p, a in (("Barrel_01", (3.5, 7.3, 0), .4), ("barrel_03", (4.2, 7.0, 0), 2), ("Barrel_02", (3.8, 6.5, 0), 1), ("utility_box_02", (5.6, 4.6, 0), -1.57), ("cardboard_box_01", (2.6, 7.6, 0), .3), ("cardboard_box_01", (2.65, 7.6, .34), .8))]; [prop("old_tyre", (4.9, 5.6-.04*i, .17*i+.09), .5*i, 1.1, tilt=(math.pi/2, 0)) for i in range(5)]; prop("old_tyre", (5.6, 3.4, 0), 1.4, 1.1, tilt=(-.2, 0)); prop("security_camera_01", (5.7, 6.2, 3.6), -1.2)
    world((.03, .035, .05), .25); co = mat("conc", (.3, .29, .27), (.16, .155, .15), 1.4, (.5, .85), bump=.35); st = mat("steel", (.33, .34, .36), (.2, .12, .07), 3, (.3, .65), .9, .15, wear=(.6, .6, .6))
    ground(22, mat("floor", (.13, .125, .12), (.06, .055, .05), 1.1, (.16, .5), bump=.18, puddles=True)); box((0, 8.2, 2.5), (18, .2, 5), mat("brickX", (.32, .13, .085), brick=2.4, bump=.6)); box((-6, 3, 2.5), (.2, 16, 5), co); box((6, 3, 2.5), (.2, 16, 5), co); box((0, 3, 5), (18, 16, .2), co)
    for y in (1.5, 4.5, 7.5): box((0, y, 4.6), (14, .16, .35), st, bevel=.01)
    car((1.1, 4.6, 0), mat("paint", (.32, .015, .012), (.2, .008, .008), 1, (.16, .22), .55, .0, coat=1, dirt=False), rot=.55)
    r = W()
    for i in range(5): box((-5.7, 1+i*1.3, 1.2), (.5, 1.1, 2.2), st, bevel=.015); [box((-5.35, .7+i*1.3+k*.25, .5+j*.55), (.3, .18, .3), mat("tool", (r.random()*.4, .06, .03), rough=(.3, .6), metal=.4)) for k in range(3) for j in range(3)]
    for i in range(9): box((-1.5+i*.32, 8.05, 2.0+.15*(i % 3)), (.05, .05, .5+.2*(i % 2)), st, (0, .1*(i % 3-1), 0))
    for x, y in ((-2.6, 5.2), (1.4, 3.8), (3.8, 7)): cyl((x, y, 3.55), .34, .22, st, r2=.09); cyl((x, y, 3.45), .1, .06, glow("bulb%s" % x, (1, .5, .13), 60), g="B"); cyl((x, y, 4.3), .012, 1.4, st, n=8); lamp("SPOT", (x, y, 3.42), 620, (1, .5, .14), .1, (x, y, 0), "B", 115, .5)
    for x in (-3.5, 2.5): box((x, 6.4, 4.35), (1.7, .1, .07), glow("tube%s" % x, (.75, 1, .92), 22), g="A"); lamp("AREA", (x, 6.4, 4.3), 90, (.75, 1, .92), 1.6, (x, 6.4, 0), "A", size_y=.15)
    fog((0, 3.5, 2.4), (11.6, 9, 4.7), .011); return [((-.7, -1.6, 1.35), (.7, 4.5, 1.25), 32, 2.4), ((2.6, -.9, 1.1), (-2.2, 5.4, 1.4), 35, 2.4)]

def alley():
    scans(brick=("castle_brick_02_red", 2.2), plaster=("painted_plaster_wall", 3), asph=("asphalt_02", 3), iron=("green_metal_rust", 1.5, .8))
    [prop(n, p, a, k) for n, p, a, k in (("metal_trash_can", (-1.75, 5.4, 0), 1.3, 1), ("cardboard_box_01", (-1.8, 4.2, 0), .4, 1.2), ("cardboard_box_01", (-1.9, 4.25, .4), 1.1, 1), ("utility_box_02", (2.05, 5.4, 0), -1.57, 1), ("wooden_crate_01", (1.9, 7.6, 0), 1.3, 1.4), ("wooden_crate_01", (1.95, 7.6, .5), 1.7, 1.2), ("Barrel_02", (-1.9, 8.6, 0), 0, 1), ("barrel_03", (2.0, 10.4, 0), 0, 1), ("metal_trash_can", (1.8, 12.5, 0), -1.4, 1), ("security_camera_01", (2.45, 3.6, 3.0), -1.4, 1.4))]; prop("fire_hydrant", (1.75, 4.2, 0), -1.2, 1, pick=range(0, 5))
    world((.012, .02, .045), .6); r = W(); bk = mat("brick", (.2, .1, .075), brick=2.6, bump=.7, scale=1.5); st = mat("iron", (.1, .1, .11), (.12, .05, .02), 5, (.35, .7), .8, .2, wear=(.35, .3, .28)); pl = mat("plaster", (.17, .16, .15), scale=1.2, bump=.4)
    ground(40, mat("asph", (.045, .046, .05), (.02, .02, .022), 6, (.05, .5), bump=.5, puddles=True), .012)
    for s in (-1, 1):
        for i in range(6): h = r.uniform(7, 13); box((s*(3.3+r.uniform(0, .35)), 1.6+i*4, h/2), (1, 3.95, h), r.choice([bk, bk, pl]))
        box((s*2.55, 11, .09), (.8, 30, .18), pl, bevel=.02)
    wm = [glow("wa", (1, .66, .32), 2.6), glow("wb", (.45, .7, 1), 2), mat("wdark", (.01, .012, .016), rough=(.05, .15), bump=0, coat=1, dirt=False)]
    for s in (-1, 1):
        for i in range(16):
            y, z = 1+i*1.45, 2.6+(i*7 % 5)*1.5; box((s*2.8, y, z), (.06, .85, 1.15), r.choice(wm), g="A"); box((s*2.76, y, z-.62), (.16, 1, .07), st)
            if i % 3 == 0: box((s*2.55, y+.6, z-.4), (.5, .7, .55), st, bevel=.03)
        for k in range(3): box((s*2.3, 6+k*.02, 3.1+k*2.1), (.95, 2.4, .05), st); [box((s*1.86, 4.9+j*.3, 3.6+k*2.1), (.03, .03, 1), st) for j in range(8)]; box((s*1.86, 6, 4.1+k*2.1), (.04, 2.4, .04), st)
    pink, teal, amb = (1, .05, .38), (.02, .75, 1), (1, .42, .06)
    def sign(x, y, z, w, h, c, kind):
        m = glow("neon", c, 30); s = -1 if x < 0 else 1; box((x, y, z), (.1, w, h), st, bevel=.02); fx = x-s*.09; T = .035
        for a, b, cc, d in ((0, h/2-.07, w-.14, T), (0, -h/2+.07, w-.14, T)): box((fx, y+a, z+b), (T, cc, d), m, g="B")
        for a in (-1, 1): box((fx, y+a*(w/2-.07), z), (T, T, h-.14), m, g="B")
        for q in range(kind): box((fx, y+r.uniform(-.1, .1), z+(q-(kind-1)/2)*(h-.35)/max(1, kind)), (T, w*r.uniform(.3, .6), .045), m, g="B"); 
        for q in range(kind): box((fx, y+(q % 2-.5)*w*.4, z+(q-(kind-1)/2)*(h-.35)/max(1, kind)), (T, .045, .2), m, g="B")
        lamp("AREA", (fx-s*.2, y, z), 170, c, w, (0, y-.4, .6), "B", size_y=h)
    sign(-2.55, 4.6, 2.9, .7, 1.9, pink, 5); sign(2.5, 6.6, 3.1, .75, 2.2, teal, 6); sign(-2.5, 11, 3.6, 1.1, 1.5, amb, 3); sign(2.5, 13.5, 2.7, .9, 1.4, pink, 3); sign(-2.5, 17, 3.2, .9, 2.4, teal, 6)
    for i in range(7):
        a = Vector((-2.8, 2+i*2.6, 5.4+r.random()*2)); b = Vector((2.8, 3+i*2.5, 5.2+r.random()*2)); cu = D.curves.new("w", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .014; sp = cu.splines.new("POLY"); sp.points.add(12); cu.materials.append(st)
        for k in range(13): f = k/12; p = a.lerp(b, f); sp.points[k].co = (p.x, p.y, p.z-.9*4*f*(1-f)*.5, 1)
        link(D.objects.new("w", cu))
    for x, y in ((-2.0, 6.4), (-2.05, 7.2), (2.0, 9.4)): cyl((x, y, .55), .3, 1.05, st, n=20, bevel=.02)
    lamp("SPOT", (-1.0, 4.6, 4.6), 420, (1, .62, .3), .15, (-1.9, 5.2, 0), "A", 80, .8); lamp("SPOT", (1.0, 6.4, 4.8), 420, (1, .6, .28), .15, (1.9, 6.2, 0), "A", 80, .8); lamp("AREA", (0, 24, 9), 1300, (.4, .62, 1), 3, (0, 6, 0)); fog((0, 10, 5), (7, 27, 10), .016, .5)
    return [((.35, -1.9, 1.3), (-.15, 8, 1.75), 32, 2.4), ((-1.1, -1, .8), (1.5, 7, 2.1), 28, 2.4)]

def server():
    scans(floor=("concrete_floor_worn_001", 2.4), panel=("concrete_wall_008", 3))
    world((.01, .015, .02), .3); r = W(); bl = mat("rack", (.035, .037, .042), rough=(.25, .5), metal=.7, bump=.08); fl = mat("floor", (.1, .105, .11), rough=(.05, .18), bump=.03); wt = mat("panel", (.35, .36, .37), rough=(.4, .6))
    box((0, 7, -.05), (12, 24, .1), fl); box((0, 7, 3.2), (12, 24, .1), wt); box((0, 17, 1.6), (12, .1, 3.3), wt)
    led = [glow("lg", (.05, 1, .35), 22), glow("lb", (.1, .45, 1), 26), glow("la", (1, .4, .03), 20)]
    for s in (-1, 1):
        for i in range(13):
            y = 1.2+i*1.02; box((s*1.95, y, 1.15), (.9, .98, 2.3), bl, bevel=.012)
            for k in range(15):
                z = .22+k*.14; box((s*1.49, y, z), (.02, .86, .115), bl, bevel=.006)
                for q in range(6):
                    if r.random() < .55: box((s*1.472, y-.36+q*.045+(.4 if r.random() < .3 else 0), z), (.012, .018, .018), r.choice([led[0], led[1], led[1], led[2]]), g="A")
        box((s*1.95, 7.6, 2.62), (.5, 14, .08), bl); [cyl((s*(1.8+.09*k), 7.6, 2.72), .035, 14, mat("cab%d" % k, ((.02, .1, .3), (.25, .02, .02), (.3, .2, .02))[k], dirt=False), (math.pi/2, 0, 0), n=10) for k in range(3)]
    for i in range(6): box((0, 1.5+i*2.5, 3.1), (.26, 1.6, .05), glow("fl%d" % i, (.78, 1, .95), 9 if i != 2 else 1.5), g="A"); lamp("AREA", (0, 1.5+i*2.5, 3.05), 46 if i != 2 else 6, (.78, 1, .95), .3, (0, 1.5+i*2.5, 0), "A", size_y=1.6)
    for y in (4, 9.5, 15): cyl((0, y, 3.0), .1, .16, glow("em%s" % y, (1, .02, .01), 60), g="B"); lamp("POINT", (0, y, 2.8), 210, (1, .03, .015), .1, g="B")
    fog((0, 7.5, 1.6), (4.2, 15, 3.1), .03); return [((.25, -1.7, 1.45), (0, 8, 1.45), 32, 2.3), ((-.7, -1, 1.1), (1.1, 6, 1.5), 32, 2.3)]

def carriage():
    scans(floor=("metal_plate", .9), wall=("painted_plaster_wall", 2.5, .7)); [prop("wooden_crate_02", (s*1.3, y, 2.14), a, .42) for s, y, a in ((1, 3.2, 0), (-1, 5.4, .1), (1, 8.6, 0), (-1, 10.8, 0))]
    world((.012, .018, .035), .5); r = W(); wl = mat("wall", (.3, .28, .25), rough=(.3, .5), bump=.06); fl = mat("floor", (.09, .085, .085), rough=(.12, .35), bump=.1); se = mat("seat", (.24, .025, .02), (.12, .012, .012), 9, (.55, .8), bump=.35); ch = CH()
    box((0, 8, -.05), (3.2, 22, .1), fl); box((0, 8, 2.65), (3.2, 22, .1), wl)
    for s in (-1, 1):
        box((s*1.55, 8, .5), (.1, 22, 1.0), wl); box((s*1.55, 8, 2.3), (.1, 22, .7), wl); box((s*1.3, 8, 2.12), (.42, 22, .04), ch)
        for i in range(12):
            y = -.6+i*1.75; box((s*1.55, y, 1.45), (.12, .3, 1), wl, bevel=.03); box((s*1.6, y+.87, 1.45), (.02, 1.45, 1), GLS() if i == 0 else D.materials["glassw"])
            if i: box((s*1.02, y+.55, .42), (.92, .5, .16), se, bevel=.05); box((s*1.02, y+.82, .85), (.92, .14, .95), se, (-.12, 0, 0), bevel=.05); box((s*1.02, y+.84, 1.36), (.7, .12, .2), se, (-.12, 0, 0), bevel=.05); cyl((s*.54, y+.8, 1.7), .017, 1.9, ch, n=12)
            if i % 3 == 1: box((s*1.3, y+.3, 2.3), (.36, .55, .3), mat("bag%d%d" % (i, s), (r.uniform(.03, .2), r.uniform(.03, .1), r.uniform(.02, .1))), bevel=.05)
    for i in range(6): box((0, 1+i*3.2, 2.58), (.2, 1.5, .03), glow("cs%d" % i, (1, .82, .58), 4.5), g="A"); lamp("AREA", (0, 1+i*3.2, 2.55), 13, (1, .8, .55), .2, (0, 1+i*3.2, 0), "A", size_y=1.5)
    box((0, 18.9, 1.3), (3, .1, 2.6), wl); box((0, 18.8, 1.15), (.9, .08, 2.1), ch, bevel=.02); box((0, 18.74, 1.55), (.5, .03, .7), glow("dr", (.6, .8, 1), 3), g="A")
    for i in range(4): lamp("AREA", (4.2, 2.5+i*3.6, 2.6), 520, (1, .56, .2), .8, (-1, 2.2+i*3.6, .5), "B")
    fog((0, 8, 1.3), (3, 21, 2.6), .016); return [((.05, -1.6, 1.45), (0, 9, 1.35), 30, 2.2), ((-.55, -1.3, 1.2), (.9, 6, 1.4), 32, 2.2)]
def GLS():
    m = glass("glassw"); return m

def forest():
    scans(bark=("bark_brown_02", 1.3), soil=("brown_mud_leaves_01", 2.4), rock=("mossy_rock", 1.4)); q = random.Random(11)
    [prop("fern_02", (x, y, z), q.uniform(0, 6), q.uniform(.7, 1.3), pick=[i % 4]) for i, (x, y, z) in enumerate([(q.uniform(-7, 7), q.uniform(3, 13), -.06) for _ in range(46)])]; [prop("grass_medium_01", (q.uniform(-6, 6), q.uniform(2.6, 9), -.05), q.uniform(0, 6), 1, pick=[i % 17]) for i in range(150)]
    prop("boulder_01", (-2.2, 4.4, -.2), .8, .8); prop("namaqualand_boulder_04", (3.6, 7.2, -.35), 2); prop("tree_stump_01", (1.5, 5.2, -.08), .4); prop("dead_tree_trunk_02", (-3.3, 7.2, -.1), .5); prop("dead_tree_trunk", (2.4, 4.2, 0), -.5); prop("root_cluster_01", (.2, 9.3, -.3), 1); prop("rock_moss_set_01", (-4, 10.5, -.2), .3); prop("rock_moss_set_02", (5, 11, -.2), -.4)
    [prop("fir_tree_01", p, a, k, pick=[0]) for p, a, k in (((-6.2, 13, -.2), 1, .8), ((6.6, 16, -.2), 2, .9), ((-2.6, 19, -.2), 3, .95), ((3, 23, -.2), 4, 1), ((-9, 17, -.2), 5, .9), ((11, 19, -.2), 0, 1))]; prop("tree_small_02", (4.6, 7.6, -.2), 1, 1.1)
    world((.01, .02, .045), .5); bark = mat("bark", (.11, .075, .05), (.035, .025, .018), 7, (.7, .95), bump=1); lf = leafmat(); gm = mat("soil", (.06, .05, .03), (.02, .025, .012), 2.2, (.7, 1), bump=1); ground(60, gm, .35, 220)
    r = W()
    for i, (x, y, h) in enumerate([(-2.7, 4.6, 8), (3.1, 5.4, 9), (-4.6, 8, 10), (1.2, 10, 10), (5.4, 9.5, 11), (-1.6, 13, 11), (-7.5, 12, 11), (7.8, 14, 12), (3.4, 16, 12), (-4.4, 18, 12), (.3, 21, 13), (9, 21, 13), (-10, 21, 13)]): tree((x, y, -.15), h, 20+i, bark, lf if i % 3 else None, 7 if i < 8 else 6, r.uniform(-.15, .15))
    v, f, uv = [], [], []
    for _ in range(5200):   # grass and fern cards
        x, y = r.uniform(-9, 9), r.uniform(1.6, 18); a = r.uniform(0, 3.14); h = r.uniform(.12, .42); w = .022; i = len(v); c, s = math.cos(a), math.sin(a); b = r.uniform(-.2, .2); v += [(x-c*w, y-s*w, -.1), (x+c*w, y+s*w, -.1), (x+b, y+b*.5, h)]; f.append((i, i+1, i+2))
    mesh("grass", v, f, mat("grass", (.05, .1, .025), rough=(.5, .8), bump=0, dirt=False)); rubble((-6, 6, 3, 14), 40, mat("rock", (.2, .2, .19), (.09, .1, .07), 3, bump=.8), .1, .55)
    lamp("SUN", (0, 0, 10), 3.2, (.5, .68, 1), .02, (-3.2, -9, 0), "A"); lamp("AREA", (4, 19, 9), 2600, (.5, .7, 1), 3, (0, 3, 1), "A")
    [(flame(cyl(p, .1, .2, D.materials["rock"], g="B"), k), lamp("POINT", (p[0], p[1], p[2]+.4), w, (1, .35, .07), .35, g="B")) for p, k, w in (((-1.9, 7.6, .25), .9, 420), ((2.6, 12.5, .3), 1.1, 560))]
    fog((0, 10, 3), (26, 24, 7), .018, .6, (.85, .92, 1)); return [((.2, -1.7, 1.45), (0, 8, 2.1), 30, 2.4), ((-1.2, -1.2, .9), (1.6, 7, 2.6), 26, 2.4)]

def stone(): return mat("stone", (.36, .32, .26), (.19, .17, .14), 1.6, (.65, .95), bump=.9, wear=(.52, .48, .4)), mat("moss", (.1, .13, .05), (.2, .18, .14), 1.2, (.8, 1), bump=1)
def blocks(x0, x1, z0, z1, y, d, mt, skip=lambda x, z: False, seed=1, s=(.95, .48)):
    r = random.Random(seed); o = []; row = 0; z = z0
    while z < z1:
        x = x0 - (row % 2)*s[0]/2
        while x < x1:
            w = s[0]*r.uniform(.85, 1.15)
            if not skip(x+w/2, z+s[1]/2): o.append(box((x+w/2, y+r.uniform(-.03, .03), z+s[1]/2), (w-.025, d, s[1]-.025), rot=(r.gauss(0, .006), r.gauss(0, .006), r.gauss(0, .012))))
            x += w
        z += s[1]; row += 1
    j = join(o); j.data.materials.append(mt); return rough_up(j, .07, .3, voxel=.045)
def torch(x, y, z, k=1.): 
    cyl((x, y, z-.3), .035, .6, mat("tw", (.1, .06, .03), dirt=False)); o = cyl((x, y, z+.1), .075, .3, glow("fl%s%s" % (x, y), (1, .34, .05), 34), g="B", r2=.012, n=12); flame(o, .42); lamp("POINT", (x, y, z+.2), 130*k, (1, .38, .09), .12, g="B")
def fort():
    scans(stone=("medieval_blocks_03", 2.4), moss=("forest_ground_04", 2.4), gate=("weathered_brown_planks", 1.4), bark=("bark_willow_02", 1.3)); q = random.Random(4)
    [prop("fern_02", (s*q.uniform(2.6, 7), q.uniform(3.2, 6.6), -.04), q.uniform(0, 6), q.uniform(.6, 1.1), pick=[i % 4]) for i in range(16) for s in (-1, 1)]; prop("rock_moss_set_02", (-5.2, 5.4, -.1), .4, .7); prop("rock_moss_set_01", (6, 5, -.15), 1.2, .6); prop("namaqualand_boulder_04", (3.4, 4.6, -.2), 1, .7); prop("boulder_01", (-2.6, 5.7, -.1), 2, .6); prop("stone_fire_pit", (-3.1, 3.4, 0), 0, .8); prop("dead_tree_trunk", (2.5, 3.6, .02), .6); prop("Lantern_01", (1.75, 5.2, 0), .4, 1.4)
    world((.012, .02, .042), .6); sm, ms = stone(); ground(60, ms, .16, 200); arch = lambda x, z: abs(x) < 1.75 and z < 2.6 or (x*x+(z-2.4)**2 < 1.75**2)
    blocks(-9, 9, 0, 6.2, 8, 1.2, sm, arch); [blocks(s*6-1.5, s*6+1.5, 0, 8.6, 7.3, 2.6, sm, seed=4+s) for s in (-1, 1)]
    for i in range(12): box((-8.6+i*1.55, 8, 6.55), (.85, 1.2, .75), sm)
    ring = [box((1.98*math.cos(a), 7.45, 2.4+1.98*math.sin(a)), (.5, .5, .42), rot=(0, -a, 0)) for a in np.linspace(0, math.pi, 13)]; j = join(ring); j.data.materials.append(sm); rough_up(j, .04, .2, voxel=.035)
    door = box((0, 8.25, 2.1), (4.9, .3, 4.6), mat("gate", (.12, .075, .04), (.05, .03, .02), 3, (.4, .7), bump=.6)); [box((0, 8.0, .6+k*1.05), (3.5, .06, .16), mat("ir%d" % k, (.1, .09, .09), (.14, .06, .02), 6, (.4, .7), .8), bevel=.01) for k in range(4)]
    bark = mat("bark", (.09, .065, .045), scale=7, rough=(.7, .95), bump=1); [tree(p, h, s, bark, leafmat() if s % 2 else None, 7) for p, h, s in (((-3.7, 4.6, 0), 7, 3), ((4.3, 5.2, 0), 8.5, 9), ((-8, 11, 0), 12, 5), ((8.5, 12, 0), 13, 8))]
    rubble((-6, 6, 3.2, 7), 70, sm, .08, .5); [torch(s*2.65, 7.1, 2.35, 2.2) for s in (-1, 1)]; [torch(s*4.4, 5.8, 1.1) for s in (-1, 1)]
    lamp("SUN", (0, 0, 9), 1.6, (.5, .67, 1), .02, (5, 7, 0), "A"); lamp("AREA", (-6, 16, 11), 3200, (.5, .68, 1), 3, (0, 5, 1), "A"); fog((0, 7, 4), (20, 17, 9), .02, .55); return [((.3, -1.8, 1.4), (0, 8, 2.3), 28, 2.4), ((-1.6, -1, .8), (1.0, 8, 2.9), 26, 2.4)]
def hall():
    scans(stone=("medieval_blocks_03", 2.4), moss=("forest_ground_04", 2.4)); [prop("boulder_01", (x, y, -.1), a, k) for x, y, a, k in ((-1.6, 8.4, 1, .45), (1.7, 11, 3, .6), (3.6, 4.4, 2, .5))]; prop("namaqualand_boulder_02", (3.1, 6.7, 0), 1.2, .8); [prop("brass_candleholders", (s*1.75, 5.3, 0), .3*s, 1.5) for s in (-1, 1)]
    world((.006, .009, .014), .3); sm, ms = stone(); ground(40, sm, .05, 200); r = W()
    for s in (-1, 1):
        blocks(-1, 1, 0, .1, 100, 1, sm); w = blocks(-2, 20, 0, 6.5, 0, .8, sm, seed=7+s); w.location = (s*4.6, 0, 0); w.rotation_euler = (0, 0, math.pi/2)
        for i in range(5):
            y = 3.6+i*3.1; h = 5.4 if (i, s) != (1, -1) else 2.1; c = cyl((s*2.7, y, h/2), .42, h, sm, n=24); rough_up(c, .09, .25, voxel=.04)
            for z in ([.18, h-.2] if h > 3 else [.18]): rough_up(box((s*2.7, y, z), (1.15, 1.15, .36), sm), .04, .2, voxel=.035)
        for i in range(4): cyl((s*2.0, 4+i*2.8, .45), .24, .5, mat("bz%d%d" % (i, s), (.13, .1, .07), metal=.8, rough=(.4, .7)), r2=.34, n=18); o = cyl((s*2.0, 4+i*2.8, .92), .2, .5, glow("bf%d%d" % (i, s), (1, .32, .05), 26), g="B", r2=.03, n=14); flame(o, .85); lamp("POINT", (s*2.0, 4+i*2.8, 1.15), 150, (1, .37, .09), .2, g="B")
    blocks(-5, 5, 0, 6.5, 17.5, .8, sm, lambda x, z: abs(x) < 1.2 and z < 3.2, 9); box((-3.1, 9, 6.6), (4.4, 20, .3), sm); box((3.1, 9, 6.6), (4.4, 20, .3), sm); box((0, 2.5, 6.6), (2, 7, .3), sm); box((0, 15.5, 6.6), (2, 8, .3), sm)
    rubble((-2.4, 2.4, 3.2, 14), 55, sm, .06, .4)
    for i in range(34): x, y = r.choice([-1, 1])*r.uniform(1.1, 1.75), r.uniform(3, 6.5); h = r.uniform(.08, .26); cyl((x, y, h/2+.03), .03, h, mat("wax", (.75, .68, .52), rough=(.3, .5), bump=0, dirt=False) if i == 0 else D.materials["wax"], n=12); cyl((x, y, h+.07), .013, .055, glow("cn", (1, .55, .16), 60) if i == 0 else D.materials["cn"], n=8, r2=.002, g="B")
    lamp("SPOT", (0, 8.6, 13), 9000, (.72, .84, 1), .12, (.0, 9.2, 0), "A", 26, .25); lamp("AREA", (0, 21, 2), 260, (.6, .78, 1), 1.6, (0, 8, 1), "A"); fog((0, 9, 3.3), (8.4, 18, 6.8), .045, .3); return [((.2, -1.7, 1.4), (0, 9, 2.0), 28, 2.4), ((-.9, -1.1, .9), (1.4, 8, 2.4), 27, 2.4)]
def roof():
    scans(conc=("concrete_wall_006", 2.6), deck=("concrete_floor_02", 2.6), steel=("green_metal_rust", 1.6, .8), **{"tank-4.2": ("weathered_brown_planks", 1.6), "tank4.8": ("weathered_brown_planks", 1.6)}); prop("utility_box_01", (3.0, 9.4, 0), -.3, 1.1); prop("utility_box_02", (-1.0, 12.1, 0), 0, 1); prop("Barrel_02", (-2.6, 8.4, 0), 0); prop("wooden_crate_01", (.7, 11.9, 0), .2, 1.3); prop("cardboard_box_01", (6.2, 9, 0), .3, 1.2)
    hdri("moonless_golf", 210, .5); r = W(); co = mat("conc", (.3, .28, .26), scale=1.2, bump=.5); st = mat("steel", (.35, .35, .37), (.22, .12, .07), 3, (.35, .7), .8, .2, wear=(.6, .58, .55)); ground(16, mat("deck", (.12, .115, .11), scale=1.5, rough=(.08, .6), bump=.4, puddles=True), .008, at=(0, 5, 0))
    box((0, 12.6, .5), (16, .35, 1), co, bevel=.03); [box((s*7.8, 5, .5), (.35, 16, 1), co, bevel=.03) for s in (-1, 1)]
    for x, y, s in ((-4.2, 9.5, 1), (4.8, 7.2, .8)): cyl((x, y, 2.3*s+.7), 1.15*s, 2.4*s, mat("tank%s" % x, (.12, .085, .06), (.06, .045, .035), 9, bump=.4)); cyl((x, y, 3.8*s+.75), 1.28*s, .7*s, st, r2=.05); [box((x+a*.75*s, y+b*.75*s, (1.1*s+.7)/2), (.09, .09, 1.1*s+.75), st) for a in (-1, 1) for b in (-1, 1)]
    for x, y in ((-1.8, 10.6), (2.2, 11), (5.9, 10.8)): box((x, y, .55), (1.3, .9, 1), st, bevel=.03); cyl((x, y, 1.08), .34, .06, CH())
    for x, h in ((-2.9, 6.5), (.9, 4.6), (3.3, 7.4)): cyl((x, 11.9, h/2), .03, h, st, n=8); [box((x, 11.9, h-.3-k*.45), (.9-.15*k, .02, .02), st) for k in range(4)]
    fc = [facade("fa", (.2, .17, .14)), facade("fb", (.12, .13, .15), .5, .8, 1.7, 3.3, "concrete_wall_008"), facade("fc", (.24, .19, .13), .28, 1.1, 3.2, 3.0, "painted_plaster_wall")]
    for i in range(120): 
        x, y = r.uniform(-110, 110), r.uniform(38, 170); h = r.uniform(4, 26)*(1.5 if r.random() < .15 else 1); w = r.uniform(9, 18); box((x, y, h/2-18), (w, w*r.uniform(.7, 1.2), h+18), r.choice(fc)); box((x+w*.2, y, h-8), (w*.3, w*.3, 2.6), co); r.random() < .5 and cyl((x-w*.25, y, h-8), 1.1, 2.4, co, n=16)
    lamp("AREA", (-4, 11.5, 6), 260, (1, .6, .28), 1.2, (0, 7, 0), "A"); lamp("AREA", (9, 14, 7), 420, (.4, .6, 1), 3, (0, 6, 0), "A"); lamp("SUN", (0, 0, 9), 5.5, (.62, .76, 1), .01, (4, -5, 0), "B"); lamp("AREA", (-16, 32, 20), 60000, (.6, .75, 1), 5, (0, 5, 1), "B"); return [((.2, -1.7, 1.4), (0, 9, 2.0), 28, 2.4), ((-1.4, -1.2, 1.0), (1.8, 9, 2.6), 26, 2.4)]
def city():
    """The city across the water. Modular towers, thousands of emissive windows, everything doubled in the river."""
    scans(bld=("concrete_wall_008", 9), quay=("concrete_wall_006", 6)); hdri("night", 250, .3); r = W(); bd = mat("bld", (.05, .055, .07), (.028, .03, .04), .25, (.25, .6), .2, .1, dirt=False); st = mat("steel", (.2, .2, .22), rough=(.4, .7), metal=.7, dirt=False)
    box((0, 100, -.5), (900, 700, 1), mat("water", (.003, .006, .01), rough=(.035, .1), bump=.5, scale=.55, dirt=False)); box((0, 210, -.1), (900, 292, 1.4), mat("quay", (.09, .09, .095), scale=.5, dirt=False))
    cols = [(1, .62, .28), (1, .74, .45), (.6, .8, 1)]; wins = [([], []) for _ in cols]
    def tower(x, y, w, d, h, dens=.55, screens=False):
        parts = [(w, d, 0, h)] if h < 16 or screens else [(w, d, 0, h*.62), (w*.8, d*.8, h*.62, h*.86), (w*.55, d*.55, h*.86, h)]
        for a, b, z0, z1 in parts: box((x, y, (z0+z1)/2+1), (a, b, z1-z0), bd, bevel=.12)
        if h > 24: cyl((x, y, h+3), .07, 5, st, n=6); box((x, y, h+5.6), (.35, .35, .35), D.materials["avi"], g="B")
        if screens: return
        k = r.randrange(3); per = r.random() < .3
        for a, b, z0, z1 in parts:
            for face in (0, -1, 1):
                if face and face*x > 0: continue
                L = a if face == 0 else b; n = int(L/.52)
                for zi in range(int((z1-z0)/.74)):
                    full = r.random() < .07
                    for i in range(n):
                        if not full and r.random() > dens*(.75 if per and i % 2 else 1): continue
                        u = -L/2+(i+.5)*L/n; z = z0+1.5+zi*.74; V, F = wins[k if r.random() < .8 else r.randrange(3)]; j = len(V); e = L/n*.34; q = .21
                        V += [(x+u-e, y-b/2-.13, z-q), (x+u+e, y-b/2-.13, z-q), (x+u+e, y-b/2-.13, z+q), (x+u-e, y-b/2-.13, z+q)] if face == 0 else [(x+face*(a/2+.13), y+u-e, z-q), (x+face*(a/2+.13), y+u+e, z-q), (x+face*(a/2+.13), y+u+e, z+q), (x+face*(a/2+.13), y+u-e, z+q)]; F.append((j, j+1, j+2, j+3))
    glow("avi", (1, .03, .02), 40)
    for i in range(6): tower((i-2.5)*7.4, 70+abs(i-2.5)*1.1, 6.6, 4, 34.5, screens=True)
    for row in range(9):
        y = 70+row*13; x = -150+r.uniform(0, 6)
        while x < 150:
            w = r.uniform(6, 11); near = math.exp(-(x/55)**2); h = r.uniform(6, 15)+r.random()**2*34*near+row*1.6
            if row > 1 or abs(x) > 27: tower(x+w/2, y+r.uniform(-2, 2), w, r.uniform(6, 9), h if row > 1 or abs(x) > 40 else h*.6)
            x += w+r.uniform(1, 3.4)
    for (V, F), c, s in zip(wins, cols, (3.6, 3, 2.8)): mesh("windows", V, F, glow("w%.2f" % c[1], c, s), "B")
    for i in range(46): x = -138+i*6.1; cyl((x, 64.8, 2.6), .05, 3, st, n=6); box((x, 64.7, 4.2), (.34, .34, .34), glow("ql", (1, .6, .24), 26) if i == 0 else D.materials["ql"], g="B")
    for i in (0, 1, 2, 6, 7, 8): lamp("AREA", (-60+i*15, 68, 9), 5200, (1, .55, .22), 5, (-60+i*15, 90, 0), "B")
    for x, y, z, w, h, c in ((-33, 63.5, 9, 6, 2.2, (1, .04, .25)), (35, 63.5, 11, 5, 3, (.03, .7, 1)), (-52, 64, 12, 3, 7, (1, .5, .1)), (56, 64, 9, 7, 2, (.9, .05, .7))): box((x, y, z), (w, .2, h), glow("sg%d" % x, c, 5), g="B"); lamp("AREA", (x, y-1, z), 1500, c, w, (x, 40, 0), "B", size_y=h)
    lamp("SUN", (0, 0, 9), .5, (.5, .68, 1), .01, (6, 9, 0), "A"); lamp("AREA", (-90, 230, 70), 700000, (.45, .62, 1), 40, (0, 60, 5), "A"); fog((0, 150, 14), (420, 170, 30), .0016, .4, (.8, .88, 1))
    return [((-3, -2, 3.8), (0, 72, 8), 25, 62), ((2, -2, 2.6), (0, 72, 8), 25, 62)]
SETS = dict(city=city, office=office, garage=garage, alley=alley, server=server, carriage=carriage, forest=forest, fort=fort, hall=hall, roof=roof)
