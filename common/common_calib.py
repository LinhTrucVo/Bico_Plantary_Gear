"""Parameters of the parts shared by both variants (motor, gears, plate, cap, carrier).
Units (SI): lengths in mm, angles in degrees.  Counts and the gear module are dimensionless / mm.
z = 0 is the motor face."""
import math

# Which parts are 3D printed.  A part with printable = False is a bought / machined part at exact size,
# so all its compensation is 0 (e.g. set planet to False for a metal planet gear).
PRINT_PARTS = [  # bottom to top of the assembly
    {"part_name": "motor", "printable": False},          # Motor NEMA17 42x40
    {"part_name": "plate", "printable": True},           # Tấm đế motor
    {"part_name": "nut_m3", "printable": False},         # Đai ốc M3 (đáy tấm đế)
    {"part_name": "ring", "printable": True},            # Vành răng Ring 56T
    {"part_name": "sun", "printable": True},             # Bánh răng Sun 16T
    {"part_name": "planet", "printable": True},          # Bánh răng Planet 20T
    {"part_name": "planet_bushing", "printable": True}, # Ống lót đồng planet 8x6x10 (oilite)
    {"part_name": "pin_6", "printable": True},          # Chốt thép Ø6x15 (oilite)
    {"part_name": "bearing_693", "printable": False},    # Vòng bi 693 (3x8x4) (bearing)
    {"part_name": "spacer", "printable": True},          # Ống cách giữa 2 bi 693 (bearing)
    {"part_name": "pin_3", "printable": True},          # Chốt thép Ø3x15 (bearing)
    {"part_name": "pin_sleeve", "printable": True},      # Ống lót chốt 3/6x4.5 (bearing)
    {"part_name": "carrier", "printable": True},         # Carrier (giá hành tinh)
    {"part_name": "cap", "printable": True},             # Nắp
    {"part_name": "washer", "printable": True},          # Vòng đệm nắp
    {"part_name": "bushing_40", "printable": True},     # Ống lót đồng 40x44x12 (oilite)
    {"part_name": "sleeve", "printable": True},          # Ống lót nhựa 60/44x12 (oilite)
    {"part_name": "bearing_6908", "printable": False},   # Vòng bi 6908 (40x60x12) (bearing)
    {"part_name": "screw_m3", "printable": False},       # Vít M3x32 giữ nắp
]


# ---------- Clearances / fits (delta, mm) ----------
# Nominal sizes below are exact standard numbers.  Every allowance that keeps FDM parts from binding lives
# in this one group:  actual size = nominal + *_COMP / DELTA_*  (negative = interference / tight, 0 = nominal fit).
M3_D = 3.0                          # M3 screw nominal diameter
# Printer model (Sparkx i7, 0.4 mm nozzle, 0.2 mm layer, default profile, PLA) - see README.md.
# Typical behaviour: holes print 0.10-0.15 mm SMALLER, outer walls 0.00-0.10 mm LARGER, Z follows the layer height.
DELTA_M3_CLEAR = 0.4                # clearance holes for M3 (cap screw holes, motor screw thread hole)
DELTA_M3_SELF_TAP = -0.2            # self-tapping hole in the plate wall (3 - 0.2)
DELTA_M3_TAP = -0.4                 # M3 tap drill for the sun grub screws (3 - 0.4 = 2.6)
DELTA_CAP_HEAD_D = 0.2              # cap screw counterbore diameter vs head (5.0)
DELTA_TOOTH = 0.00                  # each tooth flank is thinned by this much (backlash = 4 x per mesh)



def _comp(part_name, value):
    for d in PRINT_PARTS:
        if d["part_name"] == part_name:
            return value if d["printable"] else 0.0
    raise KeyError(part_name)

