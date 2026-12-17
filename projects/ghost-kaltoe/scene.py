"""ghost-kaltoe: rainbow-mohawk vinyl ghost dance reel (mulgaebal format), rendered with bpy.

Joke: start caption "오늘은 진짜 칼퇴한다…" (clock 18:00) -> song drops, ghosts dance, friends join,
clock spins to 23:59 -> end caption "칼퇴한 사람 0명".

Run:
  env -u PYTHONPATH <blender3d venv>/bin/python scene.py --out DIR [--times 0.5,4,8] [--frames 0:1248] [--scale 0.5]
"""
import argparse
import math
import os
import time

import bpy
from mathutils import Vector

FPS = 60
BPM = 150
BEAT = 60 / BPM          # 0.4 s
DROP = 3.2               # song drop (bar 3)
T_B, T_C, T_D, T_E = 6.4, 9.6, 12.8, 16.0
END = 20.8
NFRAMES = int(END * FPS)  # 1248

RAINBOW = ['#FF5A5F', '#FF9F43', '#FFE066', '#3EE0F0', '#B366FF']


# ---------------------------------------------------------------- helpers
def lin(h):
    out = []
    for i in (1, 3, 5):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out_back(x):
    x = clamp(x)
    c1 = 1.9
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def bump(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


def lerp(a, b, u):
    return a + (b - a) * u


def lerpv(a, b, u):
    return Vector(a).lerp(Vector(b), u)


MATS = {}


def mat(name, hexc, rough=0.5, spec=0.5, emit=None, es=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = lin(hexc)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = lin(emit)
        b.inputs['Emission Strength'].default_value = es
    MATS[name] = m
    return m


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None))
    if parent:
        o.parent = parent
    o.location = loc
    return o


def _finish(o, name, m, parent, loc, scale, rot, smooth_all=True):
    o.name = name
    if smooth_all:
        for p in o.data.polygons:
            p.use_smooth = True
    if m:
        o.data.materials.append(m)
    if parent:
        o.parent = parent
    o.location = loc
    o.scale = scale
    o.rotation_euler = rot
    return o


def sphere(name, loc, scale, m, parent=None, rot=(0, 0, 0), seg=48, ring=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=1.0, location=(0, 0, 0))
    return _finish(bpy.context.active_object, name, m, parent, loc, scale, rot)


