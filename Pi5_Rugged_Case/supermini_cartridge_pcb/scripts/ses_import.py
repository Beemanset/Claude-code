"""Minimal Specctra .ses importer for KiCad 7 standalone scripts (the built-in one needs the GUI)."""
import re, pcbnew
def parse(text):
    toks = re.findall(r'\(|\)|"[^"]*"|[^\s()]+', text); i = 0
    def rd():
        nonlocal i
        t = toks[i]; i += 1
        if t == "(":
            l = []
            while toks[i] != ")": l.append(rd())
            i += 1; return l
        return t.strip('"')
    return rd()
def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]
def import_ses(board, path):
    tree = parse(open(path).read())
    routes = find(tree, "routes")[0]
    res = find(routes, "resolution")[0]; scale = {"um": 1e3, "mm": 1e6, "mil": 25400}[res[1]] / float(res[2])  # nm per unit
    layers = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    nw = find(routes, "network_out")[0]; nt = nv = 0
    for n in find(nw, "net"):
        net = board.FindNet(n[1])
        for w in find(n, "wire"):
            p = find(w, "path")[0]; layer = layers[p[1]]; width = int(float(p[2]) * scale)
            xy = [float(v) for v in p[3:]]
            pts = [(int(xy[k] * scale), int(-xy[k + 1] * scale)) for k in range(0, len(xy), 2)]
            for a, c in zip(pts, pts[1:]):
                t = pcbnew.PCB_TRACK(board); t.SetStart(pcbnew.VECTOR2I(*a)); t.SetEnd(pcbnew.VECTOR2I(*c))
                t.SetWidth(width); t.SetLayer(layer); t.SetNet(net); board.Add(t); nt += 1
        for v in find(n, "via"):
            m = re.search(r'(\d+):(\d+)', v[1]); d, dr = (int(m.group(1)), int(m.group(2))) if m else (600, 300)
            unit = 1000 if "_um" in v[1] or m else 1000
            via = pcbnew.PCB_VIA(board); via.SetPosition(pcbnew.VECTOR2I(int(float(v[2]) * scale), int(-float(v[3]) * scale)))
            via.SetWidth(d * unit); via.SetDrill(dr * unit); via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            via.SetNet(net); board.Add(via); nv += 1
    return nt, nv
