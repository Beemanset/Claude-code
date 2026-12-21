"""Builds the ESP32-S3 cartridge board (KiCad 7) from code: outline, parts, nets.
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
TAB_W, TAB_FRONT, CH = 38.9, 30.9, 0.6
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
USED = {"GND","+5V","ID_SD","ID_SC","DETECT","USB_DP","USB_DN","PI_GPIO17_EN","PI_GPIO27_BOOT","PI_TXD","PI_RXD"}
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

# ---------- ESP32-S3-WROOM-1 (antenna toward the back edge) ----------
mod = {"1":"GND","40":"GND","41":"GND","2":"+3V3","3":"EN",
       "4":"IO4","5":"IO5","6":"IO6","7":"IO7","12":"IO8","17":"IO9","18":"IO10","19":"IO11","20":"IO12","21":"IO13",
       "10":"IO17","11":"IO18","13":"USB_DN","14":"USB_DP","27":"IO0","36":"ESP_RXD0","37":"ESP_TXD0","38":"IO2"}
m = place("RF_Module", "ESP32-S3-WROOM-1", "U1", "ESP32-S3-WROOM-1-N16R8", -7, -23.25, 180, mod)
for z in m.Zones():   # keep copper out from under the antenna, but allow the case screw hole
    z.SetDoNotAllowFootprints(False); z.SetDoNotAllowPads(False)
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls)
for p in list(m.Pads()):   # drop the 0.2 mm thermal vias (below cheap-fab minimum); the top pour grounds the pad
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH: m.Remove(p)

# ---------- 2x8 add-on socket, assigned by position: rows from the front, L/R seen from the lid ----------
HDR = [("+5V","+3V3"),("GND","GND"),("IO10","IO11"),("IO12","IO13"),("IO8","IO9"),("IO17","IO18"),("IO4","IO5"),("IO6","IO7")]
HX, HY = 12.0, -19.0
h = place("Connector_PinSocket_2.54mm", "PinSocket_2x08_P2.54mm_Vertical", "J2", "2x8 socket", 0, 0, 0)
# footprint pin1 at origin, pin2 at -2.54 x, rows +y (KiCad). Put pin1 at front-right.
h.SetPosition(V(HX + 1.27, HY + 8.89))
for p in h.Pads():
    px = pcbnew.ToMM(p.GetPosition().x) - 100; py = 100 - pcbnew.ToMM(p.GetPosition().y)
    row = round((HY + 8.89 - py) / 2.54); col = 0 if px < HX else 1
    p.SetNet(net(HDR[row][col]))

# ---------- power: 5 V -> 3.3 V ----------
place("Package_TO_SOT_SMD", "SOT-223-3_TabPin2", "U2", "AMS1117-3.3", 19.5, -1, 90, {"1":"GND","2":"+3V3","3":"+5V"})
place("Capacitor_SMD", "C_0805_2012Metric", "C1", "10uF", 19.5, 5.5, 0, {"1":"+5V","2":"GND"})
place("Capacitor_SMD", "C_0805_2012Metric", "C2", "22uF", 19.5, -7.5, 0, {"1":"+3V3","2":"GND"})
place("Capacitor_SMD", "C_0805_2012Metric", "C7", "10uF", 13, 12, 0, {"1":"+5V","2":"GND"})
# module decoupling, EN reset network
place("Capacitor_SMD", "C_0805_2012Metric", "C3", "10uF", 5.5, -27.5, 90, {"1":"+3V3","2":"GND"})
place("Capacitor_SMD", "C_0603_1608Metric", "C4", "100nF", 5.5, -25, 0, {"1":"+3V3","2":"GND"})
place("Resistor_SMD", "R_0603_1608Metric", "R1", "10k", 5.5, -22.5, 0, {"1":"+3V3","2":"EN"})
place("Capacitor_SMD", "C_0603_1608Metric", "C5", "1uF", 5.5, -20.5, 0, {"1":"EN","2":"GND"})
place("Resistor_SMD", "R_0603_1608Metric", "R2", "1k", 5.5, -18.5, 0, {"1":"EN","2":"PI_GPIO17_EN"})
# BOOT (IO0) network
place("Resistor_SMD", "R_0603_1608Metric", "R3", "10k", -20.5, -13, 0, {"1":"+3V3","2":"IO0"})
place("Resistor_SMD", "R_0603_1608Metric", "R4", "1k", -20.5, -10.5, 0, {"1":"IO0","2":"PI_GPIO27_BOOT"})
# buttons and LED under the lid's pinholes
place("Button_Switch_SMD", "SW_SPST_PTS810", "SW1", "BOOT", -16, -5, 90, {"1":"IO0","2":"GND"})
place("Button_Switch_SMD", "SW_SPST_PTS810", "SW2", "RESET", -10, -5, 90, {"1":"EN","2":"GND"})
place("LED_SMD", "LED_0603_1608Metric", "D1", "LED", -4, -5, 90, {"1":"GND","2":"LED_A"})
place("Resistor_SMD", "R_0603_1608Metric", "R5", "1k", -4, -1.5, 90, {"1":"LED_A","2":"IO2"})
# UART: Pi TXD -> ESP RXD0, ESP TXD0 -> Pi RXD (470R series each, protects both sides)
place("Resistor_SMD", "R_0603_1608Metric", "R9", "470", -20.5, -20, 0, {"1":"PI_TXD","2":"ESP_RXD0"})
place("Resistor_SMD", "R_0603_1608Metric", "R10", "470", -20.5, -22.5, 0, {"1":"ESP_TXD0","2":"PI_RXD"})
# USB ESD
place("Package_TO_SOT_SMD", "SOT-23-6", "U4", "USBLC6-2SC6", 6, 3, 0,
      {"1":"USB_DP","6":"USB_DP","3":"USB_DN","4":"USB_DN","2":"GND","5":"+5V"})
# ID EEPROM (HAT-style), 0x50
place("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", "U3", "24C32", -12, 8, 0,
      {"1":"GND","2":"GND","3":"GND","4":"GND","5":"ID_SD","6":"ID_SC","7":"WP","8":"+3V3"})
place("Capacitor_SMD", "C_0603_1608Metric", "C6", "100nF", -12, 13, 0, {"1":"+3V3","2":"GND"})
place("Resistor_SMD", "R_0603_1608Metric", "R6", "3.9k", -19, 5, 0, {"1":"+3V3","2":"ID_SD"})
place("Resistor_SMD", "R_0603_1608Metric", "R7", "3.9k", -19, 8, 0, {"1":"+3V3","2":"ID_SC"})
place("Resistor_SMD", "R_0603_1608Metric", "R8", "10k", -5, 8, 0, {"1":"+3V3","2":"WP"})
place("Jumper", "SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "JP1", "EEPROM write", -5, 11.5, 0, {"1":"WP","2":"GND"})
# DETECT tied to ground on the cartridge: the deck pulls it up and sees a cartridge
place("Resistor_SMD", "R_0603_1608Metric", "R11", "0R", 9, 14, 0, {"1":"DETECT","2":"GND"})

CU2 = pcbnew.LSET(); CU2.AddLayer(pcbnew.F_Cu); CU2.AddLayer(pcbnew.B_Cu)
# ---------- keep tracks and vias 0.5 mm off every board edge ----------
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
text("CYBERDECK ESP32-S3 CARTRIDGE v0.1", 0, 2, 1.0, pcbnew.B_SilkS)
text("1", -17.78, 18.6, 0.8); text("29", 17.78, 18.6, 0.8)
text("2", -17.78, 18.6, 0.8, pcbnew.B_SilkS); text("30", 17.78, 18.6, 0.8, pcbnew.B_SilkS)
text("ANTENNA - KEEP CLEAR", -7, -33.5, 0.8, pcbnew.B_SilkS)

for f in b.GetFootprints():
    f.Value().SetVisible(False)
    if f.GetReference()[:1] in "RC" or f.GetReference() in ("D1", "JP1"):   # small parts: label on the fab drawing only
        f.Reference().SetLayer(pcbnew.F_Fab)
    f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8))); f.Reference().SetTextThickness(MM(0.13))
pcbnew.SaveBoard(out, b)
print("saved", out, "nets", len(nets))