def rbox(name, loc, size, m, bevel=0.05, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.active_object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    md = o.modifiers.new('bev', 'BEVEL')
    md.width = bevel
    md.segments = 6
    md.limit_method = 'NONE'
    bpy.ops.object.modifier_apply(modifier='bev')
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    return _finish(o, name, m, parent, loc, (1, 1, 1), rot, smooth_all=False)


def cyl(name, loc, r, depth, m, parent=None, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=depth, location=(0, 0, 0))
    o = bpy.context.active_object
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL')
        md.width = bevel
        md.segments = 4
        md.limit_method = 'NONE'
        bpy.ops.object.modifier_apply(modifier='bev')
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    return _finish(o, name, m, parent, loc, (1, 1, 1), rot, smooth_all=False)


def hierarchy(o):
    out = [o]
    for c in o.children:
        out += hierarchy(c)
    return out


# ---------------------------------------------------------------- character
class Ghost:
    def __init__(self, name, body_hex, home, lag=0.0, appear=None, hero=False):
        self.name, self.home, self.lag, self.appear, self.hero = name, Vector(home), lag, appear, hero
        self.root = empty(name + '_root', home)
        self.sq = empty(name + '_sq', (0, 0, 0), self.root)
        mb = mat('body_' + name, body_hex, rough=0.55, spec=0.35)
        sphere(name + '_body', (0, 0, 0.62), (0.5, 0.46, 0.475), mb, self.sq)
        for s in (-1, 1):
            sphere(f'{name}_leg{s}', (0.17 * s, -0.02, 0.12), (0.13, 0.13, 0.13), mb, self.sq)
        self.arms = {}
        for s in (-1, 1):
            p = empty(f'{name}_armp{s}', (0.40 * s, 0, 0.48), self.sq)
            th = math.radians(130) * s
            sphere(f'{name}_arm{s}', (math.sin(th) * 0.12, 0, math.cos(th) * 0.12), (0.11, 0.11, 0.17), mb, p,
                   rot=(0, th, 0))
            self.arms[s] = p
        self.eyes = empty(name + '_eyes', (0, -0.43, 0.68), self.sq)
        black = mat('eye', '#141420', rough=0.12, spec=0.9)
        white = mat('hl', '#FFFFFF', rough=0.3, emit='#FFFFFF', es=3.0)
        for s in (-1, 1):
            sphere(f'{name}_eye{s}', (0.15 * s, 0, 0), (0.07, 0.03, 0.11), black, self.eyes)
            sphere(f'{name}_hl{s}', (0.15 * s - 0.024, -0.028, 0.045), (0.022, 0.008, 0.024), white, self.eyes)
            sphere(f'{name}_hlb{s}', (0.15 * s + 0.02, -0.026, -0.045), (0.011, 0.006, 0.011), white, self.eyes)
        blush = mat('blush', '#F7A8B8', rough=0.7, spec=0.2)
        for s in (-1, 1):
            sphere(f'{name}_blush{s}', (0.27 * s, -0.385, 0.565), (0.065, 0.012, 0.04), blush, self.sq,
                   rot=(0, 0, math.radians(31) * s))
        self.crest = empty(name + '_crest', (0, 0, 1.0), self.sq)
        # fan across the head left->right (red..purple), sweeping up-right like the pixel original
        lens = [0.20, 0.25, 0.28, 0.27, 0.24]
        for i, (L, c) in enumerate(zip(lens, RAINBOW)):
            x = -0.22 + 0.11 * i
            zt = 0.62 + 0.475 * math.sqrt(max(0.0, 1 - (x / 0.5) ** 2)) - 0.05
            th = math.radians(-6 + 11 * i)          # tilt toward +x
            lean = math.radians(-14)                # lean back (+y)
            d = Vector((math.sin(th), -math.sin(lean) * math.cos(th), math.cos(th) * math.cos(lean)))
            cen = Vector((x, 0.02, zt - 1.0)) + d * L * 0.8
            sphere(f'{name}_sp{i}', tuple(cen), (0.075, 0.075, L), mat('crest' + str(i), c, rough=0.45, spec=0.45),
                   self.crest, rot=(lean, th, 0))
        self.objs = hierarchy(self.root)

    def apply(self, t):
        s = 1.0
        if self.appear is not None:
            if t < self.appear:
                s = 0.0
            else:
                s = ease_out_back((t - self.appear) / 0.35)
        hide = s <= 0.001
        for o in self.objs:
            o.hide_render = hide
        if hide:
            return
        P = pose(t - self.lag, self.hero)
        self.root.location = self.home + Vector((P['x'], P['y'], P['z']))
        self.root.rotation_euler = (0, 0, P['yaw'])
        self.root.scale = (s, s, s)
        sx = 1 / math.sqrt(P['sz'])
        self.sq.scale = (sx, sx, P['sz'])
        self.sq.rotation_euler = (P['pitch'], P['roll'], 0)
        self.arms[1].rotation_euler = (0, -P['armR'], 0)
        self.arms[-1].rotation_euler = (0, P['armL'], 0)
        self.crest.rotation_euler = (P['crest'], 0, 0)
        self.eyes.scale = (1, 1, P['eye'])


def pose(t, hero):
    o = dict(x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0, sz=1.0, armL=math.radians(10),
             armR=math.radians(10), crest=0.0, eye=1.0)
    if t < DROP:
        br = math.sin(2 * math.pi * t / 1.6)
        o['sz'] = 1 + 0.015 * br
        # determined fist pump while the start caption lands
        k = smooth((t - 0.15) / 0.2) - smooth((t - 1.0) / 0.25)
        o['armR'] += math.radians(75) * k
        o['sz'] += 0.04 * k
        # looks up at the clock
        u = smooth((t - 1.15) / 0.35) - smooth((t - 2.3) / 0.3)
        o['pitch'] = -math.radians(10) * u
        # anticipation crouch into the drop
        a = smooth((t - 2.75) / 0.45)
        o['sz'] -= 0.14 * a
        o['armL'] -= math.radians(5) * a
        o['armR'] -= math.radians(5) * a
        o['eye'] = 1 - 0.92 * max(bump(t, 0.9, 0.05), bump(t, 2.5, 0.05))
        o['crest'] = math.radians(4) * math.sin(2 * math.pi * t / 1.6)
        return o

    b = (t - DROP) / BEAT
    ph = b - math.floor(b)
    sec = 'A' if t < T_B else 'B' if t < T_C else 'C' if t < T_D else 'D' if t < T_E else 'E'
    H = {'A': 0.16, 'B': 0.10, 'C': 0.13, 'D': 0.18, 'E': 0.24}[sec]
    hop = 4 * ph * (1 - ph)
    land = math.exp(-(ph / 0.10) ** 2) + math.exp(-((1 - ph) / 0.10) ** 2)
    o['z'] = H * hop
    o['sz'] = 1 - 0.13 * land + 0.06 * hop
    o['crest'] = math.radians(16) * math.sin(2 * math.pi * ph - 1.2)
    if sec == 'A':
        sw = math.sin(math.pi * b)
        o['yaw'] = math.radians(16) * sw
        o['armR'] = math.radians(10 + 65 * max(0.0, sw))
        o['armL'] = math.radians(10 + 65 * max(0.0, -sw))
    elif sec == 'B':
        o['x'] = 0.16 * math.sin(math.pi * b / 2)
        o['roll'] = math.radians(9) * math.cos(math.pi * b / 2)
        up = 0.5 - 0.5 * math.cos(math.pi * b)
        o['armR'] = o['armL'] = math.radians(15 + 70 * up)
    elif sec == 'C':
        bl = (t - T_C) / BEAT
        bar = int(bl // 4)
        w = bl - 4 * bar
        dirn = 1 if bar % 2 == 0 else -1
        o['yaw'] = dirn * 2 * math.pi * smooth(min(w, 2.0) / 2.0)
        o['armR'] = o['armL'] = math.radians(50 if w < 2 else 20 + 40 * (0.5 - 0.5 * math.cos(math.pi * b)))
    elif sec == 'D':
        sw = math.sin(math.pi * b)
        o['armR'] = math.radians(95 + 25 * sw)
        o['armL'] = math.radians(95 - 25 * sw)
        o['yaw'] = math.radians(10) * math.sin(math.pi * b / 2)
        o['roll'] = math.radians(6) * math.sin(math.pi * b / 2)
    else:
        o['armR'] = o['armL'] = math.radians(70 + 45 * hop)
        o['yaw'] = math.radians(12) * math.sin(math.pi * b)
        o['eye'] = 0.62  # happy squint
    return o


# ---------------------------------------------------------------- world
def clock_hours(t):
    if t < T_D:
        return 18.0 + 5 / 60 * (t / T_D)
    u = smooth((t - T_D) / 2.8)
    return lerp(18.0 + 5 / 60, 23 + 59 / 60, u)


def build():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene

    # floor, walls, rug
    rbox('floor', (0, 0, -0.05), (14, 14, 0.1), mat('floor', '#EFC9A8', rough=0.8, spec=0.2), bevel=0.01)
    rbox('wall', (0, 3.05, 3), (14, 0.1, 6), mat('wall', '#C9B8FF', rough=0.9, spec=0.1), bevel=0.01)
    rbox('base', (0, 2.98, 0.08), (14, 0.06, 0.16), mat('baseb', '#FFFFFF', rough=0.6, spec=0.2), bevel=0.02)
    cyl('rug', (0, 0.45, 0.012), 1.55, 0.024, mat('rug', '#FFA8C5', rough=0.95, spec=0.1), bevel=0.008)

    # wall clock (faces -y)
    clock = empty('clock', (0, 2.96, 1.85))
    rx = (math.radians(90), 0, 0)
    cyl('clock_rim', (0, 0, 0), 0.46, 0.1, mat('rim', '#7C8CF0', rough=0.5, spec=0.4), clock, rot=rx, bevel=0.03)
    cyl('clock_face', (0, -0.04, 0), 0.39, 0.04, mat('cface', '#FFFDF6', rough=0.7, spec=0.2), clock, rot=rx)
    tick = mat('tick', '#3B3F66', rough=0.6)
    for i in range(12):
        a = 2 * math.pi * i / 12
        big = i % 3 == 0
        sphere(f'tick{i}', (0.31 * math.sin(a), -0.065, 0.31 * math.cos(a)),
               (0.028 if big else 0.016,) * 3, tick, clock)
    hands = {}
    for nm, L, wdt in (('hour', 0.19, 0.045), ('minute', 0.29, 0.03)):
        p = empty('hand_' + nm, (0, -0.08 if nm == 'hour' else -0.095, 0), clock)
        rbox(nm, (0, 0, L / 2 - 0.03), (wdt, 0.015, L), tick, bevel=0.012, parent=p)
        hands[nm] = p
    sphere('hub', (0, -0.1, 0), (0.035, 0.02, 0.035), mat('hub', '#FF5A5F'), clock)

    # window (dusk -> night)
    win = rbox('win_glass', (-1.85, 3.0, 1.75), (1.05, 0.02, 1.35), None, bevel=0.03)
    wm = bpy.data.materials.new('winm')
    wm.use_nodes = True
    nt = wm.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission')
    outn = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], outn.inputs[0])
    em.inputs['Strength'].default_value = 1.0
    win.data.materials.append(wm)
    fr = mat('frame', '#FFFFFF', rough=0.5, spec=0.3)
    rbox('win_f1', (-1.85, 2.97, 1.75), (1.2, 0.06, 0.07), fr, bevel=0.02)
    rbox('win_f2', (-1.85, 2.97, 1.75), (0.07, 0.06, 1.5), fr, bevel=0.02)
    rbox('win_f3', (-1.85, 2.97, 2.47), (1.25, 0.08, 0.1), fr, bevel=0.03)
    rbox('win_f4', (-1.85, 2.97, 1.03), (1.25, 0.08, 0.1), fr, bevel=0.03)
    rbox('win_f5', (-2.43, 2.97, 1.75), (0.1, 0.08, 1.5), fr, bevel=0.03)
    rbox('win_f6', (-1.27, 2.97, 1.75), (0.1, 0.08, 1.5), fr, bevel=0.03)

    # desk + monitor (right back)
    wood = mat('wood', '#EFCB9F', rough=0.6, spec=0.3)
    rbox('desk_top', (1.75, 2.35, 0.76), (1.4, 0.75, 0.07), wood, bevel=0.03)
    for dx in (-0.6, 0.6):
        for dy in (-0.28, 0.28):
            rbox('desk_leg', (1.75 + dx, 2.35 + dy, 0.37), (0.07, 0.07, 0.74), wood, bevel=0.02)
    rbox('mon', (1.75, 2.45, 1.17), (0.8, 0.06, 0.5), mat('mon', '#4A4F7A', rough=0.4), bevel=0.03)
    rbox('mon_scr', (1.75, 2.415, 1.18), (0.7, 0.01, 0.4), mat('scr', '#9FD8FF', emit='#9FD8FF', es=1.2),
         bevel=0.01)
    rbox('mon_st', (1.75, 2.47, 0.88), (0.08, 0.05, 0.2), mat('mon', '#4A4F7A'), bevel=0.02)
    rbox('mug', (1.25, 2.2, 0.86), (0.1, 0.1, 0.13), mat('mug', '#FF9F43', rough=0.5), bevel=0.04)

    # plant (left back)
    cyl('pot', (-2.15, 2.4, 0.22), 0.22, 0.44, mat('pot', '#FF9FB0', rough=0.6), bevel=0.04)
    leaf = mat('leaf', '#9EDB9A', rough=0.6)
    for i, (dx, dz, r) in enumerate(((0, 0.62, 0.26), (-0.17, 0.52, 0.18), (0.17, 0.55, 0.19), (0, 0.85, 0.17))):
        sphere(f'leaf{i}', (-2.15 + dx, 2.4, dz), (r, r, r * 1.15), leaf)

    # cast
    cast = [
        Ghost('hero', '#FBF6E9', (0, 0, 0), lag=0.0, hero=True),
        Ghost('mint', '#C9F2E0', (-0.85, 0.35, 0), lag=0.03, appear=T_B),
        Ghost('lav', '#DDD2FF', (0.85, 0.35, 0), lag=0.05, appear=T_B + 0.08),
        Ghost('peach', '#FFD8C8', (-0.45, 1.05, 0), lag=0.04, appear=T_D),
        Ghost('sky', '#CDE5FF', (0.45, 1.05, 0), lag=0.02, appear=T_D + 0.08),
    ]

    # lights
    def area(name, loc, size, energy, tgt=(0, 0, 0.8), color=(1, 1, 1)):
        L = bpy.data.lights.new(name, 'AREA')
        L.size = size
        L.energy = energy
        L.color = color
        o = link(bpy.data.objects.new(name, L))
        o.location = loc
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return o

    area('key', (-2.6, -3.6, 4.6), 5.0, 900, color=(1.0, 0.97, 0.93))
    area('fill', (3.2, -3.0, 2.4), 4.0, 380, color=(0.93, 0.95, 1.0))
    area('top', (0, 1.0, 5.2), 3.0, 320, tgt=(0, 0.5, 0))
    area('wallwash', (0, -1.0, 4.5), 6.0, 250, tgt=(0, 3.0, 2.0))

    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.92, 0.9, 1.0, 1)
    bg.inputs['Strength'].default_value = 0.55

    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    link(cam)
    cam.data.sensor_fit = 'AUTO'
    sc.camera = cam
    return dict(cast=cast, hands=hands, win_em=em, cam=cam)


