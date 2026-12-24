"""Builds the ESP32-S3 Super Mini carrier cartridge board (KiCad 7): almost all through-hole, for hand soldering.
Model coordinates (mm) match the 3D design: +Y toward the deck/fingers, +Z toward the lid.
KiCad coordinates: kx = 100 + x, ky = 100 - y."""
import sys, pcbnew
FP = "/usr/share/kicad/footprints/"
out = sys.argv[1]
b = pcbnew.BOARD()
MM = pcbnew.FromMM
def V(x, y): return pcbnew.VECTOR2I(MM(100 + x), MM(100 - y))

# ---------- design rules (JLCPCB 2-layer friendly) ----------
ds = b.GetDesignSettings()
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetTrackWidth(MM(0.3)); nc.SetClearance(MM(0.2)); nc.SetViaDiameter(MM(0.6)); nc.SetViaDrill(MM(0.3))
ds.SetCopperLayerCount(2)

nets = {}
def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n); nets[name] = n
    return nets[name]

def place(lib, name, ref, val, x, y, rot=0, pads=None):
    f = pcbnew.FootprintLoad(FP + lib + ".pretty", name)
    f.SetReference(ref); f.SetValue(val)
    b.Add(f); f.SetPosition(V(x, y)); f.SetOrientationDegrees(rot)
    for p in f.Pads():
        if pads and p.GetNumber() in pads: p.SetNet(net(pads[p.GetNumber()]))
    return f

# ---------- outline ----------
W, BACK, FRONT = 51.2, -36.2, 20.3
TAB_W, TAB_FRONT, CH = 40.6, 30.9, 0.6
def seg(a, c):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetWidth(MM(0.1)); b.Add(s)
def arc(c, st, en):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetCenter(V(*c)); s.SetStart(V(*st)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T), True)
    s.SetWidth(MM(0.1)); b.Add(s)
R = 1.0; hw = W / 2; tw = TAB_W / 2
pts = [(-hw + R, BACK), (hw - R, BACK)]
seg((-hw + R, BACK), (hw - R, BACK))
seg((hw, BACK + R), (hw, FRONT - R))
seg((hw - R, FRONT), (tw, FRONT))
seg((tw, FRONT), (tw, TAB_FRONT - CH)); seg((tw, TAB_FRONT - CH), (tw - CH, TAB_FRONT))
seg((tw - CH, TAB_FRONT), (-tw + CH, TAB_FRONT))
seg((-tw + CH, TAB_FRONT), (-tw, TAB_FRONT - CH)); seg((-tw, TAB_FRONT - CH), (-tw, FRONT))
seg((-tw, FRONT), (-hw + R, FRONT))
seg((-hw, FRONT - R), (-hw, BACK + R))
# rounded corners (centre, start), drawn as 90 degree arcs
for c, st in [((hw - R, BACK + R), (hw - R, BACK)), ((hw - R, FRONT - R), (hw, FRONT - R)),
              ((-hw + R, FRONT - R), (-hw + R, FRONT)), ((-hw + R, BACK + R), (-hw, BACK + R))]:
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetCenter(V(*c)); s.SetStart(V(*st)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(-90, pcbnew.DEGREES_T), True)
    s.SetWidth(MM(0.1)); b.Add(s)

# ---------- gold fingers: 15 a side, 2.54 pitch. Odd = top (lid side), even = bottom ----------
FING = {1:"GND",3:"+5V",5:"PI_3V3",7:"PI_SDA",9:"PI_SCL",11:"ID_SD",13:"ID_SC",15:"DETECT",
        17:"GND",19:"USB_DP",21:"USB_DN",23:"PI_GPIO4",25:"PI_GPIO17_EN",27:"PI_GPIO27_BOOT",29:"GND",
        2:"+5V",4:"GND",6:"PI_MOSI",8:"PI_MISO",10:"PI_SCLK",12:"PI_CE0",14:"PI_CE1",16:"PI_TXD",
        18:"PI_RXD",20:"PI_GPIO12",22:"PI_GPIO13",24:"PI_GPIO18",26:"PI_GPIO19",28:"PI_GPIO20",30:"PI_GPIO21"}
