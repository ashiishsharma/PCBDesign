# VL53L0XBox2: design

Approved 2026-12-30. Version V1 of the variants offered (V2 "short tall" and
V3 "wide" were declined).

## Intent

Box1's water-tank box again, for a **38-pin ESP32 with an external-antenna
module (ESP32-WROOM-32UE)**. An **SMA-female-to-IPEX pigtail** brings the
antenna connection out through the top wall, because Wi-Fi from inside the
tank is likely to be weak. The antenna screws onto the SMA jack outside the
box. The IPEX socket is at the top end of the ESP32, as the user asked.

**Goals:**
- Same mounting, sensor view, shield handling and lid as Box1.
- The SMA jack is panel-mounted in the top wall, right above the IPEX socket.
- Same verification as Box1: watertight STLs of the expected size, an empty
  clash render for every body, pairwise-empty ghosts, and the lid clearing the
  base.

**Non-goals:**
- Waterproofing, which is still deferred.
- Variants V2 and V3.
- A backup for a printed-antenna board.

## Approaches

| Approach | Verdict |
|---|---|
| **Copy Box1's tooling into `VL53L0XBox2/` and change only the ESP32 and antenna parts** | **Chosen.** It keeps Box1's tested checker and clash test, and follows the repo rule that sibling projects share no files. |
| Add a switch to Box1's `box.scad` for the ESP32 type | Rejected: the two projects would share one file. |
| Write a new design from scratch | Rejected: it throws away Box1's verified geometry for no gain. |

## Carried over from Box1, unchanged

- **Frame:** x right, y up, z out of the tank wall toward the lid. The origin
  is the inner corner.
- **Constants:** `MEASURE` marks estimates.
- **`PART` / `WITH` render switches:**
  - printed parts: `base`, `lid`, `lid_print`;
  - views: `assembly`, `exploded`, `below`;
  - test print: `fitcheck`;
  - clash renders: `clash`, `clash_ghosts`, `clash_lid`.
- **18650 Battery Shield V3:** in the left column on 4 posts, with the charger
  hole and switch slot in the left wall and 40 mm of USB-A plug room.
- **VL53L0X:** floor channels, the window, and the lid ribs.
- **Box shell:** ears, tabs, and lid screws.
- **Tools:**
  - `tools/check_stl.py` and its 11 tests;
  - the Makefile targets `all`, `check`, `test`, `preview`, `fitcheck` and
    `clean`.
- **ESP32 power:** the USB cable from the shield's USB-A.

## What changes

### The ESP32 (38-pin, ESP32-WROOM-32UE)

**Board.** 51 × 28 mm (`MEASURE`). The width is Design4's
(`VL53L0XDesign4/tools/params.py`). The length was Design4's 55 mm until the
final review and the photos showed a shorter board (see Photo findings).
- The box also takes a board down to `E_L_MIN` = 48.5 mm (see Support).
- Two rows of 19 pins. Pin 1 is `E_PIN1` = 2.0 mm from the module end
  (`MEASURE`, photos). Row spacing `E_ROW` is 25.4 mm (1.0", Espressif
  DevKitC), and may be 22.86 mm (0.9") (`MEASURE`).
- The USB socket is micro-USB or Type-C (`MEASURE`). The ghost is sized for
  either.

**Module.** From Espressif's ESP32-WROOM-32E/32UE datasheet v2.1, Figure 11:
- 18 × 19.2 × 3.2 mm, flush with the board's top end (`WROOM_INSET` = 0,
  `MEASURE`).
- The shield can leaves a 6.1 × 5.05 mm notch at one corner of the pin-free
  end, where the IPEX socket sits.
- The socket centre is 3.27 mm from the module's side edge and 3.07 mm from its
  pin-free end.
- The socket is first-generation U.FL / MHF I (Figure 12), 1.25 mm tall.

**Orientation.** The board lies pins-up, with components toward the tank wall,
as in Box1. The module end is at the top.
- Seen from the front, the socket is left of the board's centre line
  (a = −5.73).
- The socket faces the back plate, so the pigtail is clipped on before the
  board goes in.

**Placement.**
- The board's top end sits `E_TOP_ROOM` below the top wall. That room holds,
  from the wall down:
  - the SMA jack's stiff part (body 12 mm + heat-shrink sleeve 13 mm);
  - 6 mm for the cable to turn back behind the board's end to the IPEX socket;
  - the 3 mm end stops, `CLR` (0.3 mm) past the board's end.

  That makes 34.3 mm in all. It was 18 mm until the photos showed the sleeve:
  with 18 mm, the check showed the sleeve hitting the lid's module-end rib.
  The spare length of the 10 cm cable loops in the same room.
- The board's component face is `E_Z` = 6 mm off the back plate, as in Box1.

