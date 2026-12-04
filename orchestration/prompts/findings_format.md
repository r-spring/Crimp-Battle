## Findings format

Write one Markdown file (path given in your task). Start with a five-line summary: how many findings by
severity and the three that matter most. Then one section per finding:

- **ID** with your prefix and a number (for example `M-03`), and a short title.
- **Severity**: critical (it will fail to print, fail to assemble, fail to come apart, or break in use),
  major (it will print or work badly, or needs a test print to find out), minor (cosmetic, stale docs, nice
  to have).
- **Where**: part, feature, and `build.py` line or file path.
- **Evidence**: what you measured on v18's exported meshes or read in its code, with numbers. A finding
  without evidence is a question; label it so.
- **Effect on a PETG prototype**: what happens on the printer or in the hand.
- **Fix**: a concrete change with numbers (clearance, angle, thickness, orientation), and what it costs.

End with a short "checked and fine" list so the builder knows what you looked at and cleared. Put any scripts
you wrote next to your file (in the folder named in your task) so the builder can rerun a measurement.

Your final reply: the path of your file, the counts by severity, and the top three findings in one line
each.
