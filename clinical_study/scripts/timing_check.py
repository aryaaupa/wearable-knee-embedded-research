"""Exploratory 90-cycle timing diagnostic and separately calibrated ridge rerun.

Positive lag means the IMU feature occurs later: pair reference[t] with
IMU[t + lag]. Correlation maxima are candidate shifts, not proof of delay.
No raw inputs or outputs are published by this script; default output is
build/timing-check. The original benchmark and manifest remain untouched.
"""
import argparse
import hashlib
import itertools
import json
import platform
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "clinical_study"
SEED = 20261228
MAX_LAG = 40                 # 100 Hz ticks; exploratory +/- 400 ms
MIN_OVERLAP = 0.60
SPEEDS = ("Self_Selected_Speed", "Slow_Speed", "Fast_Speed")
LAGS50 = np.rint(np.array([0, .05, .1, .15, .2]) * 50).astype(int)


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def correlation(a, b):
    a = a - np.mean(a)
    b = b - np.mean(b)
    den = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / den) if den > 0 else float("nan")


def smooth_derivative(x):
    # Fixed symmetric 5-point smoothing, then centered first derivative.
    # This is an offline diagnostic; no real-time filter or clock fix.
    w = np.array([1, 2, 3, 2, 1], float) / 9
    return np.gradient(np.convolve(np.pad(x, 2, mode="edge"), w, mode="valid"))


