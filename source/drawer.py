"""Builds the Drawer node group: a dovetailed box with a separate front. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def path(q, s, v, parts, start=0., stop=0.):
    """Bends a flat strip. `parts` is a list of (length, turn before it). s runs along it and v across it. `start` and `stop` are the angles of the end cuts."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; cos, sin, tan = (lambda a: q.m('COSINE', a)), (lambda a: q.m('SINE', a)), (lambda a: q.m('TANGENT', a)); px = py = 0.; way = 0.; nodes = [(0., 0.)]; dirs = []; used = [1.]
    for i, (l, turn) in enumerate(parts): way = add(way, turn) if i else 0.; dirs.append((cos(way), sin(way)) if i else (1., 0.)); px, py = add(px, mul(l, dirs[-1][0])), add(py, mul(l, dirs[-1][1])); nodes.append((px, py))
    used = [1.] + [q.gt(l, 1e-6) for l, _ in parts[1:]] + [0.]; M = [(tan(start), 1.)]
    for i in range(1, len(parts) + 1):
        d0 = dirs[i - 1]; end = (add(mul(d0[1], -1.), mul(d0[0], tan(stop))), add(d0[0], mul(d0[1], tan(stop))))
        if i == len(parts): M.append(end); continue
        d1 = dirs[i]; k = div(1., add(1., mul(d0[0], d1[0]), mul(d0[1], d1[1]))); M.append(tuple(q.sw(used[i], end[a], mul(add(*n), k)) for a, n in enumerate((((mul(d0[1], -1.)), mul(d1[1], -1.)), (d0[0], d1[0])))))
    x, y = mul(v, M[0][0]), mul(v, M[0][1]); before = 0.
    for i, (l, _) in enumerate(parts):
        t = mul(q.cl(div(sub(s, before), q.mx(l, 1e-6)), 0., 1.), used[i]); before = add(before, l); x = add(x, mul(t, add(sub(nodes[i + 1][0], nodes[i][0]), mul(v, sub(M[i + 1][0], M[i][0]))))); y = add(y, mul(t, add(sub(nodes[i + 1][1], nodes[i][1]), mul(v, sub(M[i + 1][1], M[i][1])))))
    return x, y


def lathe(q, shape, r, cols):   # a small turned piece on the Z axis. `shape` is a list of (radius, height), from the middle of the top round to the middle of the bottom
    rows = len(shape) - 1; gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; gr.inputs[2].default_value = rows + 1; q.L(q.add(cols, 1.), gr.inputs[3]); a, b, _ = q.sep(q.here()); i, j = q.m('ROUND', q.mul(q.add(a, .5), rows)), q.m('ROUND', q.mul(q.add(b, .5), cols)); w = q.mul(q.div(q.m('MODULO', j, cols), cols), 2 * math.pi); rr, h = q.mul(q.pick(i, *[c[0] for c in shape]), r), q.pick(i, *[c[1] for c in shape])
    m = q.move(gr.outputs[0], q.xyz(q.mul(rr, q.m('COSINE', w)), q.mul(rr, q.m('SINE', w)), h)); X, Y, Z = q.sep(q.here()); m = q.store(m, 'UVMap', q.xyz(q.add(X, Z), Y, 0.), 'FLOAT2', 'CORNER'); md = q.N('GeometryNodeMergeByDistance'); md.inputs['Distance'].default_value = 1e-7; q.L(m, md.inputs[0]); return md.outputs[0]


def place(q, points, piece, turn=None):
    n = q.N('GeometryNodeInstanceOnPoints'); q.L(points, n.inputs['Points']); q.L(piece, n.inputs['Instance'])
    if turn is not None: e = q.N('FunctionNodeEulerToRotation'); q.L(turn, e.inputs[0]); q.L(e.outputs[0], n.inputs['Rotation'])
    r = q.N('GeometryNodeRealizeInstances'); q.L(n.outputs[0], r.inputs[0]); return r.outputs[0]


def levels(q, menu): q.lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); menu.default_value = 'Hero'; return (lambda *v: q.pick(q.lvl, *v)), q.pick(q.lvl, 1., 1., 0.)
DETAIL = 'Hero for close-ups, Standard for a few metres away, Background for filling a scene'