USED = {"GND","+5V","ID_SD","ID_SC","DETECT","USB_DP","USB_DN","PI_TXD","PI_RXD"}
ff = pcbnew.FOOTPRINT(b); ff.SetReference("J1"); ff.SetValue("Card edge 2x15 P2.54"); b.Add(ff)
ff.SetPosition(V(0, 0))
PAD_W, PAD_L, EDGE_GAP = 1.7, 7.0, 0.5
for n, nm in FING.items():
    top = n % 2 == 1
    i = (n - 1) // 2 if top else n // 2 - 1
    x = (i - 7) * 2.54
    p = pcbnew.PAD(ff); p.SetNumber(str(n)); p.SetShape(pcbnew.PAD_SHAPE_RECT)
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetSize(pcbnew.VECTOR2I(MM(PAD_W), MM(PAD_L)))
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu if top else pcbnew.B_Cu); ls.AddLayer(pcbnew.F_Mask if top else pcbnew.B_Mask)
    p.SetLayerSet(ls); ff.Add(p)
    p.SetPos0(pcbnew.VECTOR2I(MM(x), MM(-(TAB_FRONT - EDGE_GAP - PAD_L / 2)))); p.SetDrawCoord()
    if nm in USED: p.SetNet(net(nm))
    else: p.SetNet(net("NC_" + nm))   # unused deck signal: pad only, no track

# ---------- mounting holes (M2 screws, NPTH 2.4) ----------
for k, (x, y) in enumerate([(20.5, -32), (-20.5, -32), (20.5, 17), (-20.5, 17)]):
    h = pcbnew.FOOTPRINT(b); h.SetReference(f"H{k+1}"); h.SetValue("M2"); b.Add(h); h.SetPosition(V(x, y))
    p = pcbnew.PAD(h); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(pcbnew.VECTOR2I(MM(2.4), MM(2.4))); p.SetDrillSize(pcbnew.VECTOR2I(MM(2.4), MM(2.4)))
    p.SetLayerSet(pcbnew.LSET.AllCuMask()); h.Add(p); p.SetPos0(pcbnew.VECTOR2I(0, 0)); p.SetDrawCoord()
    h.SetReference(f"H{k+1}"); h.Reference().SetVisible(False)

# ---------- ESP32-S3 Super Mini, soldered flat (pins through both boards, no spacer) ----------
# USB-C toward the fingers, so its antenna end faces the back of the cartridge.
# Seen from the top with USB-C toward +Y: left column TX, RX, 1..7; right column 5V, GND, 3V3, 13..8.
DX, TOP = -10.0, -5.0            # board centre x; y of its PCB edge at the USB-C end
COL, PIN1 = 7.62, TOP - 1.6      # half row spacing (0.6 in rows), first pin 1.6 mm in from that edge
LEFT = ["SM_TX43", "SM_RX44", "IO1", "IO2", "IO3", "IO4", "IO5", "IO6", "IO7"]
RIGHT = ["+5V", "GND", "+3V3", "IO13", "IO12", "IO11", "IO10", "IO9", "IO8"]
LBL_L = ["TX", "RX", "1", "2", "3", "4", "5", "6", "7"]; LBL_R = ["5V", "G", "3V3", "13", "12", "11", "10", "9", "8"]
sm = pcbnew.FOOTPRINT(b); sm.SetReference("U1"); sm.SetValue("ESP32-S3 Super Mini"); b.Add(sm); sm.SetPosition(V(DX, TOP))
for k in range(9):
    for side, names in ((-1, LEFT), (1, RIGHT)):
        x, y = DX + side * COL, PIN1 - k * 2.54
        p = pcbnew.PAD(sm); p.SetNumber(str(k + 1 if side < 0 else 18 - k)); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_RECT if (k == 0 and side < 0) else pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(pcbnew.VECTOR2I(MM(1.7), MM(1.7))); p.SetDrillSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0)))
        p.SetLayerSet(pcbnew.PAD.PTHMask()); sm.Add(p)
        t = V(x, y); o = V(DX, TOP); p.SetPos0(pcbnew.VECTOR2I(t.x - o.x, t.y - o.y)); p.SetDrawCoord()
        p.SetNet(net(names[k]))
