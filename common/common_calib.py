"""Parameters of the parts shared by both variants (motor, gears, plate, cap, carrier).
Units (SI): lengths in mm, angles in degrees.  Counts and the gear module are dimensionless / mm.
z = 0 is the motor face."""
import math

# Which parts are 3D printed.  A part with printable = False is a bought / machined part at exact size,
# so all its compensation is 0 (e.g. set planet to False for a metal planet gear).
PRINT_PARTS = [  # bottom to top of the assembly
    {"part_name": "motor", "printable": False},          # Motor NEMA17 42x40
    {"part_name": "plate", "printable": True},           # Táº¥m Ä‘áº¿ motor
    {"part_name": "plate_washer", "printable": True},    # vong dem tam de (chi dung cho tang xep chong)
    {"part_name": "nut_m3", "printable": False},         # Äai á»‘c M3 (Ä‘Ã¡y táº¥m Ä‘áº¿)
    {"part_name": "ring", "printable": True},            # VÃ nh rÄƒng Ring 56T
    {"part_name": "ring_key", "printable": True},        # chot chong xoay ring
    {"part_name": "sun", "printable": True},             # BÃ¡nh rÄƒng Sun 16T
    {"part_name": "shaft_key", "printable": True},       # chot mat vat cho motor truc vat (tuy chon)
    {"part_name": "planet", "printable": True},          # BÃ¡nh rÄƒng Planet 20T
    {"part_name": "planet_bushing", "printable": True}, # á»ng lÃ³t Ä‘á»“ng planet 8x6x10 (oilite)
    {"part_name": "pin_6", "printable": True},          # Chá»‘t thÃ©p Ã˜6x15 (oilite)
    {"part_name": "bearing_693", "printable": False},    # VÃ²ng bi 693 (3x8x4) (bearing)
    {"part_name": "spacer", "printable": True},          # á»ng cÃ¡ch giá»¯a 2 bi 693 (bearing)
    {"part_name": "pin_3", "printable": True},          # Chá»‘t thÃ©p Ã˜3x15 (bearing)
    {"part_name": "pin_sleeve", "printable": True},      # á»ng lÃ³t chá»‘t 3/6x4.5 (bearing)
    {"part_name": "carrier", "printable": True},         # Carrier (giÃ¡ hÃ nh tinh)
    {"part_name": "cap", "printable": True},             # Náº¯p
    {"part_name": "washer", "printable": True},          # VÃ²ng Ä‘á»‡m náº¯p
    {"part_name": "bushing_40", "printable": True},     # á»ng lÃ³t Ä‘á»“ng 40x44x12 (oilite)
    {"part_name": "sleeve", "printable": True},          # á»ng lÃ³t nhá»±a 60/44x12 (oilite)
    {"part_name": "bearing_6908", "printable": False},   # VÃ²ng bi 6908 (40x60x12) (bearing)
    {"part_name": "screw_m3", "printable": False},       # VÃ­t M3x32 giá»¯ náº¯p
]


# ---------- Fits and compensation ----------
# Nominal sizes below are exact standard numbers.  Every allowance that keeps FDM parts from binding lives
# in this one group:  actual size = nominal + *_COMP  (negative = interference / tight, 0 = nominal fit).
M3_D = 3.0                          # M3 screw nominal diameter
# Printer model (Sparkx i7, 0.4 mm nozzle, 0.2 mm layer, default profile, PLA) - see README.md.
# Typical behaviour: holes print 0.10-0.15 mm SMALLER, outer walls 0.00-0.10 mm LARGER, Z follows the layer height.
SELF_TAP_D = 2.8                    # drill size of the self-tapping hole in the plate wall (nominal, no compensation)
SUN_TAP_D = 2.6                     # drill size for the sun grub screws (nominal, no compensation)



def _comp(part_name, value):
    for d in PRINT_PARTS:
        if d["part_name"] == part_name:
            return value if d["printable"] else 0.0
    raise KeyError(part_name)

