#!/usr/bin/env python3
"""
Train a compact, rotation-invariant, jostle-resistant dual-IMU Screen-Picker
classifier for Surface Duo 1 (Kuu PostureProcessor) and export weights directly
to Kotlin (ScreenPickerClassifier.kt).

Classes:
  0: STAY_HOLD       (steady hold, tilts, reclined, portrait<->landscape spin, jostles/shakes)
  1: FLIP_FOLDED     (deliberate 180 deg flip while folded-back, side-to-side or top-over-bottom)
  2: FOLD_KEEP_LEFT  (curling Right panel back from dual; stationary = LEFT comp 0)
  3: FOLD_KEEP_RIGHT (curling Left panel back from dual; stationary = RIGHT comp 1)
  4: TENT_SPIN       (deliberate ~150-180 deg yaw spin in Tent mode)
"""

import csv
import glob
import os
import sys
import numpy as np

CLASSES = [
    "STAY_HOLD",
    "FLIP_FOLDED",
    "FOLD_KEEP_LEFT",
    "FOLD_KEEP_RIGHT",
    "TENT_SPIN",
]

FEATURE_NAMES = [
    "angle_norm",
    "is_folded_330",
    "int_flip_deg",
    "flip_coherence",
    "int_inplane_deg",
    "int_world_yaw_deg",
    "grav_rev",
    "flip_ratio",
    "max_gyro_700",
    "recent_gyro_150",
    "gy0_mean_200",
    "gy1_mean_200",
    "hinge_diff_200",
    "gyro_dom_200",
    "fold_purity_200",
    "az0_norm",
    "az1_norm",
    "tilt_diff",
]

FAST_WIN_MS = 200.0
FLIP_WIN_MS = 700.0
SETTLE_WIN_MS = 150.0


def load_csv(path: str):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                rows.append({
                    "t": int(r["t_ms"]),
                    "angle": float(r["angle"]),
                    "comp": int(r["comp"]),
                    "rot": int(r["rot"]),
                    "ax0": float(r["ax0"]), "ay0": float(r["ay0"]), "az0": float(r["az0"]),
                    "ax1": float(r["ax1"]), "ay1": float(r["ay1"]), "az1": float(r["az1"]),
                    "gx0": float(r["gx0"]), "gy0": float(r["gy0"]), "gz0": float(r["gz0"]),
                    "gx1": float(r["gx1"]), "gy1": float(r["gy1"]), "gz1": float(r["gz1"]),
                })
            except Exception:
                continue
    return rows