**Support.** Box1's rails under the long edges go: at 1.0" row spacing the pin
solder joints are at the board edge. Instead:
- one pad under the module's shield can, clear of the IPEX notch;
- one pad under the USB socket;
- corner blocks at all four corners, each with an end stop `CLR` beyond the
  board end and a side guide outside the long edge. The top-left block stays
  clear of the pigtail's path.
- Two lid ribs between the pin rows, at the USB end and the module end, hold
  the board down. The USB-end rib is 4 mm wide, between the USB socket's
  shell legs, whose solder joints stand proud on the pin side.

A board shorter than `E_L` slides between the end stops: it hangs on the
bottom stop, and plugging in the USB cable can push it up to the top stop.
So the supports are placed for every board from `E_L_MIN` to `E_L` + 2 `CLR`,
wherever it rests:
- the can pad ends 1 mm below the IPEX notch of the shortest board on the
  bottom stop;
- the USB pad and the USB-end rib start above the USB plug of the shortest
  board on the top stop;
- the module-end rib presses on the shortest board on the bottom stop.

`make check` proves this with three more ESP32 ghosts (`E_GHOST` in
`box.scad`): the longest board that fits, and the shortest on each stop.

**Wiring.** Design4's signal pins, with GND moved to the same row:
- 3V3 (pin 1) → VIN;
- GND (pin 14) → GND. Design4 uses GND pin 20, on the other row;
- IO32 → SCL;
- IO33 → SDA;
- IO25 → GPIO1;
- IO26 → XSHUT.

Firmware: `Wire.begin(33, 32)`.

All six pins are in the row that DevKitC calls LEFT, which is on the box's
right with the board pins-up.

### The pigtail (SMA female jack to IPEX, 10 cm)

**Source.** The electronicspices.com listing states only the 10 cm length and
"IPEX or U.FL".

**SMA jack (assumed, `MEASURE`).** Panel-mount:
- 1/4"-36 thread (6.35 mm), going through a 6.6 mm round hole in the top wall;
- 8 mm nut, tightened outside;
- inner body about 9.5 mm across and 12 mm long;
- an optional flat on the hole, if the thread has one (`SMA_FLAT`).

**Position.** Directly above the IPEX socket (x = `EX` − 5.73), centred in the
box depth (z = `ID` / 2).

**Ghost.** The body `pigtail` is checked like every other body. It is made of:
- the mated U.FL plug;
- the cable's run out of the notch past the board end;
- the cable-loop room above the board;
- the SMA inner body;
- outside: the thread, nut, wrench room and antenna base.

### Photo findings (2026-12-30)

The user sent 4 photos of the ESP32 board and 4 of the pigtail. They confirm
the assumptions above about the parts' types and layout. Sizes stay assumed
(`MEASURE`), at the user's request, with one exception found by the final
review: the board's length (below).

**ESP32 board:**
- The back is marked `ESP32_DEVKitc_V4`, and the pin labels match Design4's
  map.
- The module is labelled "ESP-32U", the WROOM-32U footprint. Its IPEX socket
  is at the corner of the pin-free end, as in the datasheet, and the module sits
  at the top end of the board.
- The USB socket is micro-USB, with the EN and BOOT buttons beside it. They
  fall inside the back-parts ghost, and the end stops are beyond the board's
  end.
- The header plastic is on the side away from the parts, so the board lies
  pins-up as designed.
- The rows look 1.0" apart.
- **The board is shorter than Design4's 55 mm.** Using the 2.54 mm pin pitch
  as a scale, the pin-side photo gives about 49 mm and the side view about
  51 mm. In close-ups of both ends of the side view, the 19-pin header's
  48.26 mm of plastic nearly spans the board: the board ends under 1 mm past
  the plastic at the 3V3 end, and 1–2 mm past it at the 5V end. So `E_L` = 51,
  `E_PIN1` = 2.0, and the box also takes a board down to 48.5 mm.
- The pin-side photo shows the micro-USB socket's four shell legs soldered
  through, about ±3.9 mm across and 1.4 and 5.5 mm from the USB end. They are
  now in the ESP32 ghost, and the USB-end lid rib fits between them.

**Pigtail:**
- A bulkhead SMA jack with a hex nut and a lock washer.
- A **heat-shrink sleeve**, about 13 mm long by estimate, behind the jack body.
  It is now part of the `pigtail` ghost, and sets `E_TOP_ROOM`.
- A first-generation U.FL plug.
- No flat is visible on the thread, so the hole stays round.

### Lid and walls

- The lid loses Box1's tongue, and the top wall loses the T-shaped antenna
  slot.
- The fit-check TOP plate shows the SMA hole instead.

## Left to the builder

- Exact sizes of the pads, blocks and ribs, as long as every clash render is
  empty.
- The ghost dimensions for the U.FL plug and SMA body that aren't stated above.
- The preview camera settings.
- Label positions on the fit-check plates.

## Checkpoint

After the geometry passes `make check`, stop. Show the three previews and the
measurement table, and wait for the user's approval or measurements. Only then
write the README and the root `CLAUDE.md` entry.