# Slicer-style compensation: HOLE_COMP is added to every hole diameter, CONTOUR_COMP to every outer diameter.
# Nominal sizes are the real mating sizes (shaft 5, bearing 60, ring 65...), so for a static fit the gap is
# (hole part HOLE_COMP) - (contour part CONTOUR_COMP).  Each part takes the global default unless overridden.
HOLE_COMP = 0.15                    # default hole compensation (static gap goes on the inner face of the OUTER part)
CLEARANCE_TOOTH_WIDTH = HOLE_COMP / 4     # each tooth flank is thinned by this much (backlash = 4 x per mesh = HOLE_COMP)
CLEARANCE_TOOTH_HEIGHT = HOLE_COMP / 4    # every tooth tip is shortened by this much (tip-to-root gap grows)
CONTOUR_COMP = 0.0                  # default contour compensation
# Bought parts are exact (compensation 0) unless marked printable; then they follow the same global defaults.
PLATE_HOLE_COMP = _comp("plate", HOLE_COMP)         # plate ring seat (vs ring OD 65)
RING_CONTOUR_COMP = _comp("ring", CONTOUR_COMP)      # ring outer diameter (vs plate / cap bore)
SUN_HOLE_COMP = _comp("sun", HOLE_COMP + 0.1)           # sun bore vs motor shaft
PLANET_HOLE_COMP = _comp("planet", HOLE_COMP)             # planet bore vs bushing / 693 OD (override: light press fit)
PLANET_BUSHING_CONTOUR_COMP = _comp("planet_bushing", CONTOUR_COMP)  # oilite variant: bushing 8x6x10 OD
PLANET_BUSHING_HOLE_COMP = _comp("planet_bushing", 3*HOLE_COMP)        # ... and bore
PIN_6_CONTOUR_COMP = _comp("pin_6", CONTOUR_COMP)                # oilite variant: pin 6 diameter
BEARING_693_CONTOUR_COMP = _comp("bearing_693", CONTOUR_COMP)    # bearing variant: 693 OD
BEARING_693_HOLE_COMP = _comp("bearing_693", HOLE_COMP)          # ... and bore
SPACER_CONTOUR_COMP = _comp("spacer", CONTOUR_COMP) # bearing variant: spacer OD between the 693 inner rings
SPACER_HOLE_COMP = _comp("spacer", HOLE_COMP)       # bearing variant: spacer bore vs 3 mm pin
PIN_3_CONTOUR_COMP = _comp("pin_3", CONTOUR_COMP)                # bearing variant: pin 3 diameter
PIN_SLEEVE_CONTOUR_COMP = _comp("pin_sleeve", CONTOUR_COMP)      # bearing variant: pin sleeve OD vs carrier pin hole (override)
PIN_SLEEVE_HOLE_COMP = _comp("pin_sleeve", HOLE_COMP)          # bearing variant: pin sleeve bore vs 3 mm pin (override: small hole)
CARRIER_CONTOUR_COMP = _comp("carrier", CONTOUR_COMP)        # carrier output shaft vs bore of the 6908 / bushing (override: slides in)
CARRIER_HOLE_COMP = _comp("carrier", HOLE_COMP)            # carrier pin hole vs pin 6 / pin sleeve (override: press fit after shrink)
CAP_HOLE_COMP = _comp("cap", HOLE_COMP)           # cap bore (vs ring OD 65 and washer OD 65)
WASHER_HOLE_COMP = _comp("washer", HOLE_COMP)        # washer bearing seat (vs 6908 OD)
WASHER_CONTOUR_COMP = _comp("washer", CONTOUR_COMP)  # washer OD (vs cap bore)
BUSHING_40_CONTOUR_COMP = _comp("bushing_40", CONTOUR_COMP)      # oilite variant: bushing 40x44x12 OD
BUSHING_40_HOLE_COMP = _comp("bushing_40", 3 * HOLE_COMP + 0.1)        # ... and bore
SLEEVE_CONTOUR_COMP = _comp("sleeve", CONTOUR_COMP)  # oilite variant: printed sleeve OD (vs washer seat)
SLEEVE_HOLE_COMP = _comp("sleeve", HOLE_COMP)        # oilite variant: printed sleeve bore vs bronze bushing OD 44
BEARING_6908_CONTOUR_COMP = _comp("bearing_6908", CONTOUR_COMP)  # bearing variant: 6908 OD
BEARING_6908_HOLE_COMP = _comp("bearing_6908", HOLE_COMP)        # ... and bore
# ---------- Intentional clearances (design gaps / backlash, not printer compensation) ----------