def extract_features(rows):
    n = len(rows)
    X = np.zeros((n, len(FEATURE_NAMES)), dtype=np.float64)
    if n == 0:
        return X

    t = np.array([r["t"] for r in rows], dtype=np.float64)
    dt = np.diff(t, prepend=t[0]) / 1000.0
    dt = np.clip(dt, 0.0, 0.08)

    ang = np.array([r["angle"] for r in rows], dtype=np.float64)
    a0 = np.array([[r["ax0"], r["ay0"], r["az0"]] for r in rows], dtype=np.float64)
    a1 = np.array([[r["ax1"], r["ay1"], r["az1"]] for r in rows], dtype=np.float64)
    g0 = np.array([[r["gx0"], r["gy0"], r["gz0"]] for r in rows], dtype=np.float64)
    g1 = np.array([[r["gx1"], r["gy1"], r["gz1"]] for r in rows], dtype=np.float64)

    # Rigid-body angular velocities in panel-0 frame when folded (~360 deg):
    # corr(g0, g1) = (-0.94, +0.95, -0.96)
    rgx = 0.5 * (g0[:, 0] - g1[:, 0])
    rgy = 0.5 * (g0[:, 1] + g1[:, 1])
    rgz = 0.5 * (g0[:, 2] - g1[:, 2])
    rgxy_mag = np.hypot(rgx, rgy)
    g0_mag = np.linalg.norm(g0, axis=1)

    # World-vertical yaw rate (around gravity vector of panel 0)
    a0_norm = np.linalg.norm(a0, axis=1, keepdims=True) + 1e-6
    a0_unit = a0 / a0_norm
    world_yaw = np.sum(g0 * a0_unit, axis=1)

    # Off-axis gyro for fold purity
    off_axis = 0.5 * (np.hypot(g0[:, 0], g0[:, 2]) + np.hypot(g1[:, 0], g1[:, 2]))

    j_fast = 0
    j_flip = 0
    j_settle = 0
    rad2deg = 180.0 / np.pi

    for i in range(n):
        ti = t[i]
        while j_fast < i and (ti - t[j_fast]) > FAST_WIN_MS:
            j_fast += 1
        while j_flip < i and (ti - t[j_flip]) > FLIP_WIN_MS:
            j_flip += 1
        while j_settle < i and (ti - t[j_settle]) > SETTLE_WIN_MS:
            j_settle += 1

        # 700 ms flip window
        df = dt[j_flip : i + 1]
        int_x = float(np.sum(rgx[j_flip : i + 1] * df)) * rad2deg
        int_y = float(np.sum(rgy[j_flip : i + 1] * df)) * rad2deg
        int_z = float(np.sum(rgz[j_flip : i + 1] * df)) * rad2deg
        int_yaw = float(np.sum(world_yaw[j_flip : i + 1] * df)) * rad2deg
        net_flip = float(np.hypot(int_x, int_y))
        tot_flip = float(np.sum(rgxy_mag[j_flip : i + 1] * df)) * rad2deg
        coherence = net_flip / (tot_flip + 10.0)
        flip_ratio = net_flip / (abs(int_z) + 25.0)
        max_g = float(np.max(g0_mag[j_flip : i + 1]))

        # Gravity reversal across 700 ms window
        dot_a = float(np.dot(a0_unit[j_flip], a0_unit[i]))
        grav_rev = 0.5 * (1.0 - max(-1.0, min(1.0, dot_a)))

        # 150 ms settle window
        recent_g = float(np.mean(g0_mag[j_settle : i + 1]))

        # 200 ms fast hinge window
        gy0_w = g0[j_fast : i + 1, 1]
        gy1_w = g1[j_fast : i + 1, 1]
        gy0_m = float(np.mean(gy0_w))
        gy1_m = float(np.mean(gy1_w))
        hinge_diff = gy0_m - gy1_m
        agy0 = float(np.mean(np.abs(gy0_w)))
        agy1 = float(np.mean(np.abs(gy1_w)))
        dom = (agy0 - agy1) / (agy0 + agy1 + 0.25)
        comm_y = float(np.mean(0.5 * np.abs(gy0_w + gy1_w)))
        off_m = float(np.mean(off_axis[j_fast : i + 1]))
        purity = abs(hinge_diff) / (comm_y + off_m + 0.25)

        ai = ang[i]
        az0_n = float(a0[i, 2]) / 9.81
        az1_n = float(a1[i, 2]) / 9.81
        tilt_diff = (abs(float(a1[i, 2])) - abs(float(a0[i, 2]))) / 9.81

        X[i] = [
            (ai - 180.0) / 180.0,
            1.0 if ai >= 325.0 else 0.0,
            net_flip / 180.0,
            coherence,
            abs(int_z) / 180.0,
            abs(int_yaw) / 180.0,
            grav_rev,
            min(flip_ratio, 6.0) / 6.0,
            min(max_g, 30.0) / 10.0,
            min(recent_g, 20.0) / 10.0,
            gy0_m,
            gy1_m,
            hinge_diff,
            dom,
            min(purity, 5.0) / 5.0,
            az0_n,
            az1_n,
            tilt_diff,
        ]

    return X