sm.Reference().SetVisible(False)
# outline of the Super Mini on the silk, pin labels beside each column
def box(x0, y0, x1, y1, layer=pcbnew.F_SilkS, w=0.15):
    for a, c in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer)
        s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetWidth(MM(w)); b.Add(s)
box(DX - 9, TOP, DX + 9, TOP - 22.5)
box(DX - 4.5, TOP + 1.5, DX + 4.5, TOP - 6)       # its USB-C socket
# vias under the Super Mini are tented (covered by solder mask); add Kapton tape there too, since its underside has bare pads
ls2 = pcbnew.LSET(); ls2.AddLayer(pcbnew.F_Cu); ls2.AddLayer(pcbnew.B_Cu)
# antenna end: no copper under it on either layer
ant = pcbnew.ZONE(b); ant.SetIsRuleArea(True); ant.SetDoNotAllowVias(True); ant.SetDoNotAllowTracks(True)
ant.SetDoNotAllowCopperPour(True); ant.SetDoNotAllowPads(False); ant.SetDoNotAllowFootprints(False); ant.SetLayerSet(ls2)
o = ant.Outline(); o.NewOutline()
for x, y in [(DX - 5.6, TOP - 18.5), (DX + 5.6, TOP - 18.5), (DX + 5.6, -36.2), (DX - 5.6, -36.2)]: o.Append(V(x, y))   # between the pin rows, so the end pins stay routable
b.Add(ant)

# ---------- 2x8 add-on socket (same place as before), assigned by position ----------
HDR = [("+5V","+3V3"),("GND","GND"),("IO10","IO11"),("IO12","IO13"),("IO8","IO9"),("IO5","IO6"),("IO1","IO2"),("IO3","IO4")]
HX, HY = 12.0, -19.0
h = place("Connector_PinSocket_2.54mm", "PinSocket_2x08_P2.54mm_Vertical", "J2", "2x8 socket", 0, 0, 0)
h.SetPosition(V(HX + 1.27, HY + 8.89))
for p in h.Pads():
    px = pcbnew.ToMM(p.GetPosition().x) - 100; py = 100 - pcbnew.ToMM(p.GetPosition().y)
    row = round((HY + 8.89 - py) / 2.54); col = 0 if px < HX else 1
    p.SetNet(net(HDR[row][col]))

# ---------- UART to the Pi through 470R (through-hole, standing up) ----------
RV = "Resistor_THT", "R_Axial_DIN0204_L3.6mm_D1.6mm_P2.54mm_Vertical"
place(*RV, "R9", "470", 4.2, -9, 90, {"1":"PI_TXD","2":"SM_RX44"})
place(*RV, "R10", "470", 4.2, -15, 90, {"1":"SM_TX43","2":"PI_RXD"})
# ---------- ID EEPROM (DIP-8) with pull-ups ----------
place("Package_DIP", "DIP-8_W7.62mm", "U3", "24C32 (DIP-8)", 0, 0, 0,
      {"1":"GND","2":"GND","3":"GND","4":"GND","5":"ID_SD","6":"ID_SC","7":"WP","8":"+3V3"})