CLEARANCE_SUN_Z = 0.4                   # gap between the sun hub and the motor pilot top (hub must not rub)
CLEARANCE_CAVITY_D = 1.0                # cap carrier cavity minus carrier disc diameter
CLEARANCE_CAVITY_TOP_Z = 0.6            # cavity roof above the carrier disc top
CLEARANCE_CARRIER_GAP_Z = 0.6           # carrier disc above the gear tops
CLEARANCE_BOSS_BELOW_PLANET = 0.0       # plate boss top below the planet bottom (0 = boss 2 mm above the floor, touches the planet; raise to open a gap)
# ---------- Motor ----------
STEPPER_SIZE_MM = 42
STEPPER_SHAFT_D = 5                    # motor shaft, round
STEPPER_SHAFT_LENGTH = 15              # mm, from top motor surface to top of shaft
MOTOR_PILOT_D, MOTOR_PILOT_H = 22, 2   # motor locating boss
MOTOR_HOLE_PITCH = 31                  # NEMA17 hole grid
NEMA23_HOLE_PITCH = 47.14              # NEMA23 flange hole grid (4 extra M3 holes in the plate)

# ---------- Gears ----------
GEAR_MODULE = 1
SUN_GEAR_NUM = 16
SUN_GEAR_IN_DIA_MM = STEPPER_SHAFT_D + SUN_HOLE_COMP
SUN_GEAR_HUB_DIA_MM = 12
SUN_GEAR_HEIGHT_MM = 10
SUN_SET_SCREW_TAP_D = SUN_TAP_D                      # M3 tap drill, radial grub screws
SUN_SET_SCREW_ANGLES = (45, 135)               # deg from +x, 2 holes (same as OUT_SCREW_ANGLES)
PLANET_GEAR_NUM = 20
PLANET_BORE_NOM = 8                    # = OD of the planet bushing / 693 bearing
PLANET_GEAR_IN_DIA_MM = PLANET_BORE_NOM + PLANET_HOLE_COMP
PLANET_GEAR_HEIGHT_MM = 10
RING_GEAR_NUM = 56
RING_GEAR_OUT_DIA_MM = 65              # nominal ring OD (mating size)
RING_OD = RING_GEAR_OUT_DIA_MM + RING_CONTOUR_COMP   # printed ring OD
RECESS_D = RING_GEAR_OUT_DIA_MM + PLATE_HOLE_COMP   # recess in the plate that holds the ring
CAP_RECESS_D = RING_GEAR_OUT_DIA_MM + CAP_HOLE_COMP   # plain bore through the cap (ring + washer)
RING_GEAR_HEIGHT_MM = 12
RING_KEY_W, RING_KEY_D = 4.0, 1.5      # anti-rotation groove along the ring OD (full height): width, radial depth
RING_KEY_CR = RING_GEAR_OUT_DIA_MM / 2 - RING_KEY_D + RING_KEY_W / 2   # groove centre radius (round groove, dia RING_KEY_W)
RING_KEY_ANGLE = 90                    # deg from +x, same angle on the ring groove and the plate key
RING_HOLE_COMP = _comp("ring", HOLE_COMP)
RING_KEY_GROOVE_D = RING_KEY_W + RING_HOLE_COMP     # groove in the ring for the loose pin
RING_PIN_D = RING_KEY_W + _comp("ring_key", CONTOUR_COMP)   # loose anti-rotation pin
# 1x1 groove in the sun bore, the carrier centre bore and the 4 carrier top holes (same direction)
BORE_KEY_W, BORE_KEY_D, BORE_KEY_ANGLE = 1.0, 1.0, 45
SHAFT_FLAT_SIZE = 4.5                   # D shaft: flat face to the opposite side (5 mm shaft)
SHAFT_KEY_FLAT_X = SHAFT_FLAT_SIZE - STEPPER_SHAFT_D / 2 + _comp("shaft_key", HOLE_COMP) / 2   # key flat face from the axis
SHAFT_KEY_R = STEPPER_SHAFT_D / 2 + _comp("shaft_key", CONTOUR_COMP) / 2
SHAFT_KEY_RIB_W = BORE_KEY_W + _comp("shaft_key", CONTOUR_COMP)   # rib that sits in the bore groove
SHAFT_KEY_L = 8                         # = carrier centre bore depth
RING_WALL_MM = 5                       # from ring outer surface to motor plate outer surface