# Slicer-style compensation: HOLE_COMP is added to every hole diameter, CONTOUR_COMP to every outer diameter.
# Nominal sizes are the real mating sizes (shaft 5, bearing 60, ring 65...), so for a static fit the gap is
# (hole part HOLE_COMP) - (contour part CONTOUR_COMP).  Each part takes the global default unless overridden.
HOLE_COMP = 0.15                    # default hole compensation (static gap goes on the inner face of the OUTER part)
CONTOUR_COMP = 0.0                  # default contour compensation
PLATE_HOLE_COMP = _comp("plate", HOLE_COMP)         # plate ring seat (vs ring OD 65)
CAP_HOLE_COMP = _comp("cap", HOLE_COMP)           # cap bore (vs ring OD 65 and washer OD 65)
WASHER_HOLE_COMP = _comp("washer", HOLE_COMP)        # washer bearing seat (vs 6908 OD)
WASHER_CONTOUR_COMP = _comp("washer", CONTOUR_COMP)  # washer OD (vs cap bore)
SUN_HOLE_COMP = _comp("sun", HOLE_COMP)           # sun bore vs motor shaft
PLANET_HOLE_COMP = _comp("planet", 0.05)             # planet bore vs bushing / 693 OD (override: light press fit)
CARRIER_CONTOUR_COMP = _comp("carrier", -0.15)        # carrier output shaft vs bore of the 6908 / bushing (override: slides in)
CARRIER_HOLE_COMP = _comp("carrier", 0.05)            # carrier pin hole vs pin 6 / pin sleeve (override: press fit after shrink)
SLEEVE_CONTOUR_COMP = _comp("sleeve", CONTOUR_COMP)  # oilite variant: printed sleeve OD (vs washer seat)
SLEEVE_HOLE_COMP = _comp("sleeve", HOLE_COMP)        # oilite variant: printed sleeve bore vs bronze bushing OD 44
RING_CONTOUR_COMP = _comp("ring", CONTOUR_COMP)      # ring outer diameter (vs plate / cap bore)
SPACER_CONTOUR_COMP = _comp("spacer", CONTOUR_COMP) # bearing variant: spacer OD between the 693 inner rings
SPACER_HOLE_COMP = _comp("spacer", HOLE_COMP)       # bearing variant: spacer bore vs 3 mm pin
PIN_SLEEVE_CONTOUR_COMP = _comp("pin_sleeve", -0.1)      # bearing variant: pin sleeve OD vs carrier pin hole (override)
PIN_SLEEVE_HOLE_COMP = _comp("pin_sleeve", 0.2)          # bearing variant: pin sleeve bore vs 3 mm pin (override: small hole)
# Bought parts are exact (compensation 0) unless marked printable; then they follow the same global defaults.
BUSHING_40_CONTOUR_COMP = _comp("bushing_40", CONTOUR_COMP)      # oilite variant: bushing 40x44x12 OD
BUSHING_40_HOLE_COMP = _comp("bushing_40", HOLE_COMP)            # ... and bore
PLANET_BUSHING_CONTOUR_COMP = _comp("planet_bushing", CONTOUR_COMP)  # oilite variant: bushing 8x6x10 OD
PLANET_BUSHING_HOLE_COMP = _comp("planet_bushing", HOLE_COMP)        # ... and bore
PIN_6_CONTOUR_COMP = _comp("pin_6", CONTOUR_COMP)                # oilite variant: pin 6 diameter
BEARING_693_CONTOUR_COMP = _comp("bearing_693", CONTOUR_COMP)    # bearing variant: 693 OD
BEARING_693_HOLE_COMP = _comp("bearing_693", HOLE_COMP)          # ... and bore
PIN_3_CONTOUR_COMP = _comp("pin_3", CONTOUR_COMP)                # bearing variant: pin 3 diameter
BEARING_6908_CONTOUR_COMP = _comp("bearing_6908", CONTOUR_COMP)  # bearing variant: 6908 OD
BEARING_6908_HOLE_COMP = _comp("bearing_6908", HOLE_COMP)        # ... and bore# Functional clearances (design allowances, not printer compensation):
DELTA_PILOT = 0.3                   # plate bore diameter vs motor pilot (22)
DELTA_SUN_Z = 0.4                   # gap between the sun hub and the motor pilot top (hub must not rub)
DELTA_SEAT_H = 0.0                  # cap seat height minus 6908 height (axial play)
DELTA_CAVITY_D = 1.0                # cap carrier cavity minus carrier disc diameter
DELTA_CAVITY_TOP_Z = 0.6            # cavity roof above the carrier disc top
DELTA_CARRIER_GAP_Z = 0.6           # carrier disc above the gear tops
DELTA_BOSS_BELOW_PLANET = 0.6       # plate boss top below the planet bottom
DELTA_MOTOR_CSK = 0.0               # motor-screw countersink diameter / depth vs max head (5.6 x 3.1)
# ---------- Motor ----------
STEPPER_SIZE_MM = 42
STEPPER_SHAFT_D = 5                    # motor shaft, round
STEPPER_SHAFT_LENGTH = 15              # mm, from top motor surface to top of shaft
MOTOR_PILOT_D, MOTOR_PILOT_H = 22, 2   # motor locating boss
MOTOR_HOLE_PITCH = 31                  # NEMA17 hole grid

