"""ghost-expressions: mouthless expression rig for the rainbow-mohawk vinyl ghost.

Expressions without a mouth: bead eyes <-> ^^ arc eyes, wet eyes with tear pools, falling tear
drops (slide down the cheek, then drop), blush that swells + shy hatch lines (///), a sweat drop,
hands that cover the eyes / peek / hold the cheeks, crest droop, giggle tremble, sparkles.

Demo beat (7.6 s): idle -> shy (covers eyes, blush, wiggle) -> peek -> sob (tears) -> laugh it off
(^^ eyes, giggle, sparkles) -> tears of joy.

Run:
  env -u PYTHONPATH <blender3d venv>/bin/python expr.py --out DIR [--times 0.5,2,4] [--frames 0:456]
"""
import argparse
import math
import os
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ghost-kaltoe'))
from scene import (RAINBOW, bump, clamp, cyl, ease_out_back, empty, hierarchy, lerp, lerpv, lin, link,  # noqa: E402
                   mat, rbox, smooth, sphere)

FPS = 60
END = 7.6
NFRAMES = int(END * FPS)  # 456

# beat timeline (seconds)
SHY0, PEEK0, SOB0, LAUGH0, JOY0 = 1.0, 2.8, 3.6, 5.0, 6.1


def curve_tube(name, pts, r, m, parent):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = link(bpy.data.objects.new(name, cu))
    o.data.materials.append(m)
    o.parent = parent
    return o


def body_y(x, z):
    """front surface of the body ellipsoid (centre z .62, radii .5/.46/.475) in sq space"""
    q = 1 - (x / 0.5) ** 2 - ((z - 0.62) / 0.475) ** 2
    return -0.46 * math.sqrt(max(q, 0.0))


