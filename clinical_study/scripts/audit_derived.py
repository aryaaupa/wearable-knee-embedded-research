"""Post-hoc consistency audit of shipped derived outputs (no raw-data rerun)."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

STUDY = Path(__file__).resolve().parents[1]
RESULTS = STUDY / "results"
METHODS = ["mean", "ridge", "boosting"]
TARGETS = ["flexion_deg", "net_torque_Nm_kg"]
SUBJECTS = list(range(1, 11))
KEYS = ["subject", "cycle", "time", "task", "target"]
SOURCES = [
    "primary_predictions.parquet", "participant_metrics.csv", "cycle_inventory.json",
    "physical_pairing_traces.csv", "physical_pairing.json",
    "positive_control_trials.csv", "positive_control_participants.csv",
    "positive_control_summary.json",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, recorded, label):
    require(np.allclose(actual, recorded, rtol=1e-10, atol=1e-10),
            f"Recomputed {label} differs from published value")


def audit_primary(pred, metrics, inventory):
    require(not pred.isna().any().any(), "Missing prediction fields")
    require(np.isfinite(pred[["time", "reference", "prediction"]]).all().all(),
            "Non-finite prediction fields")
    require(set(pred.method) == set(METHODS), "Unexpected model methods")
    require(set(pred.target) == set(TARGETS), "Unexpected targets")
    require(set(pred.subject) == set(SUBJECTS), "Unexpected participants")
    require(not pred.duplicated(KEYS + ["method"]).any(), "Duplicate prediction key")
    groups = pred.groupby(KEYS, sort=False)
    require((groups.size() == len(METHODS)).all(), "Incomplete paired predictions")
    require((groups.reference.nunique() == 1).all(), "Reference differs among methods")
    # Exactly one observed reference for each target at every participant/cycle/tick.
    require((pred.groupby(KEYS[:-1], sort=False).size() == 6).all(),
            "Incomplete target pairing")
    require((pred.time >= .2).all(), "Prediction before history warm-up")
    close(pred.time * 50, np.rint(pred.time * 50), "50 Hz time grid")

    inv = pd.DataFrame(inventory)
    require(not inv.cycle.duplicated().any(), "Duplicate inventory cycle")
    observed = pred[["cycle", "subject", "task"]].drop_duplicates()
    require(len(observed) == len(inv), "Prediction/inventory cycle count mismatch")
    joined = observed.merge(inv, on="cycle", validate="one_to_one")
    require(len(joined) == len(inv), "Prediction/inventory cycle IDs differ")
    require((joined.subject_x == joined.subject_y.str[1:].astype(int)).all(),
            "Cycle-to-participant mismatch")
    require((joined.task == joined.path.str.split("/").str[0]).all(),
            "Cycle-to-task mismatch")
    # Check that each cycle's times are contiguous and inside the documented
    # crop. Floating reference endpoints can differ by one nominal tick.
    ticks = pred[KEYS[:-1]].drop_duplicates()
    for cycle, group in ticks.groupby("cycle"):
        time = np.sort(group.time.to_numpy())
        close(np.diff(time), .02, f"cycle {cycle} consecutive timestamps")
        close(time[0], .2, f"cycle {cycle} first timestamp")
        n = inv.loc[inv.cycle == cycle, "n_paired_100hz"].iloc[0]
        end = (n - 1) / 100 - .1
        require(end - .020000001 <= time[-1] <= end + 1e-9,
                f"cycle {cycle} end outside crop")

    published = metrics.loc[
        (metrics.experiment == "primary") & (metrics.rate == 50)
        & (metrics.config == "all")
    ].set_index(["subject", "method", "target"], verify_integrity=True)
    require(len(published) == 60, "Expected 60 published primary metric rows")
    recomputed = []
    for key, group in pred.groupby(["subject", "method", "target"]):
        y, p = group.reference.to_numpy(), group.prediction.to_numpy()
        e = p - y
        den = np.sum((y - y.mean()) ** 2)
        require(den > 0, f"Undefined R2 for {key}")
        result = dict(rmse=float(np.sqrt(np.mean(e**2))),
                      mae=float(np.mean(np.abs(e))),
                      r2=float(1 - np.sum(e**2) / den), samples=len(y))
        for name, val in result.items():
            close(val, published.loc[key, name], f"{key} {name}")
        if key[1] == "mean":
            require(np.unique(p).size == 1, "Mean baseline is not constant")
        recomputed.append(dict(zip(["subject", "method", "target"], key), **result))
    q = pd.DataFrame(recomputed)
    contrasts = []
    for target in TARGETS:
        wide = q.loc[q.target == target].pivot(
            index="subject", columns="method", values="rmse")
        for model in ("ridge", "boosting"):
            delta = (wide[model] - wide["mean"]).to_numpy()
            # Delete exactly one participant, not one time sample.
            leave_one = (delta.sum() - delta) / (len(delta) - 1)
            contrasts.append({
                "target": target, "model": model, "comparator": "mean",
                "participant_mean_rmse_model": float(wide[model].mean()),
                "participant_mean_rmse_baseline": float(wide["mean"].mean()),
                "mean_paired_rmse_difference": float(delta.mean()),
                "participants_lower_rmse": int((delta < 0).sum()),
                "participants_higher_rmse": int((delta > 0).sum()),
                "participants_equal_rmse": int((delta == 0).sum()),
                "leave_one_participant_out_difference_range":
                    [float(leave_one.min()), float(leave_one.max())],
                "participant_differences": [
                    {"subject": int(s), "model_minus_mean_rmse": float(d)}
                    for s, d in zip(wide.index, delta)
                ],
            })
    return {
        "prediction_rows": len(pred),
        "unique_participant_cycle_time_keys": len(ticks),
        "participants": len(SUBJECTS),
        "cycles": len(observed),
        "metric_rows_recomputed": len(recomputed),
        "paired_baseline_contrasts": contrasts,
    }


def audit_pairing(traces, prior, control, control_participants, summary):
    require(not traces.isna().any().any(), "Missing primary pairing fields")
    require(not traces.duplicated(["subject", "sample"]).any(),
            "Duplicate primary trace sample")
    require(set(traces.subject) == {f"P{s:02d}" for s in SUBJECTS},
            "Unexpected primary pairing participants")
    correlations = []
    prior_map = {row["subject"]: row for row in prior}
    require(len(prior) == len(prior_map) == 10, "Unexpected pairing summary rows")
    for subject, group in traces.groupby("subject"):
        require(np.array_equal(np.sort(group["sample"]), np.arange(len(group))),
                "Trace sample discontinuity")
        a, b = group.gyro_native_norm.to_numpy(), group.IK_tibia_angular_speed_rad_s.to_numpy()
        require(np.isfinite(a).all() and np.isfinite(b).all(), "Nonfinite trace")
        corr = float(np.corrcoef(a, b)[0, 1])
        close(corr, prior_map[subject]["norm_correlation_zero_lag"], "primary correlation")
        close(len(group), prior_map[subject]["samples"], "primary trace count")
        correlations.append(corr)
    require(not control.isna().any().any(), "Missing control fields")
    require(not control.duplicated(["subject", "day", "trial"]).any(),
            "Duplicate positive-control trial")
    require(control.norm_correlation_zero_lag.between(-1, 1).all(),
            "Invalid positive-control correlation")
    require((control.samples > 0).all(), "Invalid positive-control sample count")
    by_subject = control.groupby("subject").norm_correlation_zero_lag.mean()
    recorded = control_participants.set_index("subject", verify_integrity=True).sort_index()
    require(by_subject.index.equals(recorded.index), "Control participant IDs differ")
    close(by_subject, recorded.mean_zero_lag_correlation, "control participant means")
    close(by_subject.mean(), summary["participant_mean_correlation"]["mean"],
          "control grand mean")
    require(len(control) == summary["included_trials"] and len(by_subject) == summary["participants"],
            "Control summary counts differ")
    return {
        "primary_participants": len(correlations),
        "primary_mean_zero_lag_correlation": float(np.mean(correlations)),
        "primary_range": [float(min(correlations)), float(max(correlations))],
        "positive_control_participants": len(by_subject),
        "positive_control_trials": len(control),
        "positive_control_mean_participant_correlation": float(by_subject.mean()),
        "interpretation": (
            "Recomputes saved primary traces and aggregates saved control trial "
            "correlations. No raw marker reconstruction, synchronization inference, "
            "cross-dataset statistical comparison or clinical validation."
        ),
    }


def run():
    def read(name):
        return json.loads((RESULTS / name).read_text())

    primary = audit_primary(pd.read_parquet(RESULTS / SOURCES[0]),
                            pd.read_csv(RESULTS / SOURCES[1]), read(SOURCES[2]))
    pairing = audit_pairing(pd.read_csv(RESULTS / SOURCES[3]), read(SOURCES[4]),
                            pd.read_csv(RESULTS / SOURCES[5]),
                            pd.read_csv(RESULTS / SOURCES[6]), read(SOURCES[7]))
    return {
        "evidence_class": "post-hoc derived-artifact audit; provisional primary pairing",
        "limitations": (
            "Does not refit models, verify fold training inputs, establish physical "
            "alignment, or validate performance. Contrasts are descriptive; "
            "overlapping training folds and ten participants preclude treating "
            "samples as independent replicates. No model selection or new claims."
        ),
        "source_sha256": {
            name: hashlib.sha256((RESULTS / name).read_bytes()).hexdigest()
            for name in SOURCES
        },
        "primary": primary,
        "reference_diagnostic": pairing,
    }


def verify(actual, saved, path="root"):
    """Compare exact structure/strings and platform-tolerant floating values."""
    if isinstance(actual, dict):
        require(isinstance(saved, dict) and actual.keys() == saved.keys(),
                f"Keys differ: {path}")
        for key in actual:
            verify(actual[key], saved[key], path + "." + key)
    elif isinstance(actual, list):
        require(isinstance(saved, list) and len(actual) == len(saved),
                f"List length differs: {path}")
        for i, value in enumerate(actual):
            verify(value, saved[i], f"{path}[{i}]")
    elif isinstance(actual, float):
        close(actual, saved, path)
    else:
        require(actual == saved, f"Recorded value differs: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--write", action="store_true", help="Write new audit receipt")
    options.add_argument("--check", action="store_true", help="Verify existing receipt")
    args = parser.parse_args()
    result = run()
    path = RESULTS / "derived_audit.json"
    if args.write:
        path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    elif args.check:
        verify(result, json.loads(path.read_text()))
        print("Derived audit verified against committed receipt.")
    else:
        print(json.dumps(result, indent=2, allow_nan=False))
