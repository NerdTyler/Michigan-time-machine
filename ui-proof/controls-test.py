#!/usr/bin/env python3
"""Deterministic controls math test — Michigan Time Machine.

Frame: x east, z south. Camera rotation.y = yaw + PI (three.js,
order YXZ), so facing F = (sin yaw, cos yaw) in (x, z):
yaw 0 = south, pi/2 = east, pi = north, -pi/2 = west.
Compass bearing (clockwise from north) = 180deg - yaw_deg.
Right-hand vector R = (-cos yaw, sin yaw).
Look-right input must increase bearing (N->E->S->W clockwise from
above); in this parametrization that means yaw decreases, exactly
like Port Huron's player.yaw -= movementX.
"""
import math, pathlib, sys

IDX = pathlib.Path(__file__).resolve().parent.parent / "site" / "index.html"
src = IDX.read_text()
fails = []
def check(cond, msg):
    print(("OK  " if cond else "FAIL"), msg)
    if not cond: fails.append(msg)

def facing(yaw): return (math.sin(yaw), math.cos(yaw))          # (x east, z south)
def right(yaw):  return (-math.cos(yaw), math.sin(yaw))
def bearing(yaw): return (180.0 - math.degrees(yaw)) % 360.0
def compass(yaw):
    dirs = ['N','NE','E','SE','S','SW','W','NW']
    return dirs[round(bearing(yaw) / 45) % 8]
def move(yaw, f, s):  # fixed movement formula shipped in index.html
    return (math.sin(yaw) * f - math.cos(yaw) * s,
            math.cos(yaw) * f + math.sin(yaw) * s)

CASES = [("north", math.pi, (0,-1), (1,0)),
         ("east", math.pi/2, (1,0), (0,1)),
         ("south", 0.0, (0,1), (-1,0)),
         ("west", -math.pi/2, (-1,0), (0,-1))]
for name, yaw, want_f, want_r in CASES:
    f = move(yaw, 1, 0); r = move(yaw, 0, 1)   # W, then D
    check(abs(f[0]-want_f[0]) < 1e-9 and abs(f[1]-want_f[1]) < 1e-9,
          f"facing {name}: W moves {want_f} (got {tuple(round(v,3) for v in f)})")
    check(abs(r[0]-want_r[0]) < 1e-9 and abs(r[1]-want_r[1]) < 1e-9,
          f"facing {name}: D moves to right hand {want_r} (got {tuple(round(v,3) for v in r)})")
    check(compass(yaw) == name[0].upper() if name != "east" else compass(yaw) == "E",
          f"facing {name}: compass reads {compass(yaw)}")
    # look right: yaw decreases -> bearing increases -> clockwise N->E->S->W
    check(abs(((bearing(yaw - 0.1) - bearing(yaw)) % 360) - math.degrees(0.1)) < 1e-9,
          f"facing {name}: look-right (yaw-=) turns clockwise/right")
    # tour facing: yaw = atan2(dx, dz) faces the target
    tx, tz = want_f
    ty = math.atan2(tx, tz); tf = facing(ty)
    check(abs(tf[0]-tx) < 1e-9 and abs(tf[1]-tz) < 1e-9,
          f"tour facing atan2(dx,dz) faces {name} target")

# shipped-code sign checks (the actual bug surface)
check("pos.x+=(Math.sin(yaw)*f-Math.cos(yaw)*s)*sp" in src and
      "pos.z+=(Math.cos(yaw)*f+Math.sin(yaw)*s)*sp" in src,
      "index movement: strafe term is right-hand vector (-cos, +sin)")
check("pos.x+=(Math.sin(yaw)*f+Math.cos(yaw)*s)*sp" not in src,
      "index movement: old inverted strafe term gone")
check("180-yaw*180/Math.PI" in src, "index compass: bearing = 180 - yaw_deg")
for pat, label in [("yaw-=e.movementX", "mouse pointer-lock look-right yaw-="),
                   ("yaw-=(e.clientX-drag[0])", "drag look-right yaw-="),
                   ("yaw-=rx*dt", "gamepad right-stick look-right yaw-="),
                   ("yaw=Math.atan2(lm.x-pos.x,lm.z-pos.z)", "tour facing atan2(dx,dz)")]:
    check(pat in src, f"index {label}")
check("keys.d||keys.arrowright" in src and "joyVec[0]" in src,
      "index D/arrow-right/joystick-x feed strafe s (right after fix)")

print("\nRESULT:", "ALL OK" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
