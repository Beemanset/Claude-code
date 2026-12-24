"""Give the power nets their own wider track class in a Specctra .dsn before autorouting."""
import re, sys
path, width = sys.argv[1], sys.argv[2]; power = sys.argv[3:]
s = open(path).read()
m = re.search(r'\(class kicad_default ""(.*?)\(circuit', s, re.S)
names = m.group(1).split()
rest = [n for n in names if n not in power]
new = ('(class kicad_default "" ' + " ".join(rest) + "\n      (circuit")
s = s[:m.start()] + new + s[m.end():]
cls = ('(class power ' + " ".join(power) + '\n      (circuit\n        (use_via Via[0-1]_600:300_um)\n      )\n'
       '      (rule\n        (width ' + width + ')\n        (clearance 200.1)\n      )\n    )\n    (class kicad_default')
s = s.replace('(class kicad_default', cls, 1)
open(path, 'w').write(s); print("power class:", power)