# ---------- Gears ----------
GEAR_MODULE = 1
SUN_GEAR_NUM = 16
SUN_GEAR_IN_DIA_MM = STEPPER_SHAFT_D + SUN_HOLE_COMP
SUN_GEAR_HUB_DIA_MM = 12
SUN_GEAR_HEIGHT_MM = 10
SUN_SET_SCREW_TAP_D = M3_D + DELTA_M3_TAP                      # M3 tap drill, radial grub screws
SUN_SET_SCREW_ANGLES = (0, 90)                 # deg from +x, 2 holes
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
RING_KEY_ANGLE = 45                    # deg from +x, same angle on the ring groove and the cap key
RING_WALL_MM = 5                       # from ring outer surface to motor plate outer surface

# ---------- Motor plate ----------
PLATE_BORE_D = MOTOR_PILOT_D + DELTA_PILOT   # through bore in the motor plate (pilot clearance)
PLATE_FLOOR_T = 8                      # floor under the ring gear
PLATE_BOSS_D = 53.5                    # raised boss inside the ring (carries the 4 motor holes)
PLATE_BOSS_TOP_Z = PLATE_FLOOR_T + RING_GEAR_HEIGHT_MM - PLANET_GEAR_HEIGHT_MM - DELTA_BOSS_BELOW_PLANET   # 9.5
PLATE_WALL_TOP_Z = 14                  # top of the ring wall (ring protrudes into the cap)
MOTOR_CSK_D, MOTOR_CSK_H = 5.6 + DELTA_MOTOR_CSK, 3.1 + DELTA_MOTOR_CSK   # max screw head 5.6 x 3.1
MOTOR_THR_D = M3_D + DELTA_M3_CLEAR

# ---------- Cap screws ----------
CAP_SCREW_PCD = 76                     # 4 screws joining cap and plate, on lugs outside the ring wall
LUG_D = 10                            # diameter of each screw lug (round boss on plate and cap)
CAP_SCREW_N = 4
CAP_SCREW_L = 35                       # M3x35: head in the cap counterbore, tip reaches the nut at the plate bottom
NUT_M3_AF, NUT_M3_H = 5.5, 2.4         # M3 hex nut: across flats, thickness
DELTA_NUT_POCKET_Z = 0.2               # nut pocket deeper than the nut (axial play)
CAP_SCREW_TAP_D = M3_D + DELTA_M3_SELF_TAP                  # self-tapping hole in the plate wall
CAP_SCREW_TAP_DEPTH = 8
CAP_SCREW_CLEAR_D = M3_D + DELTA_M3_CLEAR                # clearance hole in the cap
NUT_POCKET_AF = NUT_M3_AF + PLATE_HOLE_COMP         # hex pocket under each plate lug (across flats)
NUT_POCKET_H = NUT_M3_H + DELTA_NUT_POCKET_Z
NUT_AF = NUT_M3_AF + _comp("nut_m3", CONTOUR_COMP)      # the nut itself (bought: exact unless marked printable)
NUT_AC = NUT_AF * 2 / 3 ** 0.5                            # across corners
NUT_BORE_D = M3_D + _comp("nut_m3", HOLE_COMP)
CAP_SCREW_HEAD_D, CAP_SCREW_HEAD_H = 5.0 + DELTA_CAP_HEAD_D, 3.1

# ---------- Stack-up ----------
GEAR_TOP_Z = PLATE_FLOOR_T + RING_GEAR_HEIGHT_MM    # ring / sun / planet tops
PLANET_Z0 = GEAR_TOP_Z - PLANET_GEAR_HEIGHT_MM
SUN_HUB_Z0 = MOTOR_PILOT_H + DELTA_SUN_Z
SUN_GEAR_HUB_HEIGHT_MM = PLANET_Z0 - SUN_HUB_Z0   # hub fills the space under the gear
SUN_SET_SCREW_Z = SUN_GEAR_HUB_HEIGHT_MM / 2   # grub screw centre height above the hub face
SUN_GEAR_TOTAL_HEIGHT_MM = SUN_GEAR_HEIGHT_MM + SUN_GEAR_HUB_HEIGHT_MM
CARRIER_GAP = DELTA_CARRIER_GAP_Z
CARRIER_DISC_D, CARRIER_DISC_T = 56, 5
CARRIER_Z0 = GEAR_TOP_Z + CARRIER_GAP
CARRIER_DISC_TOP_Z = CARRIER_Z0 + CARRIER_DISC_T