# ---------- Motor plate ----------
PLATE_BORE_BASE_D = 40   # = OUT_SHAFT_NOM_D (carrier shaft), R20
PLATE_BORE_D = PLATE_BORE_BASE_D + PLATE_HOLE_COMP*2   # through bore in the motor plate
PLATE_FLOOR_T = 6                      # floor under the ring gear
PLATE_BOSS_D = 53.5                    # raised boss inside the ring (carries the 4 motor holes)
PLATE_BOSS_TOP_Z = PLATE_FLOOR_T + RING_GEAR_HEIGHT_MM - PLANET_GEAR_HEIGHT_MM - CLEARANCE_BOSS_BELOW_PLANET   # 8 (boss 2 mm over the floor)
PLATE_KEY_GROOVE_D = RING_KEY_W + PLATE_HOLE_COMP   # groove in the plate wall for the loose pin
PLATE_WALL_TOP_Z = PLATE_FLOOR_T + 6   # top of the ring wall: 6 mm ring seat (ring protrudes into the cap)
PLATE_KEY_H = PLATE_WALL_TOP_Z - PLATE_FLOOR_T   # pin / groove height: the whole ring seat
MOTOR_CSK_D, MOTOR_CSK_H = 5.6 + PLATE_HOLE_COMP, 3.1   # max screw head 5.6 x 3.1
MOTOR_THR_D = M3_D + PLATE_HOLE_COMP
MOTOR_SCREW_L = 8                        # M3x8 plate -> motor (holes in the motor are 4.5 deep)
NEMA23_CSK_Z = PLATE_FLOOR_T - MOTOR_CSK_H   # NEMA23 screw head seat: head fully below the ring seat floor (pocket is open up to the wall top)

# ---------- Plate washer (stacked stages only): narrows the plate bore under the planets ----------
# A disc with 4 ears; the ears sit on 4 ledges in the plate bore.  The ears are away from the motor screw holes.
PLATE_WASHER_Z0 = 2.8                   # underside (the carrier shaft of the stage below ends at z 2.5)
PLATE_WASHER_H = PLATE_BOSS_TOP_Z - PLATE_WASHER_Z0   # top flush with the boss top
PLATE_WASHER_OD = PLATE_BORE_BASE_D + _comp("plate_washer", CONTOUR_COMP)
PLATE_WASHER_BORE_D = 14 + _comp("plate_washer", HOLE_COMP)
PLATE_WASHER_TAB_NOM_R, PLATE_WASHER_TAB_NOM_W = 21.2, 10.0   # washer OD to notch end = 2.0 at the ear side
PLATE_WASHER_TAB_R = PLATE_WASHER_TAB_NOM_R + _comp("plate_washer", CONTOUR_COMP) / 2
PLATE_WASHER_TAB_W = PLATE_WASHER_TAB_NOM_W + _comp("plate_washer", CONTOUR_COMP)
PLATE_WASHER_SEAT_R = PLATE_WASHER_TAB_NOM_R + PLATE_HOLE_COMP        # notch in the plate: end radius
PLATE_WASHER_SEAT_W = PLATE_WASHER_TAB_NOM_W + 2 * PLATE_HOLE_COMP    # ... and width
PLATE_WASHER_ANGLES = (0, 90, 180, 270)

