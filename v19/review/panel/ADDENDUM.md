# Addendum (2026-12-04): read after BRIEF.md and your role's instructions; it overrides them where they differ

## 1. The user's instruction: "fix everything"

Given on 2026-12-04, after the brief was written. It changes how user-approved features are handled.

1. Every confirmed problem gets a fix in the design. No cluster is left as it is to wait on the user. "Needs a
   test print" is still fine where only a print can settle a question, **with the fix built in**.
2. Where a fix changes a user-approved feature (the palm shape, the thumb faces and their place, the 10 mm crimp
   ledge, the 5 mm crimp-to-palm height difference, the crimp width), **the default is now the fix that resolves
   the problem, changing the feature only as far as the fix needs.** List each such change in a section
   **"Changed approved features"** (old, new, why, which cluster). This replaces a "User decisions" default that
   kept the feature.
3. Keep **"Needs the user's decision"** only for real either-or choices the geometry cannot settle, each with the
   default the builder builds.
4. Still binding, unchanged: the two frame halves are the two pieces; the sled and the two grips stay separate
   drop-in parts; the four reach settings stay (four independent settings around a fixed start centre); each part
   fits 256 x 256 x 256 mm with at least 5 mm to each bed edge; no metal hardware and no fasteners.

For designers: in your output file, section 11 becomes two sections, "Changed approved features" and "Needs the
user's decision". A cluster that the skeptics refuted or downgraded still gets its fix where the fix is cheap;
size the fix to what the verified evidence supports.

## 2. The skeptics' verdicts now exist

`v19\review\panel\verify\SUMMARY.md` holds every skeptic's verdict per cluster (measure: confirmed / partly /
refuted, with re-measured numbers; consequence: confirmed / overstated / refuted, with the threshold at which the
effect stops following). Full reasoning is in `verify\verify_<label>.md`.

Designers: the rule "do not read any skeptic file" is lifted. Read the SUMMARY.md blocks for the clusters in your
area and use the verified numbers, not the reviewers', where they differ. You still may not read any other
designer's proposal (`frame_seam_*.md`, `sled_grips_*.md`, `hands_table_*.md` other than your own) or another
designer's scratch folder.

Verified results that change numbers designers are likely to use:

- Hook lips are **11.0 mm** long in the mesh (local Y -45 to -34), not 12; hook free lift 1.150 mm; the lift used
  at v18's 6.711 degree release is 0.731 mm, not 0.706; the free tilt window in CAD is 6.32 to 10.37 degrees.
- Grip tooth roots: 30.0 x 2.0 mm each, 66.7 / 100 / 75 MPa at 1000 N, across layers at a bridged layer; the lock
  lets go at about 180 to 410 N. Critical, confirmed twice.
- Sled notch lands: 30.0 x 2.5 mm; the rocked grip bears from the land's top edge, so the arm is 1.4 to 1.8 mm,
  not 1.0: the land cracks at about 310 to 600 N. Critical, confirmed.
- Tail hook: the lower uplift case applies (196 to 502 N by setting), but the uplift's own moment was left out:
  outer leg root 7.5 to 26 MPa across layers, groove roof corner 17 to 59 MPa. Major, confirmed.
- Grip body shell: top tension is 13 to 23 MPa (not 23 to 28), over target only at settings 60 and 65. Major, low
  end.
- Sharp corners: only four of the nine sit on sections that table play loads (tooth roots, notch floors, groove
  roof-to-leg corners, crimp root). A 0.5 mm radius prints as a single 0.2 mm step in a flat print.
- Fatigue (K-20): overstated; a section at the 17 / 9 MPa target stays under the line for 2 x 10^4 rounds up to
  631 N per round. It adds nothing beyond the strength target.
- Print deviations to design for: wall growth 0.05 to 0.15 mm per face; residual first-layer foot after Bambu's
  compensation 0 to 0.05 mm on a P1S / X1C and 0.03 to 0.13 mm on an A1, layer 1 only: **design for 0.15 mm per
  face on layer 1; a 0.4 mm x 45 degree relief covers it.** A flat-printed grip needs 0.40 mm per side in CAD on
  the rails (0.45 without first-layer relief on the groove mouths).
- Seam: in table play the seam is in compression equal to the smaller pull whenever both palms are loaded; the
  teeth never see the pull on a table. The 0.21 mm slack opens only when a half is unloaded. Seam-end warp lift
  of 0.19 to 0.31 mm would bind the tooth tops at 0.16 mm of as-printed flank clearance.
- A grip released under an upward-angled pull passes the next notch at every setting and slides to the palm wall;
  the lift threshold is 17 to 28 degrees above level (24 to 34 with friction 0.25).
- Opening the frame: only the grip on the parking side must come off; the half that holds the sled is the one
  lifted (0.000 mm3 over 966 samples per side, all four settings).
- There is a fifth, unintended seat at hold centre 75.0 to 75.25 (reach 65 mm) where the grip sits on the 1 mm
  tooth alone (30 mm2).
- The pocket between crimp and palm wall closes to 0 mm as claimed (879.5 mm2 flat contact). Critical, confirmed
  twice: the exposure is a player's own thumb or dropped little finger, not hooked fingers.

## 3. If your prompt says an earlier run of your role was cut off

A usage limit ended some agents before they wrote their output. Where your prompt says so, the scratch folder
`v19\review\panel\work\<your label>\` holds that earlier run's work under your own label. Treat it as your own
notes: read it, keep what is sound, do not repeat a measurement whose result is already there, and finish. Check
it against sections 1 and 2 above, which the earlier run did not have.

## 4. Write early

Write your output file as soon as you have a first complete version, then improve it in place. A run that ends
early must leave a usable file.