SHOTS = [  # (t0, t1, pos0, pos1, target, lens)
    (0.0, DROP, (0.1, -2.75, 1.0), (0.05, -2.4, 0.98), (0, 0, 0.88), 38),
    (DROP, T_B, (0.0, -3.4, 1.1), (0.3, -3.1, 1.05), (0, 0.2, 0.75), 35),
    (T_B, T_C, (-0.4, -4.3, 1.35), (0.4, -4.1, 1.35), (0, 0.4, 0.8), 32),
    (T_C, T_D, (1.9, -3.1, 0.7), (1.6, -2.75, 0.7), (-0.1, 0.3, 0.8), 32),
    (T_D, T_E, (0.0, -5.0, 2.0), (0.0, -4.6, 1.85), (0, 0.7, 0.95), 32),
    (T_E, END + 0.1, (0.0, -4.9, 1.45), (0.0, -4.4, 1.4), (0, 0.6, 0.95), 33),
]


def set_shot(cam, t):
    for t0, t1, p0, p1, tg, lens in SHOTS:
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u) * 0.5 + u * 0.5
            pos = lerpv(p0, p1, u)
            cam.location = pos
            cam.rotation_euler = (Vector(tg) - pos).to_track_quat('-Z', 'Y').to_euler()
            cam.data.lens = lens
            return


