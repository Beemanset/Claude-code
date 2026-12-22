"""Deck-side slot board (KiCad 7). It is the slot's back plate: the 2x15 card-edge socket sits on its
front face (toward the cartridge), and the Pi ribbon, 5 V input and USB leads plug into its back.
Model axes as in the 3D design: x across the slot, z up (lid side of the cartridge), cartridge enters along +Y.
The board is viewed from its back (component side): kx = 100 - x, ky = 100 - z."""
import sys, pcbnew
FP = "/usr/share/kicad/footprints/"
out = sys.argv[1]
b = pcbnew.BOARD(); MM = pcbnew.FromMM
def V(x, z): return pcbnew.VECTOR2I(MM(100 - x), MM(100 - z))
ds = b.GetDesignSettings(); nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetTrackWidth(MM(0.3)); nc.SetClearance(MM(0.2)); nc.SetViaDiameter(MM(0.6)); nc.SetViaDrill(MM(0.3))
nets = {}
def net(n):
    if n not in nets:
        x = pcbnew.NETINFO_ITEM(b, n); b.Add(x); nets[n] = x
    return nets[n]
def place(lib, name, ref, val, x, z, rot=0, pads=None):
    f = pcbnew.FootprintLoad(FP + lib + ".pretty", name); f.SetReference(ref); f.SetValue(val)
    b.Add(f); f.SetPosition(V(x, z)); f.SetOrientationDegrees(rot)
    for p in f.Pads():
        if pads and p.GetNumber() in pads: p.SetNet(net(pads[p.GetNumber()]))
    return f
def centre(f, x, z):   # move a footprint so its pads' centre lands on (x, z)
    ps = [p.GetPosition() for p in f.Pads()]
    cx = sum(p.x for p in ps) / len(ps); cy = sum(p.y for p in ps) / len(ps)
    t = V(x, z); f.Move(pcbnew.VECTOR2I(int(t.x - cx), int(t.y - cy)))

# ---------- outline: 64 wide, from the slot body's bottom to above the Pi header ----------
X0, X1, Z0, Z1, R = -32, 32, -9.3, 28, 1.5
def seg(a, c):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetWidth(MM(0.1)); b.Add(s)
seg((X0 + R, Z0), (X1 - R, Z0)); seg((X1, Z0 + R), (X1, Z1 - R)); seg((X1 - R, Z1), (X0 + R, Z1)); seg((X0, Z1 - R), (X0, Z0 + R))
for c, st in [((X1 - R, Z0 + R), (X1 - R, Z0)), ((X1 - R, Z1 - R), (X1, Z1 - R)), ((X0 + R, Z1 - R), (X0 + R, Z1)), ((X0 + R, Z0 + R), (X0, Z0 + R))]:
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetCenter(V(*c)); s.SetStart(V(*st)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T), True)
    s.SetWidth(MM(0.1)); b.Add(s)

# ---------- J1: 2x15 card-edge socket, 2.54 pitch, pin rows 5.08 apart, centred on the card plane ----------
CARD_Z, ROW = -2.2, 5.08
SOCK = {1:"GND",3:"+5V_SLOT",5:"PI_3V3",7:"SDA",9:"SCL",11:"ID_SD",13:"ID_SC",15:"DETECT",17:"GND",19:"USB_DP",
        21:"USB_DN",23:"GPIO4",25:"GPIO17",27:"GPIO27",29:"GND",
        2:"+5V_SLOT",4:"GND",6:"MOSI",8:"MISO",10:"SCLK",12:"CE0",14:"CE1",16:"TXD",18:"RXD",20:"GPIO12",
        22:"GPIO13",24:"GPIO18",26:"GPIO19",28:"GPIO20",30:"GPIO21"}