class Ghost:
    def __init__(self, name, body_hex, home):
        self.name, self.home = name, Vector(home)
        self.root = empty(name + '_root', home)
        self.sq = empty(name + '_sq', (0, 0, 0), self.root)
        mb = mat('body_' + name, body_hex, rough=0.55, spec=0.35)
        sphere(name + '_body', (0, 0, 0.62), (0.5, 0.46, 0.475), mb, self.sq)
        for s in (-1, 1):
            sphere(f'{name}_leg{s}', (0.17 * s, -0.02, 0.12), (0.13, 0.13, 0.13), mb, self.sq)
        # arms: pivot at the shoulder, arm points along pivot +Z, aimed with a quaternion
        self.arms = {}
        for s in (-1, 1):
            p = empty(f'{name}_armp{s}', (0.40 * s, 0, 0.48), self.sq)
            p.rotation_mode = 'QUATERNION'
            sphere(f'{name}_arm{s}', (0, 0, 0.12), (0.11, 0.11, 0.17), mb, p)
            self.arms[s] = p

        black = mat('eye', '#141420', rough=0.12, spec=0.9)
        white = mat('hl', '#FFFFFF', rough=0.3, emit='#FFFFFF', es=3.0)
        self.tearm = mat('tear', '#8FD8FF', rough=0.04, spec=1.0, emit='#BFEAFF', es=0.6)
        # bead eyes (open) and ^^ arcs (happy), both under one face empty
        self.face = empty(name + '_face', (0, -0.43, 0.68), self.sq)
        self.beads = {}
        self.hls = {}
        self.arcs = {}
        self.pools = {}
        for s in (-1, 1):
            e = empty(f'{name}_bead{s}', (0.15 * s, 0, 0), self.face)
            sphere(f'{name}_eye{s}', (0, 0, 0), (0.07, 0.03, 0.11), black, e)
            hl = empty(f'{name}_hlg{s}', (0, 0, 0), e)
            sphere(f'{name}_hl{s}', (-0.024, -0.028, 0.045), (0.022, 0.008, 0.024), white, hl)
            sphere(f'{name}_hlb{s}', (0.02, -0.026, -0.045), (0.011, 0.006, 0.011), white, hl)
            self.beads[s], self.hls[s] = e, hl
            a = empty(f'{name}_arcg{s}', (0.15 * s, -0.012, 0.0), self.face)
            curve_tube(f'{name}_arc{s}', [(-0.07, 0, -0.025), (0, 0, 0.04), (0.07, 0, -0.025)], 0.019, black, a)
            self.arcs[s] = a
            # tear pool: glossy half-moon along the lower lid
            pl = empty(f'{name}_poolg{s}', (0.15 * s, -0.018, -0.085), self.face)
            sphere(f'{name}_pool{s}', (0, 0, 0), (0.085, 0.016, 0.03), self.tearm, pl)
            self.pools[s] = pl

        # blush + shy hatch lines
        self.blushm = mat('blush_' + name, '#F7A8B8', rough=0.7, spec=0.2)
        hatch = mat('hatch', '#E85A7A', rough=0.6, spec=0.2)
        self.blush = {}
        self.hatch = {}
        for s in (-1, 1):
            x, z = 0.27 * s, 0.565
            g = empty(f'{name}_blushg{s}', (x, body_y(x, z) + 0.006, z), self.sq)
            g.rotation_euler = (0, 0, math.radians(31) * s)
            sphere(f'{name}_blush{s}', (0, 0, 0), (0.065, 0.012, 0.04), self.blushm, g)
            self.blush[s] = g
            h = empty(f'{name}_hatchg{s}', (x, body_y(x, z) - 0.008, z), self.sq)
            h.rotation_euler = (0, 0, math.radians(31) * s)
            for i in range(3):
                sphere(f'{name}_hatch{s}{i}', (-0.045 + 0.045 * i, 0, 0), (0.011, 0.008, 0.042), hatch, h,
                       rot=(0, math.radians(28), 0))
            self.hatch[s] = h

        # sweat drop at the temple
        self.sweat = empty(name + '_sweatg', (0.36, -0.27, 0.93), self.sq)
        sphere(name + '_sweat', (0, 0, 0), (0.04, 0.03, 0.06), self.tearm, self.sweat)
        sphere(name + '_sweat_tip', (0, 0, 0.05), (0.018, 0.015, 0.035), self.tearm, self.sweat)

        # falling tear drops: 4 per eye
        self.drops = []
        for s in (-1, 1):
            for k in range(4):
                d = empty(f'{name}_dropg{s}{k}', (0, 0, 0), self.sq)
                sphere(f'{name}_drop{s}{k}', (0, 0, 0), (0.026, 0.02, 0.036), self.tearm, d)
                sphere(f'{name}_droptip{s}{k}', (0, 0, 0.028), (0.012, 0.01, 0.024), self.tearm, d)
                self.drops.append((s, k, d))

        # sparkles (4-point stars) around the head
        spk = mat('spark', '#FFE27A', rough=0.3, emit='#FFE27A', es=4.0)
        self.sparks = []
        for i, (px, pz) in enumerate(((-0.62, 1.12), (0.66, 1.02), (-0.55, 0.62), (0.6, 0.55))):
            g = empty(f'{name}_spk{i}', (px, -0.3, pz), self.root)
            sphere(f'{name}_spka{i}', (0, 0, 0), (0.013, 0.008, 0.075), spk, g)
            sphere(f'{name}_spkb{i}', (0, 0, 0), (0.075, 0.008, 0.013), spk, g)
            self.sparks.append(g)

        self.crest = empty(name + '_crest', (0, 0, 1.0), self.sq)
        lens = [0.20, 0.25, 0.28, 0.27, 0.24]
        for i, (L, c) in enumerate(zip(lens, RAINBOW)):
            x = -0.22 + 0.11 * i
            zt = 0.62 + 0.475 * math.sqrt(max(0.0, 1 - (x / 0.5) ** 2)) - 0.05
            th = math.radians(-6 + 11 * i)
            lean = math.radians(-14)
            d = Vector((math.sin(th), -math.sin(lean) * math.cos(th), math.cos(th) * math.cos(lean)))
            cen = Vector((x, 0.02, zt - 1.0)) + d * L * 0.8
            sphere(f'{name}_sp{i}', tuple(cen), (0.075, 0.075, L), mat('crest' + str(i), c, rough=0.45, spec=0.45),
                   self.crest, rot=(lean, th, 0))

    # ------------------------------------------------------------ per-frame
    def aim(self, s, shoulder, direction):
        p = self.arms[s]
        p.location = shoulder
        p.rotation_quaternion = Vector(direction).normalized().to_track_quat('Z', 'Y')

    def apply(self, t, E):
        """E: expression dict from expression(t)"""
        self.root.location = self.home + Vector((E['x'], 0, E['z']))
        self.root.rotation_euler = (0, 0, E['yaw'])
        sx = 1 / math.sqrt(E['sz'])
        self.sq.scale = (sx, sx, E['sz'])
        self.sq.rotation_euler = (E['pitch'], E['roll'], 0)
        self.crest.rotation_euler = (E['crest'], 0, 0)

        # arms: blend rest -> cover eyes -> cheeks -> up
        for s in (-1, 1):
            rest_sh, rest_d = Vector((0.40 * s, 0, 0.48)), Vector((math.sin(math.radians(130)) * s, 0,
                                                                    math.cos(math.radians(130))))
            rest_d = rest_d.lerp(Vector((0.6 * s, -0.1, 0.8)), E['wave'] * (0.5 + 0.5 * math.sin(E['wph'] + s)))
            peek = E['peek']
            cov_sh = Vector(((0.17 + 0.12 * peek) * s, -0.40, 0.60 - 0.03 * peek))
            tgt = Vector(((0.15 + 0.14 * peek) * s, -0.56, 0.72 - 0.05 * peek))
            cov_d = tgt - cov_sh
            chk_sh = Vector((0.36 * s, -0.16, 0.48))
            chk_d = Vector((0.27 * s, -0.47, 0.55)) - chk_sh
            c, k = E['cover'], E['cheek']
            sh = rest_sh.lerp(cov_sh, c).lerp(chk_sh, k)
            d = rest_d.normalized().lerp(cov_d.normalized(), c).lerp(chk_d.normalized(), k)
            self.aim(s, sh, d)

        # eyes
        h = E['happy']
        for s in (-1, 1):
            self.beads[s].scale = (1, 1, max(0.001, (1 - h) * E['blink']) * (1 + 0.12 * E['wet']))
            self.hls[s].scale = (1 + 0.5 * E['wet'],) * 3
            self.arcs[s].scale = (max(0.001, h),) * 3
            self.arcs[s].location.z = 0.0 + 0.01 * h
            pw = E['wet']
            self.pools[s].scale = (max(0.001, pw), 1, max(0.001, pw))
        # blush + hatch
        b = E['blush']
        for s in (-1, 1):
            self.blush[s].scale = (1 + 0.6 * b, 1, 1 + 0.6 * b)
            self.hatch[s].scale = (max(0.001, E['hatch']),) * 3
        c0, c1 = lin('#F7A8B8'), lin('#FF6F91')
        self.blushm.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = tuple(
            lerp(x, y, b) for x, y in zip(c0, c1))
        # sweat: pops in, slides down a little
        sw = E['sweat']
        self.sweat.scale = (max(0.001, sw),) * 3
        self.sweat.location.z = 0.93 - 0.05 * E['sweat_slide']
        # tears
        for s, k, d in self.drops:
            r = E['tears']
            if r <= 0.001:
                d.scale = (0.001,) * 3
                continue
            per = 0.95 / (1 + r)      # faster with more crying
            ph = ((t - E['tear_t0']) / per - k / 4.0 + (0.13 if s > 0 else 0.0)) % 1.0
            # 0-0.45 slide down the cheek, 0.45-1 free fall
            x0 = 0.17 * s
            if ph < 0.45:
                u = ph / 0.45
                x = x0 + 0.06 * s * u
                z = 0.585 - 0.2 * u
                y = body_y(x, z) - 0.018
                sc = 0.35 + 0.65 * smooth(u * 2.0)
            else:
                u = (ph - 0.45) / 0.55
                x = x0 + 0.06 * s + 0.08 * s * u
                z = 0.385 - 1.1 * u * u
                y = body_y(x0 + 0.06 * s, 0.385) - 0.018 - 0.12 * u
                sc = 1.0 if z > 0.06 else 0.0
            d.location = (x, y, z)
            d.scale = (max(0.001, sc * r),) * 3
        # sparkles
        for i, g in enumerate(self.sparks):
            ph = (t * 1.6 + i * 0.27) % 1.0
            sp = E['spark'] * math.sin(math.pi * ph)
            g.scale = (max(0.001, sp),) * 3
            g.rotation_euler = (0, t * 2.0 + i, 0)