# ---------- Cap screws ----------
CAP_SCREW_PCD = 76                     # 4 screws joining cap and plate, on lugs outside the ring wall
LUG_D = 10                            # diameter of each screw lug (round boss on plate and cap)
CAP_SCREW_N = 4
LUG_KEY_ANGLES = (0, 180)             # the 2 lugs (plate/cap) that carry the anti-slide key
LUG_KEY_DEPTH = 2.75                  # key depth, measured from the lug rim inward to its flat (blocking) face
LUG_KEY_H = 0.65                       # key height (protrudes below the cap into the plate pocket)


def _arc_end(start, end):
    return start + (end - start) % (2 * math.pi)


def lug_key_profile(ang_deg, grow=0.0):
    """Anti-slide key of the lug at ang_deg: the lug disc cut by a chord on its tangential (+t, counter-clockwise) side
    and trimmed by the body circle.  Its round face IS the lug rim (flush with the outline, no overhang), its flat
    face (the chord) blocks rotation one way only.  grow > 0 enlarges it for the plate pocket (clearance).
    Closed profile = lug arc (p_out -> J), body arc (p_in -> J), chord (p_in -> p_out); angles in rad, CCW."""
    a = math.radians(ang_deg)
    sr = CAP_SCREW_PCD / 2
    rl = LUG_D / 2 + grow                      # lug radius
    d = LUG_D / 2 - LUG_KEY_DEPTH - grow       # chord offset from the lug centre along +t
    rb = CAP_R - grow                          # body circle radius (cap / plate outer radius)
    cx, cy = sr * math.cos(a), sr * math.sin(a)
    ur, ut = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    w = math.sqrt(rl ** 2 - d ** 2)
    s_in = math.sqrt(rb ** 2 - d ** 2) - sr
    p_out = (cx + w * ur[0] + d * ut[0], cy + w * ur[1] + d * ut[1])
    p_in = (cx + s_in * ur[0] + d * ut[0], cy + s_in * ur[1] + d * ut[1])
    th = math.acos((rb ** 2 + sr ** 2 - rl ** 2) / (2 * rb * sr))   # lug circle meets body circle at angle a + th
    jx, jy = rb * math.cos(a + th), rb * math.sin(a + th)
    la0 = a + math.atan2(d, w)
    la1 = _arc_end(la0, math.atan2(jy - cy, jx - cx))
    ba0 = a + math.asin(d / rb)
    ba1 = _arc_end(ba0, a + th)
    return dict(lug_c=(cx, cy), lug_r=rl, lug_arc=(la0, la1), body_r=rb, body_arc=(ba0, ba1), p_out=p_out, p_in=p_in)
CAP_SCREW_L = 35                       # M3x35: head in the cap counterbore, tip reaches the nut at the plate bottom
NUT_M3_AF, NUT_M3_H = 5.5, 2.4         # M3 hex nut: across flats, thickness
CAP_SCREW_TAP_D = SELF_TAP_D                  # self-tapping hole in the plate wall
CAP_SCREW_TAP_DEPTH = 8
CAP_SCREW_CLEAR_D = M3_D + CAP_HOLE_COMP                # clearance hole in the cap
NUT_POCKET_AF = NUT_M3_AF + PLATE_HOLE_COMP         # hex pocket under each plate lug (across flats)
NUT_POCKET_H = NUT_M3_H + PLATE_HOLE_COMP
NUT_AF = NUT_M3_AF + _comp("nut_m3", CONTOUR_COMP)      # the nut itself (bought: exact unless marked printable)
NUT_AC = NUT_AF * 2 / 3 ** 0.5                            # across corners
NUT_BORE_D = M3_D + _comp("nut_m3", HOLE_COMP)
CAP_SCREW_HEAD_D, CAP_SCREW_HEAD_H = 5.0 + CAP_HOLE_COMP, 3.1