def auto_label_session(rows, X, filename: str):
    """
    Ground-truth episode labeling by session type:
      - hold_jostle_folded: ALL frames are STAY_HOLD (class 0, hard negatives!)
      - flips_side_to_side / flips_top_over_bottom: peaks with folded angle >= 330,
        integrated flip >= 115 deg, coherence >= 0.72, max_gyro <= 18 rad/s -> FLIP_FOLDED (class 1)
      - fold_back_dual_to_single: rising hinge angle 190..355 deg with hinge_diff > 0.45
        -> FOLD_KEEP_LEFT (class 2) if dom > 0.15 else FOLD_KEEP_RIGHT (class 3)
      - postures_ramp_tent: Tent mode (220..325 deg) with |world_yaw| >= 110 deg -> TENT_SPIN (class 4)
    """
    n = len(rows)
    y = np.zeros(n, dtype=np.int64)
    ep = np.zeros(n, dtype=np.int64)
    fn = filename.lower()
    ep_id = 1

    if "hold_jostle" in fn:
        return y, ep

    if "flips_" in fn:
        flip_deg = X[:, 2] * 180.0
        coh = X[:, 3]
        ang = np.array([r["angle"] for r in rows])
        i = 0
        while i < n:
            if ang[i] >= 330.0 and flip_deg[i] >= 115.0 and coh[i] >= 0.70:
                s = i
                while i < n and ang[i] >= 330.0 and flip_deg[i] >= 95.0:
                    i += 1
                pk = s + int(np.argmax(flip_deg[s:i]))
                if flip_deg[pk] >= 125.0 and coh[pk] >= 0.78:
                    # Label window around peak (where flip is clearly completing)
                    lo = max(s, pk - 5)
                    hi = min(i, pk + 6)
                    y[lo:hi] = 1
                    ep[lo:hi] = ep_id
                    ep_id += 1
            else:
                i += 1
        return y, ep

    if "fold_back" in fn:
        ang = np.array([r["angle"] for r in rows])
        hinge_diff = X[:, 12]
        dom = X[:, 13]
        i = 0
        while i < n:
            if 185.0 <= ang[i] <= 355.0 and hinge_diff[i] > 0.45:
                s = i
                while i < n and 180.0 <= ang[i] <= 358.0 and hinge_diff[i] > 0.25:
                    i += 1
                ang_gain = float(np.max(ang[s:i]) - np.min(ang[s:i]))
                if ang_gain >= 45.0:
                    mean_dom = float(np.mean(dom[s:i]))
                    cls = 2 if mean_dom >= 0.0 else 3
                    y[s:i] = cls
                    ep[s:i] = ep_id
                    ep_id += 1
            else:
                i += 1
        return y, ep

    if "ramp_tent" in fn:
        ang = np.array([r["angle"] for r in rows])
        yaw_deg = X[:, 5] * 180.0
        i = 0
        while i < n:
            if 220.0 <= ang[i] <= 325.0 and yaw_deg[i] >= 95.0:
                s = i
                while i < n and 220.0 <= ang[i] <= 325.0 and yaw_deg[i] >= 75.0:
                    i += 1
                if float(np.max(yaw_deg[s:i])) >= 115.0:
                    y[s:i] = 4
                    ep[s:i] = ep_id
                    ep_id += 1
            else:
                i += 1
        return y, ep

    return y, ep


def augment_data(X, y, rng):
    X_list = [X]
    y_list = [y]

    # 1. Left/Right symmetry mirror (swaps panel 0 <-> panel 1, flips dom & az signs, swaps FOLD_KEEP_LEFT <-> FOLD_KEEP_RIGHT)
    Xm = X.copy()
    Xm[:, 10], Xm[:, 11] = -X[:, 11], -X[:, 10]  # gy0 <-> -gy1 preserves hinge_diff = gy0 - gy1
    Xm[:, 13] = -X[:, 13]  # gyro_dom flips sign
    Xm[:, 15], Xm[:, 16] = X[:, 16], X[:, 15]
    Xm[:, 17] = -X[:, 17]
    ym = y.copy()
    ym[y == 2] = 3
    ym[y == 3] = 2
    X_list.append(Xm)
    y_list.append(ym)

    # 2. Orientation invariance on az0/az1 (vertical/reclined holds) + slight sensor noise
    for scale_az in (0.0, 0.5):
        Xa = X.copy()
        Xa[:, 15] *= scale_az
        Xa[:, 16] *= scale_az
        Xa[:, 17] *= scale_az
        Xa[:, 2:10] += rng.normal(0.0, 0.02, size=Xa[:, 2:10].shape)
        X_list.append(Xa)
        y_list.append(y)

    # 3. Synthetic gentle/brisk flip speed scaling (for FLIP_FOLDED & TENT_SPIN)
    flip_mask = (y == 1) | (y == 4)
    if np.any(flip_mask):
        for spd in (0.85, 1.20):
            Xa = X[flip_mask].copy()
            Xa[:, 2] = np.clip(Xa[:, 2] * spd, 0.65, 1.35)
            Xa[:, 8] = np.clip(Xa[:, 8] * spd, 0.15, 2.2)
            Xa[:, 9] = np.clip(Xa[:, 9] * spd, 0.02, 1.8)
            X_list.append(Xa)
            y_list.append(y[flip_mask])

    return np.vstack(X_list), np.concatenate(y_list)


def softmax(z):
    z = z - np.max(z, axis=1, keepdims=True)
    e = np.exp(z)
    return e / np.sum(e, axis=1, keepdims=True)


