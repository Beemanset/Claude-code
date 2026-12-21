"""Imports the autorouted session, adds ground pours on both layers, fills them and writes a DRC report."""
import sys, os, pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ses_import import import_ses
src, ses, out, rpt = sys.argv[1:5]
b = pcbnew.LoadBoard(src)
if ses != "-": print("tracks, vias:", import_ses(b, ses))
MM = pcbnew.FromMM
OUTLINE = [(68.0, 72.0), (132.0, 72.0), (132.0, 109.3), (68.0, 109.3)]  # KiCad mm, whole board
# drop short stubs the router left with a free end
def ends_free(t):
    free = 0
    for pt in (t.GetStart(), t.GetEnd()):
        hit = False
        for o in b.GetTracks():
            if o.m_Uuid.AsString() == t.m_Uuid.AsString() or o.GetNetCode() != t.GetNetCode(): continue
            if o.Type() == pcbnew.PCB_VIA_T:
                hit |= (o.GetPosition() - pt).EuclideanNorm() < pcbnew.FromMM(0.31)
            else:
                hit |= o.GetLayer() == t.GetLayer() and (o.GetStart() == pt or o.GetEnd() == pt)
        for p in b.GetPads():
            if p.GetNetCode() == t.GetNetCode() and p.HitTest(pt): hit = True
        free += not hit
    return free
# remove duplicate segments (same ends, same layer) the router sometimes leaves
seen = set()
for t in list(b.GetTracks()):
    if t.Type() != pcbnew.PCB_TRACE_T: continue
    a, c = (t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y)
    k = (t.GetLayer(), t.GetNetCode(), min(a, c), max(a, c))
    if k in seen: b.Remove(t)
    else: seen.add(k)
changed = True
while changed:
    changed = False
    for t in list(b.GetTracks()):
        if t.Type() == pcbnew.PCB_TRACE_T and t.GetLength() < pcbnew.FromMM(5.0) and ends_free(t):
            b.Remove(t); changed = True
gnd = b.FindNet("GND")
for z in list(b.Zones()):
    if z.GetNetname() == "GND": b.Remove(z)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(gnd); z.SetZoneName("GND")
    z.SetLocalClearance(MM(0.3)); z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.4)); z.SetThermalReliefSpokeWidth(MM(0.4))
    o = z.Outline(); o.NewOutline()
    # main body only: the pour stops short of the finger tab
    for x, y in OUTLINE: o.Append(pcbnew.VECTOR2I(MM(x), MM(y)))
    b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(out, b)
pcbnew.WriteDRCReport(b, rpt, pcbnew.EDA_UNITS_MILLIMETRES, True)