# ---------- Stack-up ----------
GEAR_TOP_Z = PLATE_FLOOR_T + RING_GEAR_HEIGHT_MM    # ring / sun / planet tops
PLANET_Z0 = GEAR_TOP_Z - PLANET_GEAR_HEIGHT_MM
SUN_HUB_Z0 = MOTOR_PILOT_H + CLEARANCE_SUN_Z
SUN_GEAR_HUB_HEIGHT_MM = PLANET_Z0 - SUN_HUB_Z0   # hub fills the space under the gear
SUN_SET_SCREW_Z = SUN_GEAR_HUB_HEIGHT_MM / 2   # grub screw centre height above the hub face
SUN_GEAR_TOTAL_HEIGHT_MM = SUN_GEAR_HEIGHT_MM + SUN_GEAR_HUB_HEIGHT_MM
CARRIER_GAP = CLEARANCE_CARRIER_GAP_Z
CARRIER_DISC_D, CARRIER_DISC_T = 56, 5
CARRIER_Z0 = GEAR_TOP_Z + CARRIER_GAP
CARRIER_DISC_TOP_Z = CARRIER_Z0 + CARRIER_DISC_T

# ---------- Output (bearing or bushing + sleeve sit in the same cap seat) ----------
OUT_SHAFT_NOM_D = 40                   # bore of the bearing / bushing on the output shaft
OUT_SEAT_D = 60                        # nominal OD of the 6908
OUT_BEARING_H = 12                     # 6908 height
OUT_SEAT_H = OUT_BEARING_H   # seat height in the cap (= 12 = bronze bushing height)
SHAFT_CLEAR = -CARRIER_CONTOUR_COMP
OUT_SHAFT_D = OUT_SHAFT_NOM_D + CARRIER_CONTOUR_COMP
CAP_CAVITY_D = CARRIER_DISC_D + CLEARANCE_CAVITY_D   # carrier disc cavity
CAP_CAVITY_TOP_Z = CARRIER_DISC_TOP_Z + CLEARANCE_CAVITY_TOP_Z
CAP_BORE_D = OUT_SEAT_D + WASHER_HOLE_COMP
# anti-rotation chain: cap groove <- washer key, washer groove <- sleeve key, sleeve groove <- bushing key (same angle)
STACK_KEY_W, STACK_KEY_D, STACK_KEY_ANGLE = 1.0, 1.0, 45
CAP_LIP_T = 1.5                        # lip thickness (top of the cap, holds the bearing down)
OUT_Z0 = CAP_CAVITY_TOP_Z   # bottom of the bearing / bushing / sleeve (on the washer floor)
BEARING_TOP_Z = OUT_Z0 + OUT_SEAT_H   # top of the 6908 / bushing seat
CAP_TOP_EXTRA = 1.7                    # cap top above the bearing top (the lip sits in this)
OUT_TOP_Z = BEARING_TOP_Z + CAP_TOP_EXTRA   # cap top
CARRIER_SHAFT_EXTRA = 2.5              # carrier output shaft above the cap top
CARRIER_TOP_Z = OUT_TOP_Z + CARRIER_SHAFT_EXTRA
SHAFT_HOLE_D, SHAFT_HOLE_PCD, SHAFT_HOLE_DEPTH, SHAFT_HOLE_N = 6, 22, 8, 4
# centre bore of the carrier output shaft for the 5 mm driven shaft, plus 2 radial M3 x 10 screws to clamp it
OUT_BORE_NOM_D = 5
CARRIER_BORE_HOLE_COMP = _comp("carrier", HOLE_COMP + 0.1)   # centre bore, same allowance as the sun bore
OUT_BORE_D = OUT_BORE_NOM_D + CARRIER_BORE_HOLE_COMP
OUT_BORE_DEPTH = 8
OUT_SCREW_ANGLES = (45, 135)
OUT_SCREW_Z = 5                        # screw axis below the carrier top
OUT_SCREW_L = 10                       # M3 x 10: threaded hole from the 5 mm bore outwards
OUT_SCREW_HEAD_D = 5                   # head pocket (counterbore) reaches the shaft surface
OUT_SCREW_TAP_D = SUN_SET_SCREW_TAP_D
OUT_SCREW_CB_R0 = OUT_BORE_NOM_D / 2 + OUT_SCREW_L   # counterbore starts here (radius) and runs out to the surface