def build():
    g, I, S = group('Drawer')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .33, .06, 2., 'DISTANCE', 'Of the front'); S(p, 'Height', 'Float', .16, .03, 1., 'DISTANCE', 'Of the front'); S(p, 'Depth', 'Float', .50, .08, 1.5, 'DISTANCE', 'Over everything'); S(p, 'Front thickness', 'Float', .019, .006, .06, 'DISTANCE'); S(p, 'Box thickness', 'Float', .0125, .005, .04, 'DISTANCE', 'Of the sides and back'); S(p, 'Side gap', 'Float', .0130, 0., .1, 'DISTANCE', 'How much narrower the box is than the front, on each side. Leaves room for slides'); S(p, 'Bottom gap', 'Float', .012, 0., .1, 'DISTANCE', 'From the bottom of the front to the box'); S(p, 'Top gap', 'Float', .025, 0., .5, 'DISTANCE', 'From the top of the front to the box')
    p = I.new_panel('Front'); S(p, 'Finger bevel', 'Float', .012, 0., .04, 'DISTANCE', 'Slopes the top of the front back, to pull it open by. 0 for none'); S(p, 'Bevel height', 'Float', .022, .004, .1, 'DISTANCE'); S(p, 'Finger scoop', 'Float', 0., 0., .06, 'DISTANCE', 'Cuts a dip in the top edge. 0 for none'); S(p, 'Scoop width', 'Float', .14, .03, 1., 'DISTANCE'); S(p, 'Edge radius', 'Float', .0025, .0003, .02, 'DISTANCE')
    p = I.new_panel('Box'); S(p, 'Dovetails', 'Int', 0, 0, 30, tip='At each corner. 0 chooses a number to suit the height'); p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000); S(p, 'Edge wear', 'Float', .2, 0., 1., 'FACTOR')
    p = I.new_panel('Materials'); [S(p, n, 'Material') for n in ('Front', 'Front end grain', 'Box', 'Box end grain', 'Bottom')]; menu = S(None, 'Detail', 'Menu', tip=DETAIL); p = I.new_panel('Finger grooves'); S(p, 'Groove depth', 'Float', 0., 0., .04, 'DISTANCE', 'Cuts a hollow along the top edge, stopping short of the ends. 0 for none'); S(p, 'Groove height', 'Float', .020, .004, .1, 'DISTANCE'); S(p, 'Groove margin', 'Float', .038, 0., .5, 'DISTANCE', 'From each end of the front to the groove'); S(p, 'Bottom groove', 'Bool', True, tip='Another one along the bottom edge')
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); W, H, D, F, t = (gi[n] for n in ('Width', 'Height', 'Depth', 'Front thickness', 'Box thickness')); big = fine(.0020, .009, 9.); one = 9.; F = q.mn(F, mul(D, .4)); t = q.mn(t, q.mn(mul(W, .16), mul(sub(D, F), .25)))   # a tiny drawer gets thinner wood
    wb = q.mx(sub(W, mul(gi['Side gap'], 2.)), mul(t, 3.)); hb = q.mx(sub(sub(H, gi['Bottom gap']), gi['Top gap']), .012); z0 = q.mn(gi['Bottom gap'], sub(H, hb)); db = q.mx(sub(D, F), mul(t, 3.)); y0 = F; inner = sub(db, mul(t, 2.)); soft = .0009; wear = gi['Edge wear']; seeds = iter(range(100, 200, 4))
    def piece(L_, W_, T_, r, steps, mats, spot, ends=1., rubbing=.6, warp=None, sawn=False):   # a board lying along its own X. spot turns its (x, y, z) into a place in the box
        k = next(seeds); geo, C = slab(q, L_, W_, T_, r, steps, ends); x, y, z = C['pos']; isend, isedge = q.gt(q.ab(C['side'][0]), .5), q.gt(q.ab(C['side'][1]), .5); a, b, c = warp(x, y, z, C) if warp else (x, y, z); rub = mul(q.gauss(div(C['edge'], .0035)), q.cl(add(.5, mul(q.noise((C['x'], C['y'], C['z']), 24., 2., float(k)), .9)), 0., 1.3), wear, rubbing); geo, K = q.keep(geo, dict(x=C['x'], y=b if sawn else C['y'], z=C['z'], r=rub)); geo = q.move(geo, q.xyz(*spot(a, b, c)))
        u = sw(isend, add(K['x'], q.rnd(k, 0., 3.)), add(K['y'], q.rnd(k + 1, .15, .21))); v = sw(isend, add(K['y'], mul(isedge, K['z']), mul(q.lt(C['side'][2], -.5), T_), q.rnd(k + 2, 0., 3.)), add(K['z'], q.rnd(k + 3, .13, .18))); geo = q.store(q.store(geo, 'UVMap', q.xyz(u, v, 0.), 'FLOAT2', 'CORNER'), 'wear', q.cl(K['r'])); return q.paint(q.paint(geo, mats[0]), mats[1], isend)
    # the front: its face is towards -Y
    gd, gh, gm = q.mn(gi['Groove depth'], mul(F, .7)), q.mn(gi['Groove height'], mul(H, .4)), gi['Groove margin']; rows = q.mx(q.m('ROUND', div(H, q.mn(big, div(H, fine(20., 12., 6.))))), 1.); cell = div(H, rows)
    def shape(x, y, z, C):
        line = sub(mul(H, .5), gh); far = sub(q.ab(y), line); y = sw(mul(q.gt(gd, 1e-6), q.lt(q.ab(far), mul(cell, .5))), y, mul(line, q.m('SIGN', y)))   # a row of points sits right on the groove's edge
        up = div(q.mx(sub(add(y, mul(gi['Bevel height'], 1.)), mul(H, .5)), 0.), gi['Bevel height']); slope = mul(q.mn(gi['Finger bevel'], mul(F, .75)), up); far = q.cl(div(q.ab(x), mul(gi['Scoop width'], .5))); dip = mul(q.mn(gi['Finger scoop'], mul(H, .5)), q.ease(sub(1., far), 0., .55), q.cl(div(add(y, mul(H, .5)), H)))
        u = q.cl(div(sub(q.ab(y), line), gh)); hollow = q.m('SQRT', q.mx(sub(1., mul(sub(1., u), sub(1., u))), 0.)); ends = q.ease(sub(sub(mul(W, .5), gm), q.ab(x)), 0., .022); hollow = mul(gd, hollow, ends, q.mx(q.gt(y, 0.), gi['Bottom groove'])); return x, sub(y, dip), sub(z, mul(add(slope, hollow), div(add(z, mul(F, .5)), F)))
    front = piece(W, H, F, gi['Edge radius'], (q.mn(big, div(W, 24.)), q.mn(big, div(H, fine(20., 12., 6.))), one), ('Front', 'Front end grain'), lambda x, y, z: (x, sub(mul(F, .5), z), add(y, mul(H, .5))), 0., 1., shape, True)   # sawn: a scoop cuts through the grain instead of bending it
    # the box: sides between the two ends, and dovetails where they meet
    grid = (fine(.02, .06, 9.), fine(.01, .03, 9.), one); side = lambda s: piece(sw(mid, db, inner), hb, t, soft, grid, ('Box', 'Box end grain'), lambda x, y, z: (add(mul(z, s), (wb_ := mul(sub(wb, t), .5 * s))), add(mul(x, s), y0, mul(db, .5)), add(y, z0, mul(hb, .5))))
    end = lambda s: piece(sub(wb, mul(t, 2.)), hb, t, soft, grid, ('Box', 'Box end grain'), lambda x, y, z: (mul(x, -s), add(mul(z, s), y0, mul(db, .5), mul(sub(db, t), .5 * s)), add(y, z0, mul(hb, .5))))
    pads = piece(add(inner, .008), sub(wb, mul(sub(t, .004), 2.)), .006, .0002, grid, ('Bottom', 'Bottom'), lambda x, y, z: (mul(y, -1.), add(x, y0, mul(db, .5)), add(z, z0, .013)))
    n = sw(q.gt(gi['Dovetails'], .5), q.mx(q.m('ROUND', div(hb, .030)), 2.), gi['Dovetails']); pitch = div(hb, n); flare = q.mn(mul(t, .16), mul(pitch, .15)); base = mul(pitch, .27); ALONG = (div(t, 2.), one, one); bottom, top = z0, add(z0, hb)
    def joints(count, tail):   # one tail or pin at each point, at all four corners
        long = q.mx(count, 1.); line = q.N('GeometryNodeMeshLine'); q.L(mul(long, 4.), line.inputs['Count']); k = q.index(); corner, i = q.m('FLOOR', div(k, long)), q.m('MODULO', k, long); right, back = q.m('MODULO', corner, 2.), q.gt(corner, 1.5); sx, sy = sub(mul(right, 2.), 1.), sub(mul(back, 2.), 1.); z = add(z0, mul(add(i, .5 if tail else 0.), pitch)); middle = add(y0, mul(db, .5)); pts, P = q.keep(line.outputs[0], dict(x=mul(sub(wb, t), .5, sx), y=add(middle, mul(sub(db, t), .5, sy)), z=z, a=sw(back, 0., math.pi)))
        if tail: size, warp = (t, mul(base, 2.), t), (lambda x, y, z, C: (x, mul(y, add(1., mul(div(sub(mul(t, .5), x), t), div(flare, base)))), z)); mats = ('Box', 'Box end grain'); spot = lambda x, y, z: (z, x, y)       # flares towards the end of the box, which is -Y before turning
        else: w = sub(pitch, mul(base, 2.)); size, warp = (t, w, t), (lambda x, y, z, C: (x, mul(y, sub(1., mul(div(sub(mul(t, .5), z), t), div(mul(flare, 2.), w)))), z)); mats = ('Box', 'Box end grain'); spot = lambda x, y, z: (x, z, y)
        m = piece(*size, .00012, (one, one, one), mats, spot, 1., .2, warp); m = m if tail else q.flip(m); r = place(q, q.move(pts, q.xyz(P['x'], P['y'], P['z'])), m, q.xyz(0., 0., P['a'])); x, y, z = q.sep(q.here()); return q.move(r, q.xyz(x, y, q.cl(z, bottom, top)))
    detail = swap(q, mid, None, join(q, joints(n, True), joints(add(n, 1.), False))); geo = join(q, front, side(1.), side(-1.), end(1.), end(-1.), pads, detail); q.finish(geo, q.gt(mid, .5), .55); return g
