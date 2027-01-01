"""GX05 Apex-X, 3-bosqich: LED tuzilishi, qizish rangi, yumaloq qirralar, oyna hoshiyasi, dvigatel va salon mayda qismlari.
Shakl, o'lcham va asosiy ranglar o'zgarmaydi."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from surf import to_object, box_uv
from prim import mat, box, cyl, lathe, tube, text, smooth_path
from hq import strip, basis, thread
import hq2


def materials(M):
    def N(k):
        nt = M[k].node_tree; return nt, nt.nodes["Principled BSDF"], lambda t: nt.nodes.new("ShaderNode" + t), nt.links.new
    def led(k, axis, pitch, lo, hi, core):                  # diodlar qatori: nuqtali yorug'lik + o'rtasi yorqin, cheti to'q
        nt, b, n, L = N(k); e = b.inputs["Emission Strength"].default_value; c = n("TexCoord"); s = n("SeparateXYZ"); L(c.outputs["Object"], s.inputs[0]); w = n("Math"); w.operation = "SINE"; m = n("Math"); m.operation = "MULTIPLY"; m.inputs[1].default_value = math.tau / pitch
        L(s.outputs[axis], m.inputs[0]); L(m.outputs[0], w.inputs[0]); r = n("MapRange"); L(w.outputs[0], r.inputs[0])
        for i, q in enumerate((-.9, .9, lo * e, hi * e)): r.inputs[i + 1].default_value = q
        f = n("LayerWeight"); f.inputs[0].default_value = .5; g = n("MapRange"); L(f.outputs["Facing"], g.inputs[0])
        for i, q in enumerate((.05, .75, core, .15)): g.inputs[i + 1].default_value = q
        x = n("Math"); x.operation = "MULTIPLY"; L(r.outputs[0], x.inputs[0]); L(g.outputs[0], x.inputs[1]); L(x.outputs[0], b.inputs["Emission Strength"])
    led("red", 0, .016, .45, 1.15, 1.5); led("brake", 2, .012, .35, 1.3, 1.7); led("amber", 2, .012, .5, 1.2, 1.3)
    M["white"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6
    # soplo: ko'k titan, qizigan joylarida binafsha-bronza tus, aylana bo'ylab ishlov izi
    nt, b, n, L = N("tiblue"); base = tuple(b.inputs["Base Color"].default_value); c = n("TexCoord"); t = n("TexNoise"); t.inputs["Scale"].default_value = 16; t.inputs["Detail"].default_value = 4; L(c.outputs["Object"], t.inputs["Vector"]); r = n("ValToRGB"); L(t.outputs[0], r.inputs[0])
    r.color_ramp.elements[0].position = .34; r.color_ramp.elements[0].color = (.16, .07, .20, 1); r.color_ramp.elements[1].position = .52; r.color_ramp.elements[1].color = base; q = r.color_ramp.elements.new(.74); q.color = tuple(.55 * a for a in base[:3]) + (1,)
    L(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .33
    # haqiqiy buyumda ustara qirra bo'lmaydi: 1 mm yumaloqlik (soya hisobida, geometriya o'zgarmaydi)
    for k, rad in (("carbon", .0012), ("trim", .0010), ("alu", .0008), ("plast", .0010), ("satin", .0010), ("caliper", .0015)):
        nt, b, n, L = N(k); v = n("Bevel"); v.samples = 4; v.inputs["Radius"].default_value = rad; old = b.inputs["Normal"].links
        if old and old[0].from_node.type == "BUMP": L(v.outputs[0], old[0].from_node.inputs["Normal"])
        elif not old: L(v.outputs[0], b.inputs["Normal"])
    # shina: yon tomonda mayin chang
    nt, b, n, L = N("rubber"); c = n("TexCoord"); t = n("TexNoise"); t.inputs["Scale"].default_value = 7; t.inputs["Detail"].default_value = 8; t.inputs["Roughness"].default_value = .7; L(c.outputs["Object"], t.inputs["Vector"]); r = n("ValToRGB"); L(t.outputs[0], r.inputs[0])
    r.color_ramp.elements[0].position = .45; r.color_ramp.elements[0].color = (.0125, .0125, .013, 1); r.color_ramp.elements[1].position = .80; r.color_ramp.elements[1].color = (.040, .037, .033, 1); L(r.outputs[0], b.inputs["Base Color"])
    M["foil"] = mat("heat_foil", (.62, .62, .61), 1, .34); nt, b, n, L = N("foil"); c = n("TexCoord"); v = n("TexVoronoi"); v.inputs["Scale"].default_value = 75; u = n("Bump"); u.inputs["Strength"].default_value = .5; u.inputs["Distance"].default_value = .0015
    L(c.outputs["Object"], v.inputs["Vector"]); L(v.outputs["Distance"], u.inputs["Height"]); L(u.outputs[0], b.inputs["Normal"])
    nt, b, n, L = N("carpet"); c = n("TexCoord"); t = n("TexNoise"); t.inputs["Scale"].default_value = 420; t.inputs["Detail"].default_value = 3; r = n("ValToRGB"); L(c.outputs["Object"], t.inputs["Vector"]); L(t.outputs[0], r.inputs[0])
    r.color_ramp.elements[0].position = .35; r.color_ramp.elements[0].color = (.028, .029, .031, 1); r.color_ramp.elements[1].position = .7; r.color_ramp.elements[1].color = (.11, .112, .118, 1); L(r.outputs[0], b.inputs["Base Color"])


def frit(name, S, m, w=.018, off=.0022):
    """Oyna chetidagi qora keramik hoshiya."""
    if S.f: to_object(strip(S, [(-w, off), (0, off)], [(0, 1), (0, 1)]), name, m)


def engine(M, Y, dz, wr):
    d = dz * .7; ye = Y(-1.05); zp = .7725 + d
    for s in (1, -1):
        for y in np.linspace(-.25, .21, 5): hq2.screw(M, (s * .066, ye + y, zp - .0045), (s * .25, 0, 1), .0065, "ti")
        q = s * .72; n = Vector((math.sin(q), 0, math.cos(q))); c = Vector((0, ye - .02, .50 + d)) + n * .15; u = Vector((n.z, 0, -n.x)) * s; top = c + n * .1185
        for k in range(4):                                  # g'altak raz'yomi va sim
            y = ye + .20 - k * .145; p = top + Vector((0, y - c.y, 0)); box("coil_plug", (0, 0, 0), (.022, .018, .014), M["trim"], .003).data.transform(Matrix.Translation(p + n * .020 + u * .018) @ basis((0, 1, 0), n))
            tube("coil_wire", [p + n * .022 + u * .028, p + n * .030 + u * .045 + Vector((0, .012, 0)), p + n * .004 + u * .070 + Vector((0, .02, 0))], .0032, M["tape"], 8, 4)
        tube("coil_loom", [top + u * .071 + n * .004 + Vector((0, y, 0)) for y in np.linspace(-.27, .27, 7)], .0075, M["tape"], 10, 4)
        tube("fuel_rail", [(s * .088, ye + y, .690 + d) for y in (-.26, 0, .24)], .0085, M["alu"], 14, 2)
        for k in range(4): y = ye + .20 - k * .145; cyl("injector", (s * .088, y - .03, .688 + d), (s * .110, y - .03, .655 + d), .0070, M["trim"], seg=12)
        for y in (-.24, -.08, .08, .22):                    # klapan qopqog'i boltlari
            for e in (-.070, .070): hq2.screw(M, top + u * e + Vector((0, y, 0)) - n * .0015, n, .0060, "ti")
        hq2.hose(M, [(s * .30, ye + .30, .60 + d), (s * .34, ye + .40, .58 + d), (s * .44, ye + .40, .52 + d), (s * .53, ye + .28, .55 + d)], .016)
        hq2.hose(M, [(s * .12, ye - .30, .66 + d), (s * .20, ye - .40, .66 + d), (s * .30, ye - .42, .58 + d)], .011)
        for y in (-.02, -.36):                              # turbina ustidagi issiqlik qalqoni
            V = []; x0, z0 = s * .365, .575 + d
            for y1 in (y + .05, y + .17):
                V.append([(x0 + math.cos(t) * .088, ye + y1, z0 + math.sin(t) * .088) for t in np.linspace(.5, math.pi - .5, 11)])
            me = bpy.data.meshes.new("heat_shield"); me.from_pydata(V[0] + V[1], [], [(j, j + 1, j + 12, j + 11)[::-1] for j in range(10)]); me.materials.append(M["foil"]); o = bpy.data.objects.new("heat_shield", me); bpy.context.scene.collection.objects.link(o)
            m = o.modifiers.new("q", "SOLIDIFY"); m.thickness = .002; e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = e; box_uv(e)
            for p in e.polygons: p.use_smooth = abs(p.normal.y) < .5
        for y, zb in ((Y(-.80), .735 + d), (Y(-1.75), .70 + d)):   # diagonal tirgovichlarning ramadagi tayanchi
            x = s * .47; zf = .6175 + d + (y - Y(-1.30)) * .04
            box("brace_foot", (x, y, zf + .004), (.050, .060, .008), M["alu"], .002); cyl("brace_post", (x, y, zf), (x, y, zb), .0105, M["alu"], seg=16); lathe("brace_eye", (x - .013, y, zb), (1, 0, 0), [(0, 0), (.019, 0), (.021, .003), (.021, .023), (.019, .026), (0, .026)], M["steel"], 24)
            for e in (-.021, .021): hq2.screw(M, (x, y + e, zf + .008), (0, 0, 1), .0055, "ti")
    T = Matrix.Translation((0, Y(-.66), .55)) @ Matrix.Rotation(.12, 4, "X")                  # motor ortidagi devor: issiqlik qalqoni
    box("firewall_foil", (0, 0, 0), (.86, .004, .30), M["foil"], .0015).data.transform(T @ Matrix.Translation((0, -.0225, .13)))
    for k in range(6): box("firewall_rib", (0, 0, 0), (.80, .006, .010), M["foil"], .003).data.transform(T @ Matrix.Translation((0, -.026, .015 + k * .046)))
    for x in (-.41, -.14, .14, .41):
        for z in (-.008, .268): hq2.screw(M, T @ Vector((x, -.0245, z)), (0, -1, 0), .0075)
    lathe("oil_cap", (.0, ye + .235, zp - .002), (0, 0, 1), [(.020, 0), (.022, .004), (.022, .014), (.018, .017), (0, .017)], M["trim"], 24)
    text("plenum_label", "4.0 QUAD-TURBO", .0145, Matrix.Translation((0, ye - .165, zp + .0004)) @ basis((1, 0, 0), (0, 0, 1)), M["label"], .0002)
    P = smooth_path([(.20, wr + .10, .645 + d), (.10, wr + .16, .665 + d), (-.10, wr + .16, .665 + d), (-.20, wr + .10, .645 + d)], 8); tube("bay_loom", P, .0085, M["tape"], 10, 1)
    for x in (-.17, -.06, .06, .17):
        for y in (-.085, .085): hq2.screw(M, (x, wr - .04 + y, .6355 + d), (0, 0, 1), .0055, "ti")


def cabin(M, Y, dz):
    for s in (1, -1):                                       # gilam chekkasidagi chok va poshna taglik
        x, y = s * .36, Y(.38); a, b = .195, .265; P = [(x - a, y - b, .2005), (x + a, y - b, .2005), (x + a, y + b, .2005), (x - a, y + b, .2005), (x - a, y - b, .2005)]
        thread("mat_stitch", [(P, (0, 0, 1))], M["thread"])
    box("heel_pad", (-.36, Y(.50), .2012), (.24, .17, .004), M["seal"], .0015)
    for k in range(7): box("heel_rib", (-.36, Y(.50) - .066 + k * .022, .2042), (.21, .007, .003), M["trim"], .001)
