"""Layer previews drawn from the G-code that slice_v18.py left in work/. Writes PNG files into previews/.

    python preview_layers.py

Each picture is one printed layer seen from above, coloured by the slicer's own feature labels, in bed
coordinates (mm). Support is drawn in red so it is easy to see where it lands.
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
from slice_v18 import parse_gcode, WORK, HERE

OUT = HERE / 'previews'
COLOURS = {'Outer wall': '#1f4e79', 'Inner wall': '#5b9bd5', 'Overhang wall': '#ff00ff', 'Bridge': '#00a650',
           'Support': '#e02020', 'Support interface': '#ff8c00', 'Support transition': '#e02020',
           'Sparse infill': '#c8c8c8', 'Internal solid infill': '#a9a9d9', 'Top surface': '#9fd4ff',
           'Bottom surface': '#b7b7b7', 'Gap infill': '#ffd700', 'Floating vertical shell': '#8e44ad', 'Brim': '#7f7f7f'}
# run, part, print Z (mm), optional (xmin, xmax, ymin, ymax) crop in bed coordinates, caption
SHOTS = [
    ('a1_std_nosup', 'adjustable_crimp_a', 2.0, None, 'Grip, no support, Z 2.0: tooth 1 (the bar in the middle) is printed on nothing'),
    ('a1_std_nosup', 'adjustable_crimp_a', 5.0, None, 'Grip, no support, Z 5.0: channel roof is a 31 mm bridge'),
    ('a1_std_sup', 'adjustable_crimp_a', 2.0, None, 'Grip, supports on, Z 2.0: support fills the channel and both grooves'),
    ('a1_std_sup', 'compact_frame_a', 7.0, (128, 256, 50, 205), 'Frame A, supports on, Z 7.0: support in the slot under the channel lip, standing on the sled floor'),
    ('a1_std_sup', 'compact_frame_a', 5.4, (150, 200, 150, 205), 'Frame A, supports on, Z 5.4: first support layer on the channel floor (Z 5.0), seam end'),
    ('a1_std_nosup', 'compact_frame_a', 10.0, (128, 256, 50, 205), 'Frame A, no support, Z 10.0: first layer of the lip, 5.1 mm of it over air'),
    ('a1_std_nosup', 'compact_frame_a', 0.2, None, 'Frame A, first layer on the A1 bed (256 x 256): 11 mm to each side'),
    ('a1_std_nosup', 'low_captured_sled', 5.2, (128, 180, 120, 190), 'Sled, Z 5.2: tail recess edge next to the deck edge (0.07 mm sliver is dropped)'),
]


def draw(run, part, z, crop, caption, index):
    path = WORK / run / part / 'plate_1.gcode'
    header, features, seg = parse_gcode(path)
    ex = [float(v) for v in (header.get('cfg extruder_offset') or '0x0').split(',')[0].split('x')]
    seg[:, [0, 3]] += ex[0]
    seg[:, [1, 4]] += ex[1]
    is_support = np.array([features[int(i)].startswith('Support') for i in seg[:, 6]])
    layer = seg[(np.abs(seg[:, 2] - z) < 0.01) & (seg[:, 7] > 0) & ~is_support]
    # Support has its own layer heights, so take the support layer that is current at this Z.
    below = seg[is_support & (seg[:, 7] > 0) & (seg[:, 2] <= z + 0.01) & (seg[:, 2] > z - 0.45)]
    if len(below):
        layer = np.vstack([layer, below[np.abs(below[:, 2] - below[:, 2].max()) < 0.01]])
    fig, ax = plt.subplots(figsize=(10, 10 if crop is None else 8))
    order = sorted(set(int(i) for i in layer[:, 6]), key=lambda i: features[i].startswith('Support'))
    for i in order:
        rows = layer[layer[:, 6] == i]
        name = features[i]
        lines = [[(r[0], r[1]), (r[3], r[4])] for r in rows]
        width = 1.6 if name.startswith('Support') else 0.9
        ax.add_collection(LineCollection(lines, colors=COLOURS.get(name, '#000000'), linewidths=width, label=f'{name} ({len(rows)})'))
    if crop is None:
        ax.plot([0, 256, 256, 0, 0], [0, 0, 256, 256, 0], color='#000000', linewidth=1.0)
        ax.set_xlim(-6, 262)
        ax.set_ylim(-6, 262)
    else:
        ax.set_xlim(crop[0], crop[1])
        ax.set_ylim(crop[2], crop[3])
    ax.set_aspect('equal')
    ax.set_title(f'{caption}\n{run} / {part} / print Z {z:.1f} mm', fontsize=10)
    ax.set_xlabel('bed X (mm)')
    ax.set_ylabel('bed Y (mm)')
    ax.legend(loc='upper right', fontsize=7)
    OUT.mkdir(exist_ok=True)
    name = f'{index:02d}_{part}_{run}_z{z:.1f}.png'
    fig.savefig(OUT / name, dpi=110, bbox_inches='tight')
    plt.close(fig)
    return name, len(layer)


def side_view(run, part, y_band, caption, name):
    """Support and walls of a thin Y slab, seen along the pull axis: shows what the support stands on."""
    header, features, seg = parse_gcode(WORK / run / part / 'plate_1.gcode')
    rows = seg[(seg[:, 7] > 0) & (np.minimum(seg[:, 1], seg[:, 4]) <= y_band[1]) & (np.maximum(seg[:, 1], seg[:, 4]) >= y_band[0])]
    fig, ax = plt.subplots(figsize=(12, 3.2))
    for i in sorted(set(int(v) for v in rows[:, 6]), key=lambda i: features[i].startswith('Support')):
        r = rows[rows[:, 6] == i]
        support = features[i].startswith('Support')
        ax.scatter(np.concatenate([r[:, 0], r[:, 3]]), np.concatenate([r[:, 2], r[:, 2]]), s=3 if support else 1,
                   color=COLOURS.get(features[i], '#000000'), label=features[i] if support or features[i] == 'Outer wall' else None)
    ax.set_aspect('equal')
    ax.set_xlim(150, 200)
    ax.set_ylim(0, 18)
    ax.set_title(f'{caption}\n{run} / {part} / slab bed Y {y_band[0]} to {y_band[1]} mm, viewed along Y', fontsize=10)
    ax.set_xlabel('bed X (mm)')
    ax.set_ylabel('print Z (mm)')
    ax.legend(loc='upper left', fontsize=7, markerscale=3)
    fig.savefig(OUT / name, dpi=120, bbox_inches='tight')
    plt.close(fig)
    return name


def main():
    for index, shot in enumerate(SHOTS, 1):
        print(*draw(*shot, index))
    print(side_view('a1_std_sup', 'compact_frame_a', (120, 124),
                    'Frame A right-hand channel wall in section: red support fills the slot under the lip and stands on the sled floor',
                    '09_compact_frame_a_a1_std_sup_section.png'))


if __name__ == '__main__':
    main()