def expression(t):
    E = dict(x=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0, sz=1.0, crest=0.0, blink=1.0,
             happy=0.0, wet=0.0, blush=0.0, hatch=0.0, sweat=0.0, sweat_slide=0.0, tears=0.0, tear_t0=SOB0,
             cover=0.0, peek=0.0, cheek=0.0, wave=0.0, wph=0.0, spark=0.0)
    br = math.sin(2 * math.pi * t / 1.6)
    E['sz'] = 1 + 0.015 * br
    E['crest'] = math.radians(4) * br
    E['blink'] = 1 - 0.95 * max(bump(t, 0.55, 0.05), bump(t, 3.75, 0.05))

    # SHY: blush swells, hatch lines pop, hands cover eyes, crest droops, shy wiggle
    shy = smooth((t - SHY0) / 0.35) * (1 - smooth((t - SOB0) / 0.4))
    E['blush'] = max(shy, 0.35 * smooth((t - LAUGH0) / 0.4))
    E['hatch'] = ease_out_back((t - SHY0 - 0.1) / 0.3) * (1 - smooth((t - SOB0) / 0.25))
    E['cover'] = smooth((t - SHY0 - 0.15) / 0.35) * (1 - smooth((t - SOB0) / 0.35))
    E['peek'] = smooth((t - PEEK0) / 0.25) * (1 - smooth((t - PEEK0 - 0.55) / 0.2))
    E['crest'] += math.radians(22) * shy
    E['pitch'] += math.radians(8) * shy
    wig = shy * (1 - E['peek'])
    E['roll'] += math.radians(7) * wig * math.sin(2 * math.pi * (t - SHY0) * 1.25)
    E['yaw'] += math.radians(10) * wig * math.sin(2 * math.pi * (t - SHY0) * 1.25)
    E['sz'] -= 0.05 * shy
    E['sweat'] = ease_out_back((t - PEEK0 - 0.1) / 0.3) * (1 - smooth((t - SOB0 - 0.2) / 0.3))
    E['sweat_slide'] = smooth((t - PEEK0 - 0.3) / 0.6)

    # SOB: wet eyes, tears, sob pulses, crest down
    sob = smooth((t - SOB0) / 0.3) * (1 - smooth((t - LAUGH0) / 0.3))
    E['wet'] = max(sob, 0.6 * smooth((t - JOY0) / 0.3))
    E['tears'] = max(sob, 0.8 * smooth((t - JOY0) / 0.25))
    E['tear_t0'] = SOB0 if t < JOY0 else JOY0
    E['crest'] += math.radians(14) * sob
    E['sz'] += sob * 0.05 * math.sin(2 * math.pi * (t - SOB0) * 2.2)
    E['pitch'] += math.radians(5) * sob

    # LAUGH: ^^ eyes, giggle tremble, hop, sparkles, hands to cheeks then wave
    lau = smooth((t - LAUGH0) / 0.18)
    E['happy'] = lau
    E['spark'] = lau
    E['cheek'] = smooth((t - LAUGH0) / 0.25) * (1 - smooth((t - JOY0 - 0.2) / 0.3))
    E['wave'] = smooth((t - JOY0 - 0.2) / 0.3)
    E['wph'] = 2 * math.pi * (t - JOY0) * 2.0
    E['roll'] += lau * math.radians(3) * math.sin(2 * math.pi * t * 9)   # giggle tremble
    hopph = ((t - LAUGH0) / 0.4) % 1.0
    E['z'] += lau * 0.09 * 4 * hopph * (1 - hopph)
    E['sz'] += lau * (0.05 * 4 * hopph * (1 - hopph) - 0.08 * math.exp(-(hopph / 0.1) ** 2))
    E['crest'] += lau * math.radians(14) * math.sin(2 * math.pi * hopph - 1.2)
    E['pitch'] -= lau * math.radians(4)
    return E


