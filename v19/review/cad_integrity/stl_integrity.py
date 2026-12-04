"""Independent integrity audit of binary STL files. numpy + scipy only; no trimesh, no CAD builder.

Usage:  python stl_integrity.py OUT.json FILE_OR_FOLDER [FILE_OR_FOLDER ...]

For every STL it reports, from the raw facets as written to disk:
  - file size against the facet count, non-finite numbers
  - exact-vertex merge, then edge topology: boundary edges, edges shared by more than two faces,
    edges traversed twice in the same direction (winding), non-manifold vertices
  - bodies, Euler characteristic and genus, signed volume, area, bounds
  - stored facet normals against the winding
  - degenerate faces, duplicate faces, near-coincident vertices that did not merge
  - slivers: smallest altitude, largest aspect ratio, shortest edge, with locations
  - self-intersection: every pair of triangles whose boxes overlap is tested (Moller interval test);
    pairs that cross, pairs that only touch, coplanar pairs that overlap, and folded edge pairs

Tolerances are stated in TOL. float32 coordinates near 130 mm are quantised to about 1.5e-5 mm, so a plane
distance below 2e-5 mm is treated as zero.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

TOL = dict(plane_mm=2e-5, overlap_len_mm=1e-4, coplanar_sat_mm=1e-4, deep_cross_mm=1e-3,
           near_vertex_mm=1e-3, zero_area_mm2=1e-9)


def read_binary_stl(path):
    raw = Path(path).read_bytes()
    n = struct.unpack('<I', raw[80:84])[0]
    expected = 84 + 50 * n
    rec = np.frombuffer(raw, dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n, offset=84)
    return dict(header=raw[:80], count=n, size=len(raw), size_ok=(len(raw) == expected),
                normals=rec['n'].astype(np.float64), tris=rec['v'].copy(), attr=rec['a'].copy())


def merge_exact(tris32):
    flat = np.ascontiguousarray(tris32.reshape(-1, 3))
    key = flat.view(np.dtype((np.void, flat.dtype.itemsize * 3))).ravel()
    _, first, inverse = np.unique(key, return_index=True, return_inverse=True)
    return flat[first].astype(np.float64), inverse.reshape(-1, 3)


def topology(V, F):
    out = {}
    de = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])  # directed edges
    nv = len(V)
    dkey = de[:, 0].astype(np.int64) * nv + de[:, 1]
    rkey = de[:, 1].astype(np.int64) * nv + de[:, 0]
    uniq_d, counts_d = np.unique(dkey, return_counts=True)
    out['directed_edges_used_twice'] = int((counts_d > 1).sum())
    out['boundary_directed_edges'] = int((~np.isin(rkey, dkey)).sum())  # edges whose reverse is missing
    und = np.sort(de, axis=1)
    ukey = und[:, 0].astype(np.int64) * nv + und[:, 1]
    uniq_u, inv_u, counts_u = np.unique(ukey, return_inverse=True, return_counts=True)
    out['undirected_edges'] = int(len(uniq_u))
    out['edges_with_1_face'] = int((counts_u == 1).sum())
    out['edges_with_more_than_2_faces'] = int((counts_u > 2).sum())
    # bodies by shared edges
    nf = len(F)
    face_of_edge = np.tile(np.arange(nf), 3)
    order = np.argsort(inv_u, kind='stable')
    grouped = face_of_edge[order]
    starts = np.r_[0, np.cumsum(counts_u)[:-1]]
    pairs_a, pairs_b = [], []
    two = counts_u == 2
    pairs_a.append(grouped[starts[two]]); pairs_b.append(grouped[starts[two] + 1])
    a = np.concatenate(pairs_a); b = np.concatenate(pairs_b)
    g = coo_matrix((np.ones(len(a)), (a, b)), shape=(nf, nf))
    nb, labels = connected_components(g, directed=False)
    out['bodies_by_shared_edges'] = int(nb)
    chi = len(np.unique(F)) - len(uniq_u) + nf
    out['euler_characteristic'] = int(chi)
    out['genus_if_closed'] = (2 * nb - chi) / 2
    # non-manifold vertices: the link of each vertex must be one cycle
    corners_v = F.reshape(-1)
    nxt = F[:, [1, 2, 0]].reshape(-1)
    prv = F[:, [2, 0, 1]].reshape(-1)
    hk1 = corners_v.astype(np.int64) * nv + nxt
    hk2 = corners_v.astype(np.int64) * nv + prv
    allk, inv = np.unique(np.concatenate([hk1, hk2]), return_inverse=True)
    i1 = inv[:len(hk1)]; i2 = inv[len(hk1):]
    g2 = coo_matrix((np.ones(len(i1)), (i1, i2)), shape=(len(allk), len(allk)))
    nc, lab = connected_components(g2, directed=False)
    vert_of_node = allk // nv
    comp_per_vertex = np.zeros(nv, dtype=np.int64)
    seen = np.unique(np.stack([vert_of_node, lab], axis=1), axis=0)
    np.add.at(comp_per_vertex, seen[:, 0], 1)
    bad = np.where(comp_per_vertex > 1)[0]
    out['non_manifold_vertices'] = int(len(bad))
    out['non_manifold_vertex_examples'] = [np.round(V[i], 4).tolist() for i in bad[:5]]
    return out, labels


def face_geometry(V, F):
    p0, p1, p2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    cr = np.cross(p1 - p0, p2 - p0)
    area = 0.5 * np.linalg.norm(cr, axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        nrm = cr / (2 * area[:, None])
    e = np.stack([np.linalg.norm(p1 - p0, axis=1), np.linalg.norm(p2 - p1, axis=1), np.linalg.norm(p0 - p2, axis=1)], axis=1)
    longest = e.max(axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        alt = 2 * area / longest
    vol = float(np.einsum('ij,ij->i', p0, np.cross(p1, p2)).sum() / 6.0)
    return dict(area=area, normal=nrm, edges=e, longest=longest, min_alt=alt, volume=vol,
                centroid=(p0 + p1 + p2) / 3.0)


def sat_overlap_2d(A, B, tol):
    """A, B: (n,3,2). True where the triangles overlap by more than tol on every separating axis."""
    ok = np.ones(len(A), dtype=bool)
    for T in (A, B):
        for k in range(3):
            ed = T[:, (k + 1) % 3] - T[:, k]
            ax = np.stack([-ed[:, 1], ed[:, 0]], axis=1)
            ln = np.linalg.norm(ax, axis=1)
            ln[ln == 0] = 1.0
            ax = ax / ln[:, None]
            pa = np.einsum('nkj,nj->nk', A, ax); pb = np.einsum('nkj,nj->nk', B, ax)
            sep = (pa.max(1) <= pb.min(1) + tol) | (pb.max(1) <= pa.min(1) + tol)
            ok &= ~sep
    return ok


def interval_on_line(P, d, proj, eps):
    """Intersection of triangles with a plane, as a [t0,t1] interval along the common line."""
    d = np.where(np.abs(d) < eps, 0.0, d)
    t0 = np.full(len(P), np.inf); t1 = np.full(len(P), -np.inf)
    for k in range(3):
        a, b = k, (k + 1) % 3
        da, db = d[:, a], d[:, b]
        cross = (da * db < 0)
        with np.errstate(invalid='ignore', divide='ignore'):
            t = proj[:, a] + (proj[:, b] - proj[:, a]) * da / (da - db)
        t = np.where(cross, t, np.nan)
        t0 = np.fmin(t0, t); t1 = np.fmax(t1, t)
        on = (da == 0)
        t0 = np.where(on, np.fmin(t0, proj[:, a]), t0); t1 = np.where(on, np.fmax(t1, proj[:, a]), t1)
    return t0, t1


def self_intersections(V, F, G):
    n = len(F)
    T = V[F]
    lo = T.min(axis=1); hi = T.max(axis=1)
    res = dict(candidate_pairs=0, crossing_pairs=0, deep_crossing_pairs=0, touching_pairs=0,
               coplanar_overlap_pairs=0, folded_edge_pairs=0, max_cross_depth_mm=0.0, examples=[])
    nrm = G['normal']
    valid = G['area'] > TOL['zero_area_mm2']
    chunk = 400
    for s in range(0, n, chunk):
        e = min(n, s + chunk)
        ov = np.ones((e - s, n), dtype=bool)
        for ax in range(3):
            ov &= (lo[s:e, ax][:, None] <= hi[None, :, ax]) & (lo[None, :, ax] <= hi[s:e, ax][:, None])
        ii, jj = np.nonzero(ov)
        ii = ii + s
        keep = jj > ii
        ii, jj = ii[keep], jj[keep]
        keep = valid[ii] & valid[jj]
        ii, jj = ii[keep], jj[keep]
        if not len(ii):
            continue
        res['candidate_pairs'] += int(len(ii))
        shared = (F[ii][:, :, None] == F[jj][:, None, :]).sum(axis=(1, 2))
        # folded pairs: share an edge and face each other in the same plane
        m2 = shared == 2
        if m2.any():
            dots = np.einsum('ij,ij->i', nrm[ii[m2]], nrm[jj[m2]])
            fold = dots < -1 + 1e-9
            res['folded_edge_pairs'] += int(fold.sum())
            for a, b in zip(ii[m2][fold][:3], jj[m2][fold][:3]):
                res['examples'].append(dict(kind='folded', at=np.round(G['centroid'][a], 3).tolist()))
        m = shared <= 1
        ii, jj = ii[m], jj[m]
        if not len(ii):
            continue
        A = T[ii]; B = T[jj]; nA = nrm[ii]; nB = nrm[jj]
        dA = np.einsum('nkj,nj->nk', A - B[:, :1], nB)
        dB = np.einsum('nkj,nj->nk', B - A[:, :1], nA)
        eps = TOL['plane_mm']
        sepA = (dA.min(1) > eps) | (dA.max(1) < -eps)
        sepB = (dB.min(1) > eps) | (dB.max(1) < -eps)
        cand = ~(sepA | sepB)
        copl = cand & (np.abs(dA).max(1) <= eps) & (np.abs(dB).max(1) <= eps)
        if copl.any():
            idx = np.nonzero(copl)[0]
            drop = np.argmax(np.abs(nA[idx]), axis=1)
            keep_ax = np.array([[1, 2], [0, 2], [0, 1]])[drop]
            A2 = np.take_along_axis(A[idx], keep_ax[:, None, :], axis=2)
            B2 = np.take_along_axis(B[idx], keep_ax[:, None, :], axis=2)
            hit = sat_overlap_2d(A2, B2, TOL['coplanar_sat_mm'])
            res['coplanar_overlap_pairs'] += int(hit.sum())
            for q in idx[hit][:3]:
                res['examples'].append(dict(kind='coplanar_overlap', at=np.round(G['centroid'][ii[q]], 3).tolist(),
                                            normals_dot=float(np.dot(nA[q], nB[q]))))
        gen = cand & ~copl
        if gen.any():
            idx = np.nonzero(gen)[0]
            D = np.cross(nA[idx], nB[idx])
            ln = np.linalg.norm(D, axis=1)
            good = ln > 1e-12
            idx = idx[good]; D = D[good] / ln[good][:, None]
            pA = np.einsum('nkj,nj->nk', A[idx], D); pB = np.einsum('nkj,nj->nk', B[idx], D)
            a0, a1 = interval_on_line(A[idx], dA[idx], pA, eps)
            b0, b1 = interval_on_line(B[idx], dB[idx], pB, eps)
            length = np.minimum(a1, b1) - np.maximum(a0, b0)
            hit = length > TOL['overlap_len_mm']
            strictA = (dA[idx].min(1) < -eps) & (dA[idx].max(1) > eps)
            strictB = (dB[idx].min(1) < -eps) & (dB[idx].max(1) > eps)
            crossing = hit & strictA & strictB
            touching = hit & ~crossing
            depth = np.minimum(np.minimum(-dA[idx].min(1), dA[idx].max(1)), np.minimum(-dB[idx].min(1), dB[idx].max(1)))
            res['crossing_pairs'] += int(crossing.sum())
            res['deep_crossing_pairs'] += int((crossing & (depth > TOL['deep_cross_mm'])).sum())
            res['touching_pairs'] += int(touching.sum())
            if crossing.any():
                res['max_cross_depth_mm'] = max(res['max_cross_depth_mm'], float(depth[crossing].max()))
            for q in np.nonzero(crossing)[0][:3]:
                res['examples'].append(dict(kind='crossing', depth_mm=float(depth[q]), length_mm=float(length[q]),
                                            at=np.round(G['centroid'][ii[idx[q]]], 3).tolist(),
                                            other=np.round(G['centroid'][jj[idx[q]]], 3).tolist()))
            for q in np.nonzero(touching)[0][:3]:
                res['examples'].append(dict(kind='touching', length_mm=float(length[q]),
                                            at=np.round(G['centroid'][ii[idx[q]]], 3).tolist(),
                                            other=np.round(G['centroid'][jj[idx[q]]], 3).tolist()))
    res['examples'] = res['examples'][:12]
    return res


def audit(path):
    s = read_binary_stl(path)
    r = dict(file=str(path), bytes=s['size'], facets=s['count'], size_matches_facet_count=bool(s['size_ok']),
             header=s['header'].split(b'\0')[0].decode('ascii', 'replace').strip(),
             nonzero_attribute_words=int((s['attr'] != 0).sum()),
             non_finite_values=int((~np.isfinite(s['tris'])).sum() + (~np.isfinite(s['normals'])).sum()))
    V, F = merge_exact(s['tris'])
    r['unique_vertices'] = int(len(V))
    deg_index = (F[:, 0] == F[:, 1]) | (F[:, 1] == F[:, 2]) | (F[:, 0] == F[:, 2])
    G = face_geometry(V, F)
    zero_area = G['area'] <= TOL['zero_area_mm2']
    r['degenerate_faces_repeated_vertex'] = int(deg_index.sum())
    r['degenerate_faces_zero_area'] = int(zero_area.sum())
    r['degenerate_examples'] = [np.round(G['centroid'][i], 4).tolist() for i in np.nonzero(zero_area)[0][:5]]
    sf = np.sort(F, axis=1)
    _, cnt = np.unique(sf, axis=0, return_counts=True)
    r['duplicate_faces'] = int((cnt > 1).sum())
    topo, labels = topology(V, F)
    r.update(topo)
    r['watertight'] = bool(topo['edges_with_1_face'] == 0 and topo['edges_with_more_than_2_faces'] == 0
                           and topo['boundary_directed_edges'] == 0)
    r['winding_consistent'] = bool(topo['directed_edges_used_twice'] == 0 and topo['boundary_directed_edges'] == 0)
    r['signed_volume_mm3'] = round(G['volume'], 4)
    r['area_mm2'] = round(float(G['area'].sum()), 4)
    r['bounds_mm'] = [np.round(V.min(0), 5).tolist(), np.round(V.max(0), 5).tolist()]
    r['extents_mm'] = np.round(V.max(0) - V.min(0), 5).tolist()
    # stored normals
    sn = s['normals']; snl = np.linalg.norm(sn, axis=1)
    ok = (snl > 0) & ~zero_area
    dots = np.einsum('ij,ij->i', sn[ok] / snl[ok][:, None], G['normal'][ok])
    r['stored_normals_zero'] = int((snl == 0).sum())
    r['stored_normals_flipped'] = int((dots < 0).sum())
    r['stored_normals_max_deviation_deg'] = float(np.degrees(np.arccos(np.clip(dots.min(), -1, 1)))) if len(dots) else None
    # slivers
    nz = ~zero_area
    alt = G['min_alt'][nz]; asp = G['longest'][nz] / alt
    r['shortest_edge_mm'] = float(G['edges'][nz].min())
    r['edges_shorter_than_0.01mm'] = int((G['edges'][nz] < 0.01).sum())
    r['faces_min_altitude_below_0.001mm'] = int((alt < 0.001).sum())
    r['faces_min_altitude_below_0.01mm'] = int((alt < 0.01).sum())
    r['faces_min_altitude_below_0.1mm'] = int((alt < 0.1).sum())
    r['smallest_altitude_mm'] = float(alt.min())
    r['largest_aspect_ratio'] = float(asp.max())
    worst = np.argsort(alt)[:5]
    idxnz = np.nonzero(nz)[0]
    r['sliver_examples'] = [dict(min_altitude_mm=float(alt[w]), longest_edge_mm=float(G['longest'][idxnz[w]]),
                                 at=np.round(G['centroid'][idxnz[w]], 3).tolist(),
                                 normal=np.round(G['normal'][idxnz[w]], 3).tolist()) for w in worst]
    tree = cKDTree(V)
    near = tree.query_pairs(TOL['near_vertex_mm'])
    r['unmerged_vertex_pairs_within_0.001mm'] = int(len(near))
    r['near_vertex_examples'] = [dict(a=np.round(V[i], 5).tolist(), b=np.round(V[j], 5).tolist(),
                                      gap_mm=float(np.linalg.norm(V[i] - V[j]))) for i, j in list(near)[:5]]
    r['self_intersection'] = self_intersections(V, F, G)
    try:
        from manifold3d import Manifold, Mesh
        m = Manifold(Mesh(np.asarray(V, dtype=np.float32), np.asarray(F, dtype=np.uint32)))
        r['manifold3d_status'] = str(m.status())
        r['manifold3d_volume_mm3'] = round(float(m.volume()), 4) if str(m.status()) == 'Error.NoError' else None
        r['manifold3d_genus'] = int(m.genus()) if str(m.status()) == 'Error.NoError' else None
        r['manifold3d_bodies'] = len(m.decompose()) if str(m.status()) == 'Error.NoError' else None
    except Exception as exc:  # report, do not hide
        r['manifold3d_status'] = 'not run: %r' % (exc,)
    return r


def main():
    out = Path(sys.argv[1])
    files = []
    for arg in sys.argv[2:]:
        p = Path(arg)
        files += sorted(p.glob('*.stl')) if p.is_dir() else [p]
    rows = [audit(f) for f in files]
    out.write_text(json.dumps(dict(tolerances=TOL, files=rows), indent=1), encoding='utf-8')
    cols = ['facets', 'unique_vertices', 'watertight', 'winding_consistent', 'bodies_by_shared_edges', 'genus_if_closed',
            'degenerate_faces_zero_area', 'duplicate_faces', 'non_manifold_vertices', 'unmerged_vertex_pairs_within_0.001mm',
            'faces_min_altitude_below_0.01mm', 'smallest_altitude_mm', 'largest_aspect_ratio', 'stored_normals_flipped']
    for r in rows:
        si = r['self_intersection']
        print(Path(r['file']).parent.name + '/' + Path(r['file']).name)
        print('   ' + ', '.join('%s=%s' % (c, (('%.5g' % r[c]) if isinstance(r[c], float) else r[c])) for c in cols))
        print('   size_ok=%s vol=%.3f area=%.2f extents=%s zmin=%.5f manifold3d=%s' % (
            r['size_matches_facet_count'], r['signed_volume_mm3'], r['area_mm2'], r['extents_mm'], r['bounds_mm'][0][2], r['manifold3d_status']))
        print('   self-intersection: candidates=%d crossing=%d (deep %d, max depth %.2e mm) touching=%d coplanar_overlap=%d folded=%d' % (
            si['candidate_pairs'], si['crossing_pairs'], si['deep_crossing_pairs'], si['max_cross_depth_mm'],
            si['touching_pairs'], si['coplanar_overlap_pairs'], si['folded_edge_pairs']))


if __name__ == '__main__':
    main()