# ---------- Carrier pins (common carrier, hole sized for the 6 mm pin / pin sleeve) ----------
PIN_PCD_R = 18                         # = centre distance
CARRIER_PIN_D = 6
PIN_PRESS = -CARRIER_HOLE_COMP
CARRIER_PIN_HOLE = CARRIER_PIN_D + CARRIER_HOLE_COMP
PIN_HOLE_DEPTH = 4.4
PIN_END_BACKOFF = 0.0                   # pin / sleeve end stops this far below the blind end of the carrier hole
PIN_INSERT_DEPTH = PIN_HOLE_DEPTH - PIN_END_BACKOFF   # length of pin / sleeve inside the carrier
PIN_END_Z = CARRIER_Z0 + PIN_INSERT_DEPTH
PIN_L = PIN_END_Z - PLANET_Z0

# ---------- Derived (used by the drawings) ----------
P = {
    "m": GEAR_MODULE, "pa": 20.0, "zs": SUN_GEAR_NUM, "zp": PLANET_GEAR_NUM, "zr": RING_GEAR_NUM, "n_planets": 3,
    "gear_w": PLANET_GEAR_HEIGHT_MM, "sun_len": SUN_GEAR_TOTAL_HEIGHT_MM,
    "od": RING_GEAR_OUT_DIA_MM + 2 * RING_WALL_MM, "plate_t": 5.0, "house_h": 26.0,
    "bolt_pcd": 58.0, "nema_hole": 31.0,
}
m, zs, zp, zr = P["m"], P["zs"], P["zp"], P["zr"]
a = m * (zs + zp) / 2  # center distance = 18
assert zs + 2 * zp == zr and (zs + zr) % P["n_planets"] == 0
SUN_HUB_R = SUN_GEAR_HUB_DIA_MM / 2

R = P["od"] / 2
hp = P["nema_hole"] / 2
bp = P["bolt_pcd"] / 2
ins = 4.2  # M3 heat-set insert hole


# ---------- 1. Motor plate ----------
PLATE_R = P["od"] / 2
RING_SEAT_R = RECESS_D / 2
BOSS_R = PLATE_BOSS_D / 2
BORE_R = PLATE_BORE_D / 2
FL, BT, WT = PLATE_FLOOR_T, PLATE_BOSS_TOP_Z, PLATE_WALL_TOP_Z
CSK_D, CSK_H, THR_D = MOTOR_CSK_D, MOTOR_CSK_H, MOTOR_THR_D
CSK_Z = BT - CSK_H
SCR_R = CAP_SCREW_PCD / 2
SECTION_R = SCR_R + LUG_D / 2             # half width of a section cut through a screw lug
SCR_Z = 0                             # plate lug holes go all the way through (stackable)
hp = MOTOR_HOLE_PITCH / 2
PLATE_H = WT



# ---------- 6. Housing cap (common) ----------
CAP_R = P["od"] / 2
CAP_Z0 = PLATE_WALL_TOP_Z
# cap key: rib in the cap bore that fills the ring groove over the 6 mm of ring inside the cap; the gap goes on the outer part (cap)
CAP_T = OUT_TOP_Z - CAP_Z0
RECESS_R = RECESS_D / 2
CAP_RECESS_R = CAP_RECESS_D / 2
CAV_R = CAP_CAVITY_D / 2
BORE_CAP_R = CAP_BORE_D / 2
HEAD_Z = OUT_TOP_Z - CAP_SCREW_HEAD_H
SHAFT_R = OUT_SHAFT_D / 2
# cap: plain bore (RECESS_D) all the way through; the washer carries the ring stop, carrier cavity and bearing seat
LIP_R = BORE_R                       # lip hole = plate bore radius, so the carrier shaft passes
CAP_LIP_W = CAP_RECESS_R - LIP_R
CAP_HALF = [(SECTION_R, CAP_Z0), (SECTION_R, OUT_TOP_Z), (LIP_R, OUT_TOP_Z), (LIP_R, OUT_TOP_Z - CAP_LIP_T), (CAP_RECESS_R, OUT_TOP_Z - CAP_LIP_T), (CAP_RECESS_R, CAP_Z0)]
WASHER_OD = RING_GEAR_OUT_DIA_MM + WASHER_CONTOUR_COMP   # nominal 65; the cap bore carries the gap
WASHER_R = WASHER_OD / 2
WASHER_Z0 = GEAR_TOP_Z                      # sits on top of the ring
WASHER_H = BEARING_TOP_Z - WASHER_Z0
WASHER_HALF = [(BORE_CAP_R, BEARING_TOP_Z), (BORE_CAP_R, CAP_CAVITY_TOP_Z),
               (CAV_R, CAP_CAVITY_TOP_Z), (CAV_R, GEAR_TOP_Z), (WASHER_R, GEAR_TOP_Z), (WASHER_R, BEARING_TOP_Z)]