s = pcbnew.FOOTPRINT(b); s.SetReference("J1"); s.SetValue("Card-edge socket 2x15 P2.54"); b.Add(s); s.SetPosition(V(0, CARD_Z))
for n, nm in SOCK.items():
    top = n % 2 == 1; i = (n - 1) // 2 if top else n // 2 - 1
    x = (i - 7) * 2.54; z = CARD_Z + (ROW / 2 if top else -ROW / 2)   # upper row meets the cartridge's top (odd) fingers
    p = pcbnew.PAD(s); p.SetNumber(str(n)); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetShape(pcbnew.PAD_SHAPE_RECT if n == 1 else pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(pcbnew.VECTOR2I(MM(1.5), MM(1.5))); p.SetDrillSize(pcbnew.VECTOR2I(MM(0.9), MM(0.9)))
    p.SetLayerSet(pcbnew.PAD.PTHMask()); s.Add(p)
    t = V(x, z); o = V(0, CARD_Z); p.SetPos0(pcbnew.VECTOR2I(t.x - o.x, t.y - o.y)); p.SetDrawCoord(); p.SetNet(net(nm))
# socket body outline on the back silk/fab (it sits on the other face)
r = pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetLayer(pcbnew.B_Fab); r.SetWidth(MM(0.1))
r.SetStart(V(22.2, CARD_Z + 4.65)); r.SetEnd(V(-22.2, CARD_Z - 4.65)); b.Add(r)

# ---------- J2: 2x20 shrouded IDC header for a 40-way ribbon to the Pi's GPIO (pin n = Pi pin n); turned 180° so pin 1 matches the Pi hung parts-down in the deck case ----------
PI = {1:"PI_3V3",2:"5V_PI",3:"SDA",4:"5V_PI",5:"SCL",6:"GND",7:"GPIO4",8:"TXD",9:"GND",10:"RXD",11:"GPIO17",12:"GPIO18",
      13:"GPIO27",14:"GND",15:"DETECT",17:"PI_3V3",19:"MOSI",20:"GND",21:"MISO",23:"SCLK",24:"CE0",25:"GND",26:"CE1",
      27:"ID_SD",28:"ID_SC",30:"GND",32:"GPIO12",33:"GPIO13",34:"GND",35:"GPIO19",38:"GPIO20",39:"GND",40:"GPIO21"}
h = place("Connector_IDC", "IDC-Header_2x20_P2.54mm_Vertical", "J2", "2x20 IDC (to Pi GPIO)", 0, 0, 270, {str(k): v for k, v in PI.items()})
centre(h, 0, 13)   # v0.4: 2 mm lower so the ribbon plug fits under the HAT with 8 mm spacers

# ---------- power in, fuse, indicator; USB lead from a hub port ----------
place("Connector_JST", "JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical", "J3", "5V IN", 0, 0, 0, {"1":"+5V_IN","2":"GND"})
centre(b.FindFootprintByReference("J3"), -16, 24.5)   # clear of J2's pin-1 mark
place("Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical", "J4", "USB 1x4", 0, 0, 90, {"1":"USB_VBUS","2":"USB_DN","3":"USB_DP","4":"GND"})
centre(b.FindFootprintByReference("J4"), 20, 24.5)
place("Fuse", "Fuse_1206_3216Metric_Pad1.42x1.75mm_HandSolder", "F1", "PTC 1.5A", -20, 6.5, 0, {"1":"+5V_IN","2":"+5V_SLOT"})
place("Capacitor_SMD", "C_1206_3216Metric_Pad1.33x1.80mm_HandSolder", "C1", "47uF", -14, 6.5, 0, {"1":"+5V_SLOT","2":"GND"})
place("Capacitor_SMD", "C_0805_2012Metric_Pad1.18x1.45mm_HandSolder", "C2", "100nF", -9, 6.5, 0, {"1":"+5V_SLOT","2":"GND"})
place("Jumper", "SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "JP1", "5V from Pi", -20, 3.2, 0, {"1":"5V_PI","2":"+5V_IN"})
place("Resistor_SMD", "R_0805_2012Metric_Pad1.20x1.40mm_HandSolder", "R1", "10k", 0, 6.5, 0, {"1":"PI_3V3","2":"DETECT"})
place("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical", "J5", "UPS I2C", 0, 0, 90, {"1":"GND","2":"SDA","3":"SCL"})
centre(b.FindFootprintByReference("J5"), 25, 4.5)   # I2C to the UPS Module 3S expansion header (its I2C level jumper on 3.3V)
place("LED_SMD", "LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder", "D1", "LED", 9.5, 6.5, 0, {"1":"GND","2":"LED_A"})
place("Resistor_SMD", "R_0805_2012Metric_Pad1.20x1.40mm_HandSolder", "R2", "1k", 14, 6.5, 0, {"1":"LED_A","2":"+5V_SLOT"})

# ---------- M2.5 screws into the slot body (where the back cap screws went) ----------
for k, x in enumerate((28.6, -28.6)):
    m = pcbnew.FOOTPRINT(b); m.SetReference(f"H{k+1}"); m.SetValue("M2.5"); b.Add(m); m.SetPosition(V(x, -0.15))
    p = pcbnew.PAD(m); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(pcbnew.VECTOR2I(MM(2.8), MM(2.8))); p.SetDrillSize(pcbnew.VECTOR2I(MM(2.8), MM(2.8)))
    p.SetLayerSet(pcbnew.LSET.AllCuMask()); m.Add(p); p.SetPos0(pcbnew.VECTOR2I(0, 0)); p.SetDrawCoord()
    m.Reference().SetVisible(False)

# ---------- keep tracks 0.5 mm off the edges ----------
CU2 = pcbnew.LSET(); CU2.AddLayer(pcbnew.F_Cu); CU2.AddLayer(pcbnew.B_Cu)
def keepout(x0, z0, x1, z1):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
    z.SetDoNotAllowCopperPour(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetLayerSet(CU2)
    o = z.Outline(); o.NewOutline()
    for x, y in [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]: o.Append(V(x, y))
    b.Add(z)
E = 0.55
keepout(X0, Z0, X1, Z0 + E); keepout(X0, Z1 - E, X1, Z1); keepout(X0, Z0, X0 + E, Z1); keepout(X1 - E, Z0, X1, Z1)

# ---------- silkscreen ----------
def text(s, x, z, size=1.0, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer); t.SetPosition(V(x, z))
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(size * 0.15)); b.Add(t)
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
text("CYBERDECK SLOT v0.4", 0, -7.5, 1.0)
text("TO PI GPIO (pin 1 = 3V3)", 0, 19.6, 0.9)
text("+5V", -24.2, 24.5, 0.8); text("G SDA SCL", 25, 2.35, 0.8); text("V  D-  D+  G", 20, 27, 0.8)
text("SOCKET THIS SIDE", 0, 22.5, 1.0, pcbnew.B_SilkS)
for f in b.GetFootprints():
    f.Value().SetVisible(False)
    f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8))); f.Reference().SetTextThickness(MM(0.13))
    if f.GetReference() in ("J3", "J4"): f.Reference().SetVisible(False)
    if f.GetReference()[:1] in "RC" or f.GetReference() in ("D1", "JP1", "F1", "J1"): f.Reference().SetLayer(pcbnew.F_Fab)
pcbnew.SaveBoard(out, b); print("saved", out, len(nets), "nets")