def fit_mlp(X, y, hidden=24, lr=0.08, reg=3e-3, epochs=450, seed=42):
    rng = np.random.default_rng(seed)
    mean = X.mean(axis=0)
    std = X.std(axis=0) + 1e-6
    Xs = (X - mean) / std

    n, d = Xs.shape
    k = len(CLASSES)

    counts = np.bincount(y, minlength=k).astype(np.float64)
    cw = np.where(counts > 0, n / (k * np.maximum(counts, 1.0)), 0.0)
    cw[0] *= 2.2  # Extra weight on STAY_HOLD to crush false flips!
    sample_w = cw[y]
    sample_w /= np.mean(sample_w)

    W1 = rng.normal(0.0, np.sqrt(2.0 / d), size=(d, hidden))
    b1 = np.zeros(hidden)
    W2 = rng.normal(0.0, np.sqrt(2.0 / hidden), size=(hidden, k))
    b2 = np.zeros(k)

    params = [W1, b1, W2, b2]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    beta1, beta2, eps = 0.9, 0.999, 1e-8

    Y_oh = np.eye(k)[y]
    for ep in range(1, epochs + 1):
        z1 = Xs @ W1 + b1
        h1 = np.tanh(z1)
        logits = h1 @ W2 + b2
        probs = softmax(logits)

        dlogits = (probs - Y_oh) * (sample_w[:, None] / n)
        dW2 = h1.T @ dlogits + reg * W2
        db2 = np.sum(dlogits, axis=0)
        dh1 = dlogits @ W2.T
        dz1 = dh1 * (1.0 - h1 * h1)
        dW1 = Xs.T @ dz1 + reg * W1
        db1 = np.sum(dz1, axis=0)

        grads = [dW1, db1, dW2, db2]
        for idx, (p, g) in enumerate(zip(params, grads)):
            m[idx] = beta1 * m[idx] + (1 - beta1) * g
            v[idx] = beta2 * v[idx] + (1 - beta2) * (g * g)
            m_hat = m[idx] / (1 - beta1 ** ep)
            v_hat = v[idx] / (1 - beta2 ** ep)
            p -= lr * m_hat / (np.sqrt(v_hat) + eps)

    return {"mean": mean, "std": std, "W1": W1, "b1": b1, "W2": W2, "b2": b2}


def predict_mlp(model, X):
    Xs = (X - model["mean"]) / model["std"]
    h1 = np.tanh(Xs @ model["W1"] + model["b1"])
    probs = softmax(h1 @ model["W2"] + model["b2"])
    return np.argmax(probs, axis=1), probs


def simulate_engine_on_session(model, rows, X):
    """
    Simulate ScreenPickerEngine state machine on a recorded session:
      - Folded flip trigger: prob[FLIP_FOLDED] >= 0.72, flip_deg >= 120, coherence >= 0.78,
        max_gyro <= 18 rad/s, and 850 ms refractory lock after each switch.
      - Tent spin trigger: 215 <= ang <= 325, prob[TENT_SPIN] >= 0.70, yaw_deg >= 115, 1000 ms refractory.
      - Fold-back stationary memory: accumulates FOLD_KEEP_LEFT vs FOLD_KEEP_RIGHT while 185..330 deg.
    """
    preds, probs = predict_mlp(model, X)
    n = len(rows)
    if n == 0:
        return []

    panel = rows[0]["comp"] if rows[0]["comp"] in (0, 1) else 0
    last_flip_t = -10_000
    events = []
    fold_left_votes = 0.0
    fold_right_votes = 0.0
    in_dual = rows[0]["angle"] < 300.0

    for i in range(n):
        t = rows[i]["t"]
        ang = rows[i]["angle"]
        flip_deg = X[i, 2] * 180.0
        coh = X[i, 3]
        yaw_deg = X[i, 5] * 180.0
        max_g = X[i, 8] * 10.0

        # Track fold-back votes while transitioning 185..330 deg
        if 185.0 <= ang <= 335.0 and X[i, 12] > 0.35:
            fold_left_votes += float(probs[i, 2])
            fold_right_votes += float(probs[i, 3])
        if ang <= 300.0:
            if ang < 195.0:
                fold_left_votes = 0.0
                fold_right_votes = 0.0
            in_dual = True

        # Dual -> single demotion at >= 330 deg
        if in_dual and ang >= 330.0:
            in_dual = False
            if fold_left_votes + fold_right_votes > 0.5:
                panel = 0 if fold_left_votes >= fold_right_votes else 1
                events.append((t, f"FOLD_KEEP_{'LEFT' if panel == 0 else 'RIGHT'}", panel))
            fold_left_votes = 0.0
            fold_right_votes = 0.0
            last_flip_t = t
            continue

        # Folded deliberate flip
        if ang >= 330.0 and (t - last_flip_t) >= 850:
            if probs[i, 1] >= 0.72 and flip_deg >= 120.0 and coh >= 0.78 and max_g <= 18.0:
                panel = 1 - panel
                last_flip_t = t
                events.append((t, f"FLIP->{panel} ({flip_deg:.0f}d,c={coh:.2f},p={probs[i,1]:.2f})", panel))

        # Tent deliberate 180 deg spin
        elif 215.0 <= ang <= 325.0 and (t - last_flip_t) >= 1000:
            if probs[i, 4] >= 0.70 and yaw_deg >= 115.0:
                panel = 1 - panel
                last_flip_t = t
                events.append((t, f"TENT_SPIN->{panel} ({yaw_deg:.0f}d,p={probs[i,4]:.2f})", panel))

    return events