def estimate_lag(imu, ref, method="norm", max_lag=MAX_LAG):
    a, b = np.asarray(imu, float), np.asarray(ref, float)
    if a.ndim != 1 or b.ndim != 1 or a.shape != b.shape or len(a) < 40:
        raise ValueError("Expected equal one-dimensional traces of at least 40 samples")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Nonfinite timing trace")
    if method == "derivative":
        a, b = smooth_derivative(a), smooth_derivative(b)
    elif method != "norm":
        raise ValueError("Unknown timing method")
    n = len(a)
    # Same reference support for every candidate prevents the optimizer
    # choosing a short, favorable fragment. Keep at least 60% and 40 ticks.
    cap = min(max_lag, (n - max(40, int(np.ceil(MIN_OVERLAP * n)))) // 2)
    ix = np.arange(cap, n - cap)
    scores = [(k, correlation(a[ix + k], b[ix])) for k in range(-cap, cap + 1)]
    valid = [(k, v) for k, v in scores if np.isfinite(v)]
    if not valid:
        raise ValueError("Constant or unusable timing trace")
    # deterministic tie break: prefer smallest absolute shift, then negative
    lag, peak = max(valid, key=lambda q: (q[1], -abs(q[0]), -q[0]))
    zero = dict(scores)[0]
    return {"lag_ticks_100hz": lag, "lag_ms": lag * 10, "peak_correlation": peak,
            "zero_correlation": float(zero) if np.isfinite(zero) else None,
            "search_limit_ms": cap * 10, "overlap_samples": len(ix),
            "at_search_boundary": abs(lag) == cap}


def pairwise_repeat_mean(lag_groups):
    return float(np.mean([abs(a-b) for group in lag_groups
                          for a,b in itertools.combinations(group, 2)]))


def repeatability(rows, repetitions=10000):
    # Within-person permutation preserves person-specific shift distributions
    # and the three cycles per speed; it only destroys speed grouping.
    matrix = []
    for s in range(1, 11):
        groups = [[r["norm"]["lag_ms"] for r in rows
                   if r["subject"] == s and r["speed"] == speed] for speed in SPEEDS]
        if any(len(g) != 3 for g in groups):
            raise ValueError("Expected three repetitions at each speed/person")
        matrix.append(groups)
    mat = np.asarray(matrix, float)
    def metric(v):
        return np.abs(v[..., [0, 0, 1]] - v[..., [1, 2, 2]]).mean()
    observed = float(metric(mat))
    rng = np.random.default_rng(SEED)
    null = np.empty(repetitions)
    for i in range(repetitions):
        permuted = np.stack([rng.permutation(g.ravel()).reshape(3, 3) for g in mat])
        null[i] = metric(permuted)
    return {"observed_mean_pairwise_abs_shift_difference_ms": observed,
            "permutation_mean_ms": float(null.mean()),
            "permutation_95_percent_range_ms": np.quantile(null, [.025,.975]).tolist(),
            "descriptive_one_sided_permutation_p": float((1+(null <= observed).sum())/(repetitions+1)),
            "permutations": repetitions, "unit": "within participant, shuffle speed labels",
            "warning": "Post-hoc diagnostic; not a confirmatory synchronization test."}


def collect():
    # Lazy imports keep pure numerical tests runnable without OpenSim/raw files.
    import opensim as osim
    from scipy.io import loadmat
    from scipy.signal import resample_poly
    from data_io import AXES, cycles, read_table, workspace_tables
    from opensim_audit import rotation
    from bone_calibration import body_angular_velocity

    inventory = json.loads((STUDY / "results/cycle_inventory.json").read_text())
    archives = {r["file"]:r for r in json.loads((STUDY/"results/download_manifest.json").read_text())
                if r["group"]=="locomotion"}
    wanted = {(int(r["subject"][1:]), r["path"]): r for r in inventory
              if r["path"].startswith("Level_Ground/Walking/")}
    if len(wanted) != 90:
        raise ValueError("Frozen cycle inventory does not contain 90 level-walking cycles")
    osim.Logger.setLevelString("Error")
    rows, sources = [], []
    for s in range(1, 11):
        person = f"P{s:02d}"
        base = ROOT / "data/locomotion" / person
        mat = base / f"{person}.mat"
        models = sorted(p for p in (base / "RawData/Level Ground").glob("*.osim")
                        if "sidestep" not in p.name.lower())
        if not mat.is_file() or len(models) != 1:
            raise FileNotFoundError(f"{person}: missing MAT or unique level-ground model; "
                                    "see TIMING_CHECK.md for source acquisition")
        source = {"subject":person,"mat_sha256":sha256(mat),"model_sha256":sha256(models[0])}
        archive = base.parent / f"{person}.zip"
        if archive.is_file():
            expected = archives[archive.name]
            actual = sha256(archive)
            if actual != expected["sha256"] or archive.stat().st_size != expected["bytes"]:
                raise ValueError(f"Archive checksum mismatch: {archive.name}")
            source["verified_archive_sha256"] = actual
        else:
            source["verified_archive_sha256"] = None
        sources.append(source)
        d = loadmat(mat, simplify_cells=True)
        pool = workspace_tables(d)
        model = osim.Model(str(models[0]))
        model.setUseVisualizer(False)
        state = model.initSystem()
        coords = model.getCoordinateSet()
        tibia = model.getBodySet().get("tibia_r")
        for path, cycle in cycles(d[person]["RightFoot_GaitCycle_Data"]):
            key = (s, "/".join(path))
            if key not in wanted:
                continue
            entry = wanted.pop(key)
            table = read_table(cycle["IK"], pool)
            t = np.asarray(table["time"], float)
            if not np.allclose(np.diff(t), .01, atol=1e-6):
                raise ValueError(f"Nonuniform reference clock: {key}")
            raw = np.column_stack([cycle["RightLeg_IMU"][a] for a in AXES]).astype(float)
            if hashlib.sha256(raw.tobytes()).hexdigest() != entry["imu_sha256"]:
                raise ValueError(f"Raw-cycle checksum mismatch: {key}")
            x100 = resample_poly(raw, 1, 20, axis=0)
            n = min(len(x100), len(t))
            if n != entry["n_paired_100hz"]:
                raise ValueError(f"Unexpected paired row count: {key}")
            x100 = x100[:n]
            rr = []
            for i in range(n):
                state.setTime(float(t[i]))
                for j in range(coords.getSize()):
                    coord = coords.get(j)
                    name = coord.getName()
                    val = table[name][i]
                    coord.setValue(state, float(val if name in ("pelvis_tx","pelvis_ty","pelvis_tz")
                                                else np.deg2rad(val)), False)
                model.realizePosition(state)
                rr.append(rotation(tibia, state))
            ref = np.linalg.norm(body_angular_velocity(np.asarray(rr), 100), axis=1)
            imu = np.linalg.norm(x100[1:-1, 3:], axis=1)
            # Existing original 100 -> 50 Hz offline preprocessing;
            # y50 uses exact grid of 100-Hz source rows and the original sign.
            x50 = resample_poly(x100, 1, 2, axis=0)
            y50 = -np.asarray(table["knee_angle_r"][:n:2], float)
            rows.append({"subject":s, "cycle":entry["cycle"], "speed":path[2],
                         "repeat":int(path[3]), "path":key[1],
                         "norm":estimate_lag(imu, ref, "norm"),
                         "derivative":estimate_lag(imu, ref, "derivative"),
                         "x50":x50, "y50":y50, "end_time_s":float(t[n-1]-t[0]),
                         "imu_norm":imu,"ref_norm":ref})
        print(f"{person}: reconstructed timing traces", flush=True)
    if wanted or len(rows) != 90:
        raise ValueError(f"Missing frozen cycles: {list(wanted)}")
    return rows, sources


def shift50(ms):
    return int(np.rint(ms / 20.0))


def paired_features(row, shifts):
    """Same target time and lag history support for every comparison."""
    x, y = row["x50"], row["y50"]
    ix = np.arange(len(y))
    keep = ((ix / 50 >= .2) & (ix / 50 <= row["end_time_s"] - .1))
    for shift in shifts:
        keep &= (ix + shift - LAGS50.max() >= 0) & (ix + shift < len(x))
    ix = ix[keep]
    if not len(ix):
        raise ValueError(f"No common eligible feature support: cycle {row['cycle']}")
    return [np.column_stack([x[ix + shift - lag] for lag in LAGS50])
            for shift in shifts], y[ix]


def evaluation(rows):
    """Exploratory comparison, held-out-person outer folds.

    First cycle per speed/person is reserved as a calibration observation.
    Global shift uses only training people's calibration cycles.
    Personalized shift uses held-out person's calibration cycle (not its test
    cycles); this is NOT zero-reference, unseen-person deployment.
    """
    from benchmark import fit_predict
    calibration = {}
    for subject in range(1, 11):
        for speed in SPEEDS:
            group = sorted([r for r in rows if r["subject"] == subject and r["speed"] == speed],
                           key=lambda r: r["repeat"])
            if len(group) != 3 or len({r["repeat"] for r in group}) != 3:
                raise ValueError("Calibration/test repeat structure differs")
            calibration[(subject, speed)] = group[0]
    eval_rows = [r for r in rows if r["cycle"] not in {v["cycle"] for v in calibration.values()}]
    results = []
    for holdout in range(1, 11):
        global_shift = {speed: shift50(np.median([calibration[(s,speed)]["norm"]["lag_ms"]
                         for s in range(1,11) if s != holdout])) for speed in SPEEDS}
        fold = {"subject":holdout,
                "global_training_only_shift_ms": {k:v*20 for k,v in global_shift.items()},
                "calibration_only_personal_shift_ms": {speed:shift50(calibration[(holdout,speed)]["norm"]["lag_ms"])*20
                                                        for speed in SPEEDS}}
        # Each protocol has its own matched baseline. In particular, the
        # no-held-out-reference branch must not use personalized calibration
        # to decide which target rows are evaluated.
        for method in ("training_only_shift","reference_calibrated_shift"):
            raw_features, corrected_features, ys, subjects = [], [], [], []
            for row in eval_rows:
                if method == "training_only_shift":
                    shift = global_shift[row["speed"]]
                else:
                    shift = shift50(calibration[(row["subject"],row["speed"])]["norm"]["lag_ms"])
                features, y = paired_features(row,[0,shift])
                raw_features.append(features[0])
                corrected_features.append(features[1])
                ys.extend(y)
                subjects.extend([row["subject"]]*len(y))
            y, group = np.asarray(ys), np.asarray(subjects)
            train, test = group != holdout, group == holdout
            protocol = {"test_samples":int(test.sum()),"train_samples":int(train.sum())}
            for name,features in (("uncorrected",raw_features),("corrected",corrected_features)):
                x = np.vstack(features)
                pred,meta,_ = fit_predict(x[train],y[train],group[train],x[test],"ridge")
                protocol[name] = {"rmse_deg":float(np.sqrt(np.mean((pred-y[test])**2))),**meta}
            fold[method] = protocol
        results.append(fold)
        print(f"P{holdout:02d}: matched-support held-out evaluation complete",flush=True)
    rng = np.random.default_rng(SEED)
    bootstrap = rng.integers(0,10,size=(10000,10))
    summaries = {}
    for method in ("training_only_shift","reference_calibrated_shift"):
        base = np.array([r[method]["uncorrected"]["rmse_deg"] for r in results])
        corrected = np.array([r[method]["corrected"]["rmse_deg"] for r in results])
        improvement = base-corrected
        summaries[method] = {"uncorrected_mean_rmse_deg":float(base.mean()),
                             "corrected_mean_rmse_deg":float(corrected.mean()),
                             "mean_paired_improvement_deg":float(improvement.mean()),
                             "descriptive_participant_bootstrap_95_percent_interval_deg":
                                 np.quantile(improvement[bootstrap].mean(axis=1),[.025,.975]).tolist(),
                             "participants_improved":int((improvement>0).sum())}
    return {"calibration_cycles":30,"evaluation_cycles":60,
            "calibration_cycle_ids":sorted(r["cycle"] for r in calibration.values()),
            "paired_same_support_within_protocol":True, "folds":results,"summary":summaries,
            "limitations":"Retrospective 10-person analysis; reference-calibrated branch uses separate subject-specific reference cycles. Positive lag may require future samples; neither a physical clock repair nor real-time inference."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT/"build/timing-check/timing_report.json")
    parser.add_argument("--diagnostic-only", action="store_true")
    args = parser.parse_args()
    rows, sources = collect()
    diagnostic = [{k:v for k,v in r.items() if k not in
                   ("x50","y50","end_time_s","imu_norm","ref_norm")} for r in rows]
    def agreement_records(data):
        agreements = []
        for s in range(1,11):
            a = [r["norm"]["lag_ms"] for r in data if r["subject"] == s]
            b = [r["derivative"]["lag_ms"] for r in data if r["subject"] == s]
            agreements.append({"subject":s,"norm_median_ms":float(np.median(a)),
                               "derivative_median_ms":float(np.median(b)),
                               "absolute_median_difference_ms":float(abs(np.median(a)-np.median(b)))})
        return agreements
    agreements = agreement_records(diagnostic)
    # Secondary diagnostic: equalize the candidate search range within each
    # person, since speed-dependent cycle lengths can affect variable caps.
    # This is a post-hoc sensitivity check, not a separate confirmatory test.
    common_cap = {s:min(r["norm"]["search_limit_ms"]//10
                        for r in diagnostic if r["subject"]==s) for s in range(1,11)}
    common = []
    for r, base in zip(rows,diagnostic):
        cap = common_cap[r["subject"]]
        common.append({**base,
                       "norm":estimate_lag(r["imu_norm"],r["ref_norm"],"norm",cap),
                       "derivative":estimate_lag(r["imu_norm"],r["ref_norm"],"derivative",cap)})
    common_agreement = agreement_records(common)
    import scipy, sklearn, opensim
    result = {"environment":{"python":platform.python_version(),"numpy":np.__version__,
                             "scipy":scipy.__version__,"sklearn":sklearn.__version__,
                             "opensim":opensim.GetVersion()},
              "evidence_class":"post-hoc timing diagnostic, not causal delay identification",
              "source_dataset_doi":"10.1038/s41597-023-02679-x",
              "figshare_doi":"10.6084/m9.figshare.22227337.v2",
              "max_lag_ms":MAX_LAG*10,"minimum_overlap_fraction":MIN_OVERLAP,
              "cycles":len(rows),"sources":sources,"cycle_estimates":diagnostic,
              "within_subject_speed_repeatability":repeatability(diagnostic),
              "method_comparison":agreements,
              "norm_boundary_cycle_count":sum(r["norm"]["at_search_boundary"] for r in diagnostic),
              "derivative_boundary_cycle_count":sum(r["derivative"]["at_search_boundary"] for r in diagnostic),
              "fixed_within_person_search_range_sensitivity":{
                  "person_search_limit_ms":{str(k):v*10 for k,v in common_cap.items()},
                  "repeatability":repeatability(common),
                  "method_comparison":common_agreement,
                  "median_agreement_within_50ms_count":sum(r["absolute_median_difference_ms"]<=50 for r in common_agreement),
                  "norm_boundary_cycle_count":sum(r["norm"]["at_search_boundary"] for r in common),
                  "cycle_estimates":common},
              "median_agreement_within_50ms_count":sum(r["absolute_median_difference_ms"]<=50 for r in agreements),
              "limitations":"Two criteria on the same traces, not independent reference modalities; maximization can exploit gait periodicity or preprocessing errors. No physical cause established."}
    if not args.diagnostic_only:
        result["matched_support_ridge_evaluation"] = evaluation(rows)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("Wrote", args.output,flush=True)


if __name__ == "__main__":
    main()