u3 = b.FindFootprintByReference("U3")
ps = [p.GetPosition() for p in u3.Pads()]; cx = sum(p.x for p in ps) / 8; cy = sum(p.y for p in ps) / 8
t = V(8.0, 6.0); u3.Move(pcbnew.VECTOR2I(int(t.x - cx), int(t.y - cy)))
place(*RV, "R6", "3.9k", 7.8, -9, 90, {"1":"+3V3","2":"ID_SD"})
place(*RV, "R7", "3.9k", 7.8, -15, 90, {"1":"+3V3","2":"ID_SC"})
place(*RV, "R8", "10k", 4.2, -21, 90, {"1":"+3V3","2":"WP"})
place("Capacitor_THT", "C_Disc_D3.0mm_W1.6mm_P2.50mm", "C1", "100nF", 15, 3, 90, {"1":"+3V3","2":"GND"})
place("Jumper", "SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "JP1", "EEPROM write", 6.0, -26.6, 0, {"1":"WP","2":"GND"})
# ---------- optional USB lead: pads for a USB-C plug breakout wired into the Super Mini's socket ----------
place("Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical", "J5", "USB lead", 0, 0, 90,
      {"1":"+5V","2":"USB_DN","3":"USB_DP","4":"GND"})
j5 = b.FindFootprintByReference("J5"); ps = [p.GetPosition() for p in j5.Pads()]
cx = sum(p.x for p in ps) / 4; cy = sum(p.y for p in ps) / 4; t = V(-10.0, 12.0); j5.Move(pcbnew.VECTOR2I(int(t.x - cx), int(t.y - cy)))
# DETECT tied to ground with a wire link
place("Resistor_THT", "R_Axial_DIN0204_L3.6mm_D1.6mm_P5.08mm_Horizontal", "R11", "0R link", 13, 13.5, 0, {"1":"DETECT","2":"GND"})

# ---------- keep tracks and vias 0.5 mm off every board edge ----------
CU2 = pcbnew.LSET(); CU2.AddLayer(pcbnew.F_Cu); CU2.AddLayer(pcbnew.B_Cu)
def keepout(x0, y0, x1, y1):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
    z.SetDoNotAllowCopperPour(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    z.SetLayerSet(CU2); o = z.Outline(); o.NewOutline()
    for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]: o.Append(V(x, y))
    b.Add(z)
E = 0.55
keepout(-hw, BACK, hw, BACK + E); keepout(hw - E, BACK, hw, FRONT); keepout(-hw, BACK, -hw + E, FRONT)
keepout(tw, FRONT - E, hw, FRONT); keepout(-hw, FRONT - E, -tw, FRONT)
keepout(tw - E, FRONT - E, tw, TAB_FRONT); keepout(-tw, FRONT - E, -tw + E, TAB_FRONT)
keepout(-tw, TAB_FRONT - E, tw, TAB_FRONT)

# ---------- silkscreen ----------
def text(s, x, y, size=1.0, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer); t.SetPosition(V(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(size * 0.15)); b.Add(t)
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    return t
text("SUPER MINI CARTRIDGE v0.1", 0, -1.0, 0.9, pcbnew.B_SilkS)
text("1", -17.78, 18.6, 0.8); text("29", 17.78, 18.6, 0.8)
text("2", -17.78, 18.6, 0.8, pcbnew.B_SilkS); text("30", 17.78, 18.6, 0.8, pcbnew.B_SilkS)
text("USB-C", DX, TOP - 2.2, 0.8)
text("5V D- D+ G", -10, 14.3, 0.8)
text("ANTENNA END", DX, -33.5, 0.8)
for k in range(9):
    text(LBL_L[k], DX - COL - 2.5, PIN1 - k * 2.54, 0.8).SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    text(LBL_R[k], DX + COL + 2.5, PIN1 - k * 2.54, 0.8).SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
for f in b.GetFootprints():
    f.Value().SetVisible(False)
    f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8))); f.Reference().SetTextThickness(MM(0.13))
    if f.GetReference() in ("J1", "J5", "U1", "C1"): f.Reference().SetVisible(False)
pcbnew.SaveBoard(out, b)
print("saved", out, "nets", len(nets))