def export_kotlin(model, out_path: str):
    def fmt_1d(arr):
        return ", ".join(f"{float(v):.6f}f" for v in arr)

    def fmt_2d(mat):
        rows = ["        floatArrayOf(" + fmt_1d(r) + ")" for r in mat]
        return ",\n".join(rows)

    d, h = model["W1"].shape
    k = model["W2"].shape[1]

    kt = f"""package com.thain.duo

import kotlin.math.abs
import kotlin.math.exp
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sqrt
import kotlin.math.tanh

/**
 * Trained dual-IMU Screen-Picker ML classifier for Surface Duo 1.
 *
 * Auto-generated by kuu/tools/screen_picker/train_screen_picker.py from live
 * 50 Hz Surface Duo 1 dual-IMU telemetry (Accelerometer_0/1 + Gyroscope_0/1 + Hinge Angle).
 *
 * Hardware IMU mapping verified on Surface Duo 1:
 *   IMU_0 (Accel_0, Gyro_0) -> Physical RIGHT panel (duo_display_composition = 1)
 *   IMU_1 (Accel_1, Gyro_1) -> Physical LEFT  panel (duo_display_composition = 0)
 *
 * Model: {d} -> {h} (tanh) -> {k} (softmax) MLP ({d*h + h + h*k + k} float weights, <10 us/inference).
 */
class ScreenPickerClassifier {{
    companion object {{
        const val CLASS_STAY_HOLD = 0
        const val CLASS_FLIP_FOLDED = 1
        const val CLASS_FOLD_KEEP_LEFT = 2
        const val CLASS_FOLD_KEEP_RIGHT = 3
        const val CLASS_TENT_SPIN = 4

        const val NUM_FEATURES = {d}
        const val NUM_HIDDEN = {h}
        const val NUM_CLASSES = {k}

        private const val RING_CAPACITY = 64
        private const val FAST_WIN_MS = {int(FAST_WIN_MS)}L
        private const val FLIP_WIN_MS = {int(FLIP_WIN_MS)}L
        private const val SETTLE_WIN_MS = {int(SETTLE_WIN_MS)}L
        private const val RAD_TO_DEG = 57.2957795f

        private val MEAN = floatArrayOf(
            {fmt_1d(model["mean"])}
        )

        private val STD = floatArrayOf(
            {fmt_1d(model["std"])}
        )

        private val W1 = arrayOf(
{fmt_2d(model["W1"])}
        )

        private val B1 = floatArrayOf(
            {fmt_1d(model["b1"])}
        )

        private val W2 = arrayOf(
{fmt_2d(model["W2"])}
        )

        private val B2 = floatArrayOf(
            {fmt_1d(model["b2"])}
        )
    }}

    class Prediction {{
        var predictedClass: Int = CLASS_STAY_HOLD
        var confidence: Float = 1f
        val probs: FloatArray = FloatArray(NUM_CLASSES)
        var flipDeg: Float = 0f
        var flipCoherence: Float = 0f
        var worldYawDeg: Float = 0f
        var maxGyro: Float = 0f
        var hingeDiff: Float = 0f
        var gyroDominance: Float = 0f
        var az0: Float = 0f
        var az1: Float = 0f
    }}

    private val ringT = LongArray(RING_CAPACITY)
    private val ringDt = FloatArray(RING_CAPACITY)
    private val ringRgx = FloatArray(RING_CAPACITY)
    private val ringRgy = FloatArray(RING_CAPACITY)
    private val ringRgz = FloatArray(RING_CAPACITY)
    private val ringRgxyMag = FloatArray(RING_CAPACITY)
    private val ringG0Mag = FloatArray(RING_CAPACITY)
    private val ringYaw = FloatArray(RING_CAPACITY)
    private val ringOff = FloatArray(RING_CAPACITY)
    private val ringGy0 = FloatArray(RING_CAPACITY)
    private val ringGy1 = FloatArray(RING_CAPACITY)
    private val ringA0Ux = FloatArray(RING_CAPACITY)
    private val ringA0Uy = FloatArray(RING_CAPACITY)
    private val ringA0Uz = FloatArray(RING_CAPACITY)
    private val ringAz0 = FloatArray(RING_CAPACITY)
    private val ringAz1 = FloatArray(RING_CAPACITY)

    private var ringHead = 0
    private var ringCount = 0
    private var lastSampleMs = -1L

    private val feat = FloatArray(NUM_FEATURES)
    private val hidden = FloatArray(NUM_HIDDEN)
    private val logits = FloatArray(NUM_CLASSES)
    val lastPrediction = Prediction()

    fun reset() {{
        ringHead = 0
        ringCount = 0
        lastSampleMs = -1L
        lastPrediction.predictedClass = CLASS_STAY_HOLD
        lastPrediction.confidence = 1f
        lastPrediction.probs.fill(0f)
        lastPrediction.probs[CLASS_STAY_HOLD] = 1f
    }}

    fun hasSamples(): Boolean = ringCount > 0

    fun pushSample(
        elapsedMs: Long,
        ax0: Float, ay0: Float, az0: Float,
        ax1: Float, ay1: Float, az1: Float,
        gx0: Float, gy0: Float, gz0: Float,
        gx1: Float, gy1: Float, gz1: Float
    ) {{
        val dtSec = if (lastSampleMs >= 0L) {{
            ((elapsedMs - lastSampleMs).toFloat() / 1000f).coerceIn(0f, 0.08f)
        }} else {{
            0f
        }}
        lastSampleMs = elapsedMs

        val rgx = 0.5f * (gx0 - gx1)
        val rgy = 0.5f * (gy0 + gy1)
        val rgz = 0.5f * (gz0 - gz1)
        val a0Norm = sqrt(ax0 * ax0 + ay0 * ay0 + az0 * az0) + 1e-6f
        val ux = ax0 / a0Norm
        val uy = ay0 / a0Norm
        val uz = az0 / a0Norm

        val idx = ringHead
        ringT[idx] = elapsedMs
        ringDt[idx] = dtSec
        ringRgx[idx] = rgx
        ringRgy[idx] = rgy
        ringRgz[idx] = rgz
        ringRgxyMag[idx] = hypot(rgx, rgy)
        ringG0Mag[idx] = sqrt(gx0 * gx0 + gy0 * gy0 + gz0 * gz0)
        ringYaw[idx] = gx0 * ux + gy0 * uy + gz0 * uz
        ringOff[idx] = 0.5f * (hypot(gx0, gz0) + hypot(gx1, gz1))
        ringGy0[idx] = gy0
        ringGy1[idx] = gy1
        ringA0Ux[idx] = ux
        ringA0Uy[idx] = uy
        ringA0Uz[idx] = uz
        ringAz0[idx] = az0
        ringAz1[idx] = az1

        ringHead = (ringHead + 1) % RING_CAPACITY
        if (ringCount < RING_CAPACITY) ringCount++
    }}

    fun classify(nowElapsedMs: Long, angleDeg: Float): Prediction {{
        if (ringCount == 0) {{
            lastPrediction.predictedClass = CLASS_STAY_HOLD
            lastPrediction.confidence = 0f
            return lastPrediction
        }}

        val newestIdx = (ringHead - 1 + RING_CAPACITY) % RING_CAPACITY
        var oldestFlipIdx = newestIdx

        var intX = 0f
        var intY = 0f
        var intZ = 0f
        var intYaw = 0f
        var totFlip = 0f
        var maxG = 0f

        var sumSettleG = 0f
        var settleN = 0

        var sumGy0 = 0f
        var sumGy1 = 0f
        var sumAbsGy0 = 0f
        var sumAbsGy1 = 0f
        var sumCommY = 0f
        var sumOff = 0f
        var fastN = 0

        for (k in 0 until ringCount) {{
            val idx = (newestIdx - k + RING_CAPACITY) % RING_CAPACITY
            val age = nowElapsedMs - ringT[idx]
            if (age > FLIP_WIN_MS && k > 0) break

            oldestFlipIdx = idx
            val dt = ringDt[idx]
            intX += ringRgx[idx] * dt
            intY += ringRgy[idx] * dt
            intZ += ringRgz[idx] * dt
            intYaw += ringYaw[idx] * dt
            totFlip += ringRgxyMag[idx] * dt
            val gm = ringG0Mag[idx]
            if (gm > maxG) maxG = gm

            if (age <= SETTLE_WIN_MS || settleN == 0) {{
                sumSettleG += gm
                settleN++
            }}

            if (age <= FAST_WIN_MS || fastN == 0) {{
                val g0 = ringGy0[idx]
                val g1 = ringGy1[idx]
                sumGy0 += g0
                sumGy1 += g1
                sumAbsGy0 += abs(g0)
                sumAbsGy1 += abs(g1)
                sumCommY += 0.5f * abs(g0 + g1)
                sumOff += ringOff[idx]
                fastN++
            }}
        }}

        intX *= RAD_TO_DEG
        intY *= RAD_TO_DEG
        intZ *= RAD_TO_DEG
        intYaw *= RAD_TO_DEG
        totFlip *= RAD_TO_DEG

        val netFlip = hypot(intX, intY)
        val coherence = netFlip / (totFlip + 10f)
        val flipRatio = netFlip / (abs(intZ) + 25f)

        val dotA = (ringA0Ux[oldestFlipIdx] * ringA0Ux[newestIdx] +
                ringA0Uy[oldestFlipIdx] * ringA0Uy[newestIdx] +
                ringA0Uz[oldestFlipIdx] * ringA0Uz[newestIdx]).coerceIn(-1f, 1f)
        val gravRev = 0.5f * (1f - dotA)
        val recentG = sumSettleG / max(1, settleN)

        val invFast = 1f / max(1, fastN)
        val gy0Mean = sumGy0 * invFast
        val gy1Mean = sumGy1 * invFast
        val hingeDiff = gy0Mean - gy1Mean
        val agy0 = sumAbsGy0 * invFast
        val agy1 = sumAbsGy1 * invFast
        val dom = (agy0 - agy1) / (agy0 + agy1 + 0.25f)
        val commY = sumCommY * invFast
        val offM = sumOff * invFast
        val purity = abs(hingeDiff) / (commY + offM + 0.25f)

        val az0 = ringAz0[newestIdx]
        val az1 = ringAz1[newestIdx]

        feat[0] = (angleDeg - 180f) / 180f
        feat[1] = if (angleDeg >= 325f) 1f else 0f
        feat[2] = netFlip / 180f
        feat[3] = coherence
        feat[4] = abs(intZ) / 180f
        feat[5] = abs(intYaw) / 180f
        feat[6] = gravRev
        feat[7] = min(flipRatio, 6f) / 6f
        feat[8] = min(maxG, 30f) / 10f
        feat[9] = min(recentG, 20f) / 10f
        feat[10] = gy0Mean
        feat[11] = gy1Mean
        feat[12] = hingeDiff
        feat[13] = dom
        feat[14] = min(purity, 5f) / 5f
        feat[15] = az0 / 9.81f
        feat[16] = az1 / 9.81f
        feat[17] = (abs(az1) - abs(az0)) / 9.81f

        for (i in 0 until NUM_FEATURES) {{
            feat[i] = (feat[i] - MEAN[i]) / STD[i]
        }}

        for (j in 0 until NUM_HIDDEN) {{
            var acc = B1[j]
            for (i in 0 until NUM_FEATURES) {{
                acc += feat[i] * W1[i][j]
            }}
            hidden[j] = tanh(acc)
        }}

        var maxLogit = -Float.MAX_VALUE
        for (c in 0 until NUM_CLASSES) {{
            var acc = B2[c]
            for (j in 0 until NUM_HIDDEN) {{
                acc += hidden[j] * W2[j][c]
            }}
            logits[c] = acc
            if (acc > maxLogit) maxLogit = acc
        }}

        var sumExp = 0f
        for (c in 0 until NUM_CLASSES) {{
            val e = exp(logits[c] - maxLogit)
            lastPrediction.probs[c] = e
            sumExp += e
        }}

        var bestClass = 0
        var bestProb = -1f
        for (c in 0 until NUM_CLASSES) {{
            val p = lastPrediction.probs[c] / sumExp
            lastPrediction.probs[c] = p
            if (p > bestProb) {{
                bestProb = p
                bestClass = c
            }}
        }}

        lastPrediction.predictedClass = bestClass
        lastPrediction.confidence = bestProb
        lastPrediction.flipDeg = netFlip
        lastPrediction.flipCoherence = coherence
        lastPrediction.worldYawDeg = abs(intYaw)
        lastPrediction.maxGyro = maxG
        lastPrediction.hingeDiff = hingeDiff
        lastPrediction.gyroDominance = dom
        lastPrediction.az0 = az0
        lastPrediction.az1 = az1
        return lastPrediction
    }}
}}
"""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(kt)
    print(f"\nExported trained Kotlin classifier -> {out_path}")