def build():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    rbox('floor', (0, 0, -0.05), (14, 14, 0.1), mat('floor', '#EFC9A8', rough=0.8, spec=0.2), bevel=0.01)
    rbox('wall', (0, 2.4, 3), (14, 0.1, 6), mat('wall', '#FFD6E5', rough=0.9, spec=0.1), bevel=0.01)
    cyl('rug', (0, 0.3, 0.012), 1.2, 0.024, mat('rug', '#C9B8FF', rough=0.95, spec=0.1), bevel=0.008)
    # a few soft props: cushion + star lamp
    rbox('cush', (-1.25, 1.2, 0.18), (0.7, 0.6, 0.36), mat('cush', '#BFEBD8', rough=0.9), bevel=0.15)
    sphere('lamp', (1.3, 1.6, 0.9), (0.22, 0.22, 0.22), mat('lamp', '#FFF2B3', emit='#FFE9A0', es=2.0))
    cyl('lamp_st', (1.3, 1.6, 0.4), 0.03, 0.8, mat('st', '#FFFFFF'))
    g = Ghost('hero', '#FBF6E9', (0, 0, 0))

    def area(name, loc, size, energy, tgt=(0, 0, 0.8), color=(1, 1, 1)):
        L = bpy.data.lights.new(name, 'AREA')
        L.size, L.energy, L.color = size, energy, color
        o = link(bpy.data.objects.new(name, L))
        o.location = loc
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return o

    area('key', (-2.6, -3.6, 4.6), 5.0, 900, color=(1.0, 0.97, 0.93))
    area('fill', (3.2, -3.0, 2.4), 4.0, 380, color=(0.93, 0.95, 1.0))
    area('top', (0, 1.0, 5.2), 3.0, 320, tgt=(0, 0.5, 0))
    area('wallwash', (0, -1.0, 4.5), 6.0, 250, tgt=(0, 2.4, 2.0))
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.95, 0.9, 1.0, 1)
    bg.inputs['Strength'].default_value = 0.55
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    link(cam)
    sc.camera = cam
    return dict(g=g, cam=cam)


def set_cam(cam, t):
    # medium close-up with a slow push-in; tighter during shy/sob, a bit wider for the laugh
    tight = smooth((t - SHY0) / 0.8) * (1 - smooth((t - LAUGH0) / 0.4))
    p0 = Vector((0.05, -2.9, 1.0))
    p1 = Vector((0.03, -2.25, 0.92))
    pos = p0.lerp(p1, 0.35 + 0.65 * tight) + Vector((0, 0.04 * t / END, 0))
    cam.location = pos
    tgt = Vector((0, 0, 0.78 + 0.05 * tight))
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 40


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--times', default='')
    ap.add_argument('--frames', default='')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--samples', type=int, default=32)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else None)
    os.makedirs(a.out, exist_ok=True)
    W = build()
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = a.samples
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(a.scale * 100)
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = -1.5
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
        W['g'].apply(t, expression(t))
        set_cam(W['cam'], t)
        sc.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        if i < 3 or i % 60 == 0:
            print(f'rendered {path} {time.time() - t0:.2f}s', flush=True)
    print(f'done {len(jobs)} in {time.time() - t_start:.1f}s', flush=True)


if __name__ == '__main__':
    main()
