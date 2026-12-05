# sled_grips: judge's final design (`sled_grips_judge`)

Status: in progress (sections are added as they are settled; a section that is still missing is listed at the
end under "Still to write").

Words used below. LC = least change, RP = robust prototype, PF = print first (the three proposals). "Local Y" is the
grip's own axis: 0 at the crimp centre, positive toward that player's palm wall (outboard), the tail at -45. Sled
coordinates are for the +Y half (player B); the -Y half is the same turned 180 degrees about Z. "hp" is the hold
centre (50 / 55 / 60 / 65 = reach 90 / 85 / 80 / 75). Tags: (measured) = on the judge's build copy, script named;
(calculated) = hand formula given; (PF), (RP), (LC) = the designer's own measurement, not repeated.

## 1. Scores

| criterion | LC | RP | PF |
|---|---|---|---|
| 1. Resolves every confirmed critical and major cluster | 2: leaves K-11, K-12 (25.6 / 24.6 MPa), K-14 (leg root to 23.5 MPa), K-16, K-17, K-18 open | 3: K-14, K-15, K-16, K-22 closed; K-11, K-12 partly (13.6 / 13.8, 16.4 rocked); K-17 worse than v18 at reach 90 to 80 (20.6 to 23.1 at every setting); K-18 to 25.1 | 3: K-13 to K-16, K-19, K-22 to K-26 closed; K-17 closed only with the +2 mm top; K-11, K-12 partly (14.7 to 29.2) |
| 2. Support-free faces, overhangs and bridges | 3: teeth become 31 mm bridges, but the 36 degree rail flanks and the first-layer wedge lips stay, and the lip keeps a 1.8 mm flat ledge | 4: every face 45 degrees or a bridge held at both ends, island scan run; but the grip's seat is a bridged roof (its height is the bridge sag) | 5: overhang audit run on all parts; lips start 0.6 mm off the bed; the seat is the bed face on a top face |
| 3. Strength against 17 / 9 MPa | 1: lock 2.8 times over, hook leg and roof up to 2.6 and 3.0 times over | 3: best lock of the three (1.5 to 1.8 times over on one tooth), hook solved; grip body 1.21 to 1.36 over, sled up to 1.48 over | 3: hook solved, body solved at +2 mm; lock 1.6 to 3.2 times over because the 15 degree rake adds a pull-out force on the roots |
| 4. Fitting, adjusting, removing by hand | 4: measured tilt window 3.5 to 10.4 degrees, v18's motions | 3: release 4.24 degrees, but 0.71 mm of printed lip gap against 0.56 needed on a poor print; entry with the nose not checked | 4: tilted slide, removal and lowering paths swept clean; window 2.5 to 6.0 degrees |
| 5. Binding decisions and approved features | 5: nothing approved changes | 5: nothing approved changes | 4: crimp top and palm crest +2 mm (as far as K-17 needs; ledge, difference, slope kept) |
| 6. Simplicity and first-print risk | 4: 22 hunks, the build and all its checks run | 3: `main()` left describing v18; five new mechanisms at once | 4: one tooth row; full diff; `main()` checks skipped |
| 7. Conflicts with the other areas | 3: nose, 88 mm bar and rib end not treated | 4: written against the fixed frame, the nose, the bar and the rib end | 3: the +2 mm reaches the frame and the palm; section 8b treats the nose, the bar and the rib end |
| **Total** | **22** | **25** | **26** |

### Choice: PF (print first) is the base

- Its rail and rib section (45 degree flanks from Z 11.4 to 13.6, then a vertical head) puts the notch floor above
  the flanks, so every land keeps the full 58 mm at its root. RP's flanks run up to Z 15.0 and cut its land root to
  53.6 mm.
- Its grip sits with its bed face on the sled deck (a printed top face on a printed bottom face). RP's seat is a
  bridged roof on the land tops, so the tooth engagement would follow the bridge sag.
- Its hook (four ridges on the two inner legs, opposing pushes, tips 0.6 mm off the bed, tapered free lift) is the
  better-printing form of the idea RP also reached, and its paths were swept.
- It is the only one that closes K-17, and it supplied a complete diff.

Not kept from PF: the single tooth row and the 15 degree rake. Both are replaced by the judge's lock (section 2.1),
because none of the three reaches 9 MPa across layers and PF's rake makes it worse.