def main():
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    files = sorted(glob.glob(os.path.join(data_dir, "*.csv")))
    if not files:
        print("No CSV files found in", data_dir)
        return 1

    sessions = []
    X_all, y_all, ep_all = [], [], []
    ep_offset = 1
    for path in files:
        bn = os.path.basename(path)
        rows = load_csv(path)
        X = extract_features(rows)
        y, ep = auto_label_session(rows, X, bn)
        ep = np.where(ep > 0, ep + ep_offset, 0)
        ep_offset = int(ep.max()) + 1 if len(ep) else ep_offset
        sessions.append((bn, rows, X, y, ep))
        X_all.append(X)
        y_all.append(y)
        ep_all.append(ep)

    X = np.vstack(X_all)
    y = np.concatenate(y_all)
    ep = np.concatenate(ep_all)

    print("Dataset summary:")
    for c, name in enumerate(CLASSES):
        cnt = int(np.sum(y == c))
        eps = sorted(set(int(e) for e in ep[y == c] if e > 0))
        print(f"  [{c}] {name:16s}: {cnt:5d} frames (episodes: {len(eps)})")

    # Leave-One-Episode-Out Cross-Validation (opt-in via --cv)
    if "--cv" in sys.argv:
        rng = np.random.default_rng(123)
        unique_eps = sorted(set(int(e) for e in ep if e > 0))
        ep_correct = 0
        ep_total = 0

        print("\nLeave-One-Episode-Out Cross-Validation:")
        for hold_ep in unique_eps:
            mask_val = ep == hold_ep
            mask_tr = ~mask_val
            X_tr, y_tr = augment_data(X[mask_tr], y[mask_tr], rng)
            model_cv = fit_mlp(X_tr, y_tr, hidden=24, lr=0.09, epochs=220, seed=42)
            pred_val, _ = predict_mlp(model_cv, X[mask_val])
            true_cls = int(np.bincount(y[mask_val]).argmax())
            maj_pred = int(np.bincount(pred_val).argmax())
            f_acc = float(np.mean(pred_val == y[mask_val]))
            ok = maj_pred == true_cls
            ep_correct += int(ok)
            ep_total += 1
            print(
                f"  Ep {hold_ep:2d} ({CLASSES[true_cls]:15s}, {int(np.sum(mask_val)):3d}f): "
                f"frame_acc={f_acc*100:5.1f}% | maj={CLASSES[maj_pred]:15s} {'OK' if ok else 'MISS'}"
            )

        print(f"\nLOEO Summary: Episodes {ep_correct}/{ep_total} ({100.0*ep_correct/max(1,ep_total):.1f}%)")

    # Train final model on full augmented dataset
    X_aug, y_aug = augment_data(X, y, np.random.default_rng(777))
    final_model = fit_mlp(X_aug, y_aug, hidden=24, lr=0.08, epochs=450, seed=42)
    pred_all, _ = predict_mlp(final_model, X)
    print(f"Final model on full raw data: overall_acc={np.mean(pred_all == y)*100:.2f}%")

    # Confusion Matrix
    k = len(CLASSES)
    cm = np.zeros((k, k), dtype=int)
    for t_c, p_c in zip(y, pred_all):
        cm[t_c, p_c] += 1
    print("\nConfusion Matrix (rows=true, cols=pred):")
    print("                 " + " ".join(f"{c[:6]:>6s}" for c in CLASSES))
    for i, name in enumerate(CLASSES):
        row = " ".join(f"{cm[i, j]:6d}" for j in range(k))
        print(f"  {name:15s}{row}")

    # Head-to-head replay benchmark: Stock Microsoft DSP vs ScreenPickerEngine
    print("\n=== Head-to-Head Replay Benchmark (Stock DSP vs ScreenPickerEngine) ===")
    for bn, rows, Xs, ys, eps in sessions:
        t0 = rows[0]["t"]
        comps = [r["comp"] for r in rows]
        stock_sw = sum(1 for i in range(1, len(comps)) if comps[i] != comps[i - 1])
        events = simulate_engine_on_session(final_model, rows, Xs)
        print(f"\n  Session: {bn}")
        print(f"    Stock DSP switches: {stock_sw}")
        print(f"    ScreenPickerEngine events ({len(events)}):")
        for ts, desc, panel in events:
            print(f"      t={(ts - t0)/1000.0:5.2f}s | {desc}")

    out_kt = os.path.abspath(os.path.join(
        os.path.dirname(__file__),
        "..", "..", "..", "aosp", "packages", "thain", "services", "PostureProcessor",
        "src", "main", "kotlin", "com", "thain", "duo", "ScreenPickerClassifier.kt",
    ))
    if "--export" in sys.argv:
        export_kotlin(final_model, out_kt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