def set_world(W, t):
    h = clock_hours(t)
    W['hands']['hour'].rotation_euler = (0, 2 * math.pi * ((h % 12) / 12), 0)
    W['hands']['minute'].rotation_euler = (0, 2 * math.pi * ((h * 60) % 60) / 60, 0)
    night = smooth((t - T_D) / 2.8)
    c0, c1 = lin('#FFC09E'), lin('#3B3F8F')
    W['win_em'].inputs['Color'].default_value = tuple(lerp(a, b, night) for a, b in zip(c0, c1))
    for g in W['cast']:
        g.apply(t)
    set_shot(W['cam'], t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--times', default='')
    ap.add_argument('--frames', default='')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--samples', type=int, default=32)
    ap.add_argument('--view', default='AgX')
    ap.add_argument('--exposure', type=float, default=0.0)
    ap.add_argument('--look', default='')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    W = build()
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = a.samples
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = int(a.scale * 100)
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = a.view
    sc.view_settings.exposure = a.exposure
    if a.look:
        sc.view_settings.look = a.look
    sc.render.fps = FPS
    jobs = []
    if a.times:
        jobs = [(float(x), f'{a.out}/t_{float(x):05.2f}.png') for x in a.times.split(',')]
    if a.frames:
        f0, f1 = map(int, a.frames.split(':'))
        jobs = [(f / FPS, f'{a.out}/f_{f:05d}.png') for f in range(f0, f1)]
    t_start = time.time()
    for i, (t, path) in enumerate(jobs):
        if os.path.exists(path) and a.frames:
            continue
        set_world(W, t)
        sc.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        if i < 3 or i % 60 == 0:
            print(f'rendered {path} {time.time() - t0:.2f}s', flush=True)
    print(f'done {len(jobs)} in {time.time() - t_start:.1f}s', flush=True)


if __name__ == '__main__':
    main()