SCREW_XY = [(SCR_R * math.cos(math.radians(90 * k)), SCR_R * math.sin(math.radians(90 * k))) for k in range(CAP_SCREW_N)]
SCREW_XY = [(round(x, 6), round(y, 6)) for x, y in SCREW_XY]



pin_ang = [90, 210, 330]
HOLE_XY = [(SHAFT_HOLE_PCD / 2 * math.cos(math.radians(90 * k)), SHAFT_HOLE_PCD / 2 * math.sin(math.radians(90 * k)))
           for k in range(SHAFT_HOLE_N)]
HOLE_XY = [(round(x, 6), round(y, 6)) for x, y in HOLE_XY]

# ---------- 0. Assembly (oilite variant) ----------
PL_X = a * math.cos(math.radians(30))
PLATE_HALF = [(BORE_R, 0), (SECTION_R, 0), (SECTION_R, WT), (RECESS_R, WT), (RECESS_R, FL), (BOSS_R, FL),
              (BOSS_R, BT), (BORE_R, BT)]
RING_OUT_R = RING_OD / 2
RING_HALF = [(m * (zr - 2) / 2, FL), (RING_OUT_R, FL), (RING_OUT_R, GEAR_TOP_Z), (m * (zr - 2) / 2, GEAR_TOP_Z)]
CARRIER_HALF = [(0, CARRIER_Z0), (CARRIER_DISC_D / 2, CARRIER_Z0), (CARRIER_DISC_D / 2, CARRIER_DISC_TOP_Z),
                (SHAFT_R, CARRIER_DISC_TOP_Z), (SHAFT_R, CARRIER_TOP_Z), (0, CARRIER_TOP_Z)]
SUN_Z1 = GEAR_TOP_Z

MOTOR_W, MOTOR_L, MOTOR_C = STEPPER_SIZE_MM + 0.3, 40.0, 5.0
mh = MOTOR_W / 2



def _clean(v):
    v = round(v, 4)
    return int(v) if v == int(v) else v


# derived sizes print as 15 instead of 15.0 in drawing labels
for _n in ("SUN_GEAR_IN_DIA_MM", "PLANET_GEAR_IN_DIA_MM", "PLATE_BOSS_TOP_Z", "MOTOR_CSK_D", "MOTOR_CSK_H",
           "MOTOR_THR_D", "CAP_SCREW_TAP_D", "CAP_SCREW_CLEAR_D", "OUT_SEAT_H", "OUT_SHAFT_D", "CAP_CAVITY_D",
           "CAP_BORE_D", "CAP_RECESS_D", "WASHER_OD", "WASHER_H", "CARRIER_PIN_HOLE", "RECESS_D", "PLATE_BORE_D", "SUN_GEAR_HUB_HEIGHT_MM", "SUN_SET_SCREW_Z", "SUN_GEAR_TOTAL_HEIGHT_MM", "SUN_HUB_Z0", "CAP_SCREW_HEAD_D", "CARRIER_Z0", "GEAR_TOP_Z", "PIN_PRESS", "SUN_SET_SCREW_TAP_D", "SHAFT_CLEAR"):
    globals()[_n] = _clean(globals()[_n])
