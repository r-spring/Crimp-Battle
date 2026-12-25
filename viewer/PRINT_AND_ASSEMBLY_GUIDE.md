# Crimp Battle v21 — Two-Piece Heavy-Duty PETG Print & Assembly Guide

**Designed for:** Bambu Lab 256 × 256 × 256 mm printers (**P1S, X1C, X1E, P1P, A1**, and larger H2/P2 series)  
**Filament:** Generic PETG (0.4 mm nozzle, 0.20 mm layers)  
**Total Prints:** **3 Plates** · **7 Solid Parts** · **Full 234 mm Thumb Braces** · **53.6–83.6 mm Big Travel** · **Zero Supports** · **Zero Snap Arms** · **Zero Fasteners**

---

## 1. Ready-to-Print Bambu Studio Projects Included

Open either combined **3-Plate** `.3mf` project directly in Bambu Studio (every PETG strength, anti-warp, and plate placement setting is pre-configured and natively sliced/verified with 0 warnings and 0.00 cm³ supports):

- **Bambu Lab P1S / X1C / P1P (3 Plates):** `bambu/CrimpBattle_v21_Bambu_P1S_X1C_PETG.3mf`
  - **Plate 1** (`frame_half_a.stl`, 234 × 161 × 40 mm w/ mouse ears): **6h 34m**, **186.5 g PETG**, margins `L/R: 11.2 mm`, `F/B: 47.9 mm`, `0.00 cm³` supports
  - **Plate 2** (`frame_half_b.stl`, 234 × 145 × 40 mm w/ mouse ears): **6h 19m**, **180.9 g PETG**, margins `L/R: 11.2 mm`, `F/B: 55.7 mm`, `0.00 cm³` supports
  - **Plate 3** (`monolithic_sled.stl` + `captive_grip_a/b` + `reach_lock_key_a/b`): **6h 46m**, **182.7 g PETG**, margins `≥ 16.2 mm`, `0.00 cm³` supports
  - **Total PETG:** **550.0 g** (~half a 1 kg spool) · **Total Print Time (P1S/X1C):** **19h 38m**
- **Bambu Lab A1 (3 Plates):** `bambu/CrimpBattle_v21_Bambu_A1_PETG.3mf`
- Individual single-plate `.3mf` files (`Plate1`, `Plate2`, `Plate3`) and print-oriented `.stl` files (`print/*.stl`, plus `*_no_ears.stl` without integrated mouse ears) are also included.

---

## 2. Verified Generic PETG Slicer Settings (Pre-Applied in `.3mf`)

- **Nozzle / Layer Height:** 0.4 mm nozzle, **0.20 mm layers** (all critical Z planes on exact 0.20 mm multiples).
- **Build Plate:** **Textured PEI Plate** at **80 °C** (wash with warm dish soap & water before printing).
- **Nozzle Temp:** **255 °C** (dry your PETG spool at 65 °C for 4–6 h before printing for maximum Z-layer adhesion).
- **Supports:** **OFF (`enable_support = 0`)**. Every guide lip, dovetail, and vaulted ceiling is ≥ 45° self-supporting.
- **Anti-Warp Package:**
  - **Auxiliary Cooling Fan:** **0% OFF** on P1S/X1C (prevents corner lift on 234 mm PETG halves!).
  - **Infill:** **Gyroid** (`25%` on Plates 1 & 2, `40%` on Plate 3 mechanical parts).
  - **Walls & Shells:** **5 walls / 5 top & bottom layers** on Frame Halves A & B; **6 walls / 5 top & bottom** on Sled, Grips, and Lock Keys.
  - **Mouse Ears:** Both frame halves include four integrated **0.20 mm (1-layer) anti-warp mouse ears** tucked strictly inside the 234 mm width (preserving 11.2 mm L/R bed margins). Snap off after the bed cools below 35 °C.
- **Clean PETG Fits:** **Avoid Crossing Walls = ON**, **Elephant Foot Compensation = 0.15 mm**, **Seam Position = Aligned**.

---

## 3. Assembly (Zero Tools, Zero Fasteners, Zero Flexing Clips — 30 Seconds)

1. **Park Bare Sled Inside Frame Half B:**
   - Slide the **114 mm Monolithic Sled** (either way round — symmetric!) straight into **Frame Half B** (the half with the solid-walled through-sockets) until it meets Palm B wall (`Y = +116.8 mm`).
   - The sled automatically clears the `Y = 0` seam plane by **`2.79 mm`**.
2. **Join Frame Half A Vertically Onto Frame Half B:**
   - Lower **Frame Half A** (the half with the two massive `14 × 20 mm` square-shouldered hooks) **straight down vertically** into Half B's solid `9.0 mm`-walled sockets until both halves sit flat on the table.
   - Slide the sled back to the **center** of the frame (aligning the sled's raised center ridge with the center chevrons).
   - **Automatic Vertical Lock:** The continuous 45° captured sled now bridges BOTH frame halves by `57 mm` each side at center — and **still bridges by ≥ `15.2 mm` (`6,140 mm³` of solid PETG) even at the extreme 41.8 mm Reach-90 win stop!**
3. **Install Captive Grips A & B (Works at EVERY Reach Setting!):**
   - Push the sled toward Palm B, drop **Grip A** (crimp finger face toward center, 15 mm anti-pinch nose toward Palm A) into the open channel at Palm A, and slide it smoothly onto the sled's continuous 45° dovetails.
   - Push the sled toward Palm A, drop **Grip B** into the open channel at Palm B (23–38 mm spare room regardless of Grip A's reach setting!), slide it onto the dovetails, and recenter the sled.
4. **Lock Each Player's Reach with the 4-Way Reversible Lock Key:**
   - Slide each grip to align its finger face with the setting tick (`1 dot = 90`, `2 dots = 85`, `3 dots = 80`, `4 dots = 75`) and drop the solid **4-Way Lock Key** straight down into the top key bay:

| Reach Setting | Active Key Lugs (Facing DOWN) | Key Flush-Face Orientation | Sled Pocket | Win Pull / Player | Total Battle Travel |
|---|---|---|---|---:|---:|
| **90 mm** (1 dot) | **Center Lugs** (inner pair) | Flush side toward **Palm** (`+2.5 mm`) | Center **C** | **41.8 mm** | **83.6 mm** |
| **85 mm** (2 dots) | **Center Lugs** (inner pair) | Rotate 180° — Flush toward **Center** (`-2.5 mm`) | Center **C** | **36.8 mm** | **73.6 mm** |
| **80 mm** (3 dots) | **Outer Lugs** (outer pair) | Flush side toward **Palm** (`+2.5 mm`) | Outer **O** | **31.8 mm** | **63.6 mm** |
| **75 mm** (4 dots) | **Outer Lugs** (outer pair) | Rotate 180° — Flush toward **Center** (`-2.5 mm`) | Outer **O** | **26.8 mm** | **53.6 mm** |

> **Disassembly (5 Seconds):** Lift Lock Key B, slide Grip B off the sled end (works even with Grip A locked at any setting!), push the bare sled fully into Half B against Palm B wall (`2.79 mm` clear of seam), and lift Half A straight up off Half B. Zero prying, zero flexing plastic!