# ---------- Output (bearing or bushing + sleeve sit in the same cap seat) ----------
OUT_SHAFT_NOM_D = 40                   # bore of the bearing / bushing on the output shaft
OUT_SEAT_D = 60                        # nominal OD of the 6908
OUT_BEARING_H = 12                     # 6908 height
OUT_SEAT_H = OUT_BEARING_H + DELTA_SEAT_H   # seat height in the cap (= 12 = bronze bushing height)
SHAFT_CLEAR = -CARRIER_CONTOUR_COMP
OUT_SHAFT_D = OUT_SHAFT_NOM_D + CARRIER_CONTOUR_COMP
CAP_CAVITY_D = CARRIER_DISC_D + DELTA_CAVITY_D   # carrier disc cavity
CAP_CAVITY_TOP_Z = CARRIER_DISC_TOP_Z + DELTA_CAVITY_TOP_Z
CAP_BORE_D = OUT_SEAT_D + WASHER_HOLE_COMP
OUT_TOP_Z = CAP_CAVITY_TOP_Z + OUT_SEAT_H   # cap top = carrier shaft top
SHAFT_HOLE_D, SHAFT_HOLE_PCD, SHAFT_HOLE_DEPTH, SHAFT_HOLE_N = 6, 22, 8, 4

# ---------- Carrier pins (common carrier, hole sized for the 6 mm pin / pin sleeve) ----------
PIN_PCD_R = 18                         # = centre distance
CARRIER_PIN_D = 6
PIN_PRESS = -CARRIER_HOLE_COMP
CARRIER_PIN_HOLE = CARRIER_PIN_D + CARRIER_HOLE_COMP
PIN_HOLE_DEPTH = 4.5
PIN_END_Z = CARRIER_Z0 + PIN_HOLE_DEPTH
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
CAP_KEY_W = RING_KEY_W - CAP_HOLE_COMP
CAP_KEY_TIP_R = RING_KEY_CR - CAP_KEY_W / 2
CAP_KEY_H = GEAR_TOP_Z - CAP_Z0
CAP_T = OUT_TOP_Z - CAP_Z0
RECESS_R = RECESS_D / 2
CAP_RECESS_R = CAP_RECESS_D / 2
CAV_R = CAP_CAVITY_D / 2
BORE_CAP_R = CAP_BORE_D / 2
HEAD_Z = OUT_TOP_Z - CAP_SCREW_HEAD_H
SHAFT_R = OUT_SHAFT_D / 2
# cap: plain bore (RECESS_D) all the way through; the washer carries the ring stop, carrier cavity and bearing seat
CAP_HALF = [(SECTION_R, CAP_Z0), (SECTION_R, OUT_TOP_Z), (CAP_RECESS_R, OUT_TOP_Z), (CAP_RECESS_R, CAP_Z0)]
WASHER_OD = RING_GEAR_OUT_DIA_MM + WASHER_CONTOUR_COMP   # nominal 65; the cap bore carries the gap
WASHER_R = WASHER_OD / 2
WASHER_Z0 = GEAR_TOP_Z                      # sits on top of the ring
WASHER_H = OUT_TOP_Z - WASHER_Z0
WASHER_HALF = [(BORE_CAP_R, OUT_TOP_Z), (BORE_CAP_R, CAP_CAVITY_TOP_Z), (CAV_R, CAP_CAVITY_TOP_Z), (CAV_R, GEAR_TOP_Z),
               (WASHER_R, GEAR_TOP_Z), (WASHER_R, OUT_TOP_Z)]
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
                (SHAFT_R, CARRIER_DISC_TOP_Z), (SHAFT_R, OUT_TOP_Z), (0, OUT_TOP_Z)]
OUT_Z0 = CAP_CAVITY_TOP_Z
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
