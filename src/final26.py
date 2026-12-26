"""Final scoring of the frozen 2026 predictions (rules: prereg/SCORING_2026.md). Runs once.

Run in a scratch directory that holds r26live/ (final npb.jp team pages), std_c.html, std_p.html, and copies of
results/pred26_*.csv and results/layer2/pred26L2_*.csv (the latter under l2/):

    python <repo>/src/final26.py <out txt> <out json>

interim26.py is executed unchanged first: its md5 asserts, page parser, column checks, league totals and outcome cuts
are the ones used here. This file only adds the statistics registered in PREREG_pillar1 §6-7 and PREREG_layer2 §6.
"""
import contextlib, hashlib, io, json, os, re, runpy, sys
import numpy as np, pandas as pd

SEED, NBOOT = 20260924, 2000
HERE = os.path.dirname(os.path.abspath(__file__))
INTERIM_MD5 = "6f4b1ed660c8edd632e7c154ee139019"
MARGIN = {"bat": 0.0031, "pit": 0.0005}                    # PREREG_layer2 §6 (b)
PRIMARY = {"bat": "Y1", "pit": "P1"}
OTHER = {"bat": ["Y2", "Y3", "Y4"], "pit": ["P2", "P3"]}
KEYS = {"bat": ["PA", "AB", "H", "HR", "TB", "SH", "BB", "HBP", "SO"], "pit": ["BF", "OUTS", "HR", "BB", "SO", "ER"]}


def boot(d):
    """Centred player bootstrap (the coefficients are frozen, so nothing is refitted) and a 95% percentile interval."""
    d = np.asarray(d, float)
    if len(d) == 0:
        return dict(diff=float("nan"), lo=float("nan"), hi=float("nan"), p=1.0)
    obs = d.mean()
    draws = d[np.random.default_rng(SEED).integers(0, len(d), (NBOOT, len(d)))].mean(axis=1)
    lo, hi = np.quantile(draws, [0.025, 0.975])
    return dict(diff=float(obs), lo=float(lo), hi=float(hi), p=float(np.mean((draws - obs) >= obs)))


def signflip(d):
    """Sign-flip permutation as in ana1.py (secondary)."""
    d = np.asarray(d, float)
    if len(d) == 0:
        return 1.0
    return float(np.mean(np.random.default_rng(SEED).choice([-1, 1], size=(20000, len(d))) @ d / len(d) >= d.mean()))


def errors(d, y, m, suffix=""):
    return np.abs(d[y] - d[f"{y}_{m}{suffix}"]).to_numpy()


def compare(d, y, w=None):
    """MAE of C, A, B; A - B and C - B and C - A (positive = the second is better)."""
    if len(d) == 0:
        return {"n": 0, **{m: float("nan") for m in "CAB"}, **({} if w else {k: boot([]) for k in ("A_minus_B", "C_minus_B", "C_minus_A")})}
    e = {m: errors(d, y, m) for m in "CAB"}
    r = {"n": len(d), **{m: float(np.average(v, weights=None if w is None else d[w])) for m, v in e.items()}}
    if f"{y}_AB" in d:
        r["AB"] = float(np.average(errors(d, y, "AB"), weights=None if w is None else d[w]))
    if w is None:
        r["p_signflip_A_minus_B"] = signflip(e["A"] - e["B"])
        r.update(A_minus_B=boot(e["A"] - e["B"]), C_minus_B=boot(e["C"] - e["B"]), C_minus_A=boot(e["C"] - e["A"]))
    return r


def auc(score, yes):
    s, y = np.asarray(score, float), np.asarray(yes, bool)
    if y.all() or not y.any():
        return None
    a, b = s[y][:, None], s[~y][None, :]
    return float(((a > b) + 0.5 * (a == b)).mean())


def outcomes(ns):
    """Interim26's tables plus the secondary outcomes of PREREG_pillar1 §3."""
    B, P = ns["B"].copy(), ns["P"].copy()
    B["Y2"], B["Y3"], B["Y4"] = B.SO / B.PA, B.BB / B.PA, B.HR / B.PA
    P["P2"], P["P3"] = 27 * P.ER / P.OUTS - ns["lg_era"], P.HR / P.BF
    return {"bat": B, "pit": P}


def held_out(ns, obs):
    out = {}
    for name, files in (("mlb", ("pred26_bat.csv", "pred26_pit.csv")), ("aaa", ("l2/pred26L2_bat.csv", "l2/pred26L2_pit.csv"))):
        for role, f in zip(("bat", "pit"), files):
            d = pd.read_csv(f)
            d["nname"] = d.name.map(ns["norm"])
            o = obs[role]
            assert not o.duplicated(["team", "nname"]).any() or not d.merge(
                o[o.duplicated(["team", "nname"], keep=False)], on=["team", "nname"]).shape[0], "duplicate name on a team page"
            other = d[["team", "nname"]].merge(o[["team", "nname"]], on="nname", suffixes=("", "_o"))
            assert (other.team == other.team_o).all(), "name on another team's page: check for a trade"
            d = d.merge(o, on=["team", "nname"], how="left", validate="one_to_one")
            assert d[KEYS[role]].notna().all().all(), "arrival not found"
            d["play"] = d.PA if role == "bat" else d.OUTS / 3
            out[name, role] = d
    return out


def main(ns):
    obs = outcomes(ns)
    H = held_out(ns, obs)
    cut = {"bat": (100, 50), "pit": (30, 15)}
    R = {"mlb": {}, "aaa": {}}
    for role in ("bat", "pit"):
        y, (c1, c2) = PRIMARY[role], cut[role]
        d = H["mlb", role]; m = d[d.play >= c1]
        r = R["mlb"][role] = {"entrants": len(d), "primary": compare(m, y), "lower_cut": compare(d[d.play >= c2], y),
                              "weighted": compare(m, y, "PA" if role == "bat" else "BF"),
                              "secondary": {k: compare(m, k) for k in OTHER[role]},
                              "S1": {"reached": len(m), "missed": len(d) - len(m),
                                     **{f"auc_{k}": auc(d[f"S1_{k}"], d.play >= c1) for k in "AB"}}}
        L = H["aaa", role]; l_ = L[L.play >= c1]; only = l_[l_.aaa_only]
        q = R["aaa"][role] = {"entrants": len(L), "all": compare(l_, y), "secondary": {k: compare(l_, k) for k in OTHER[role]},
                              "aaa_only_n": len(only), "test_a_due": bool(len(only) >= 10)}
        if len(only):
            q["aaa_only"] = {"n": len(only), **{k: float(errors(only, y, k).mean()) for k in "CAB"},
                             **{k + "_shrunk": float(errors(only, y, k, "_shr").mean()) for k in "AB"},
                             "C_minus_B": {k: v for k, v in boot(errors(only, y, "C") - errors(only, y, "B")).items() if k != "p"}}
        both = l_[~l_.aaa_only].merge(m[["key_npb", f"{y}_B"]], on="key_npb", suffixes=("", "_mlb"), validate="one_to_one")
        assert len(both) == len(m), "both-defined set differs from the MLB-only set"
        D = np.abs(both[y] - both[f"{y}_B"]) - np.abs(both[y] - both[f"{y}_B_mlb"])
        b = boot(D)
        # sensitivity: the MLB-only coefficients on the combined features
        cf = pd.read_csv("pred26_coef.csv").set_index(["kind", "outcome", "model"]).loc[(role, y, "B")]
        S = boot(np.abs(both[y] - (cf.b0 + cf.b1 * both[{"bat": "xwoba", "pit": "csw"}[role]])) - np.abs(both[y] - both[f"{y}_B_mlb"]))
        q["both_defined"] = {"n": len(both), "sensitivity": {k: S[k] for k in ("diff", "lo", "hi")}, "D": b["diff"], "lo": b["lo"], "hi": b["hi"], "margin": MARGIN[role],
                             "test_b_due": bool(len(both) >= 10),
                             "reading": ("non-inferior" if b["hi"] < MARGIN[role] else "non-inferiority not shown")
                             if len(both) >= 10 else "not tested (n < 10)"}
        r["players"] = [{"name": x.name_, "npb_en": x.npb_en, "team": x.team, "play": round(float(x.play), 1), "actual": float(x.y),
                         **{k: float(getattr(x, k)) for k in "CAB"}, "aaa_only": bool(x.aaa_only)}
                        for x in L.rename(columns={"name": "name_", y: "y", f"{y}_C": "C", f"{y}_A": "A", f"{y}_B": "B"})
                        .sort_values("play", ascending=False).itertuples()]
        q["players"] = r.pop("players")
    # Holm over H1 and H2 for this cohort; a B that beats A but not C is not reported as predictive
    p = {"H1": R["mlb"]["bat"]["primary"]["A_minus_B"]["p"], "H2": R["mlb"]["pit"]["primary"]["A_minus_B"]["p"]}
    first, second = sorted(p, key=p.get)
    rej = {first: p[first] <= 0.025, second: p[first] <= 0.025 and p[second] <= 0.05}
    floor = {"H1": R["mlb"]["bat"]["primary"]["C_minus_B"]["p"] <= 0.05, "H2": R["mlb"]["pit"]["primary"]["C_minus_B"]["p"] <= 0.05}
    R["verdict"] = {h: "supported" if rej[h] and floor[h] else "not supported" for h in ("H1", "H2")}
    R["p_one_sided"] = p
    return R


def lines(R):
    f = lambda r: f"n={r['n']} C={r['C']:.4f} A={r['A']:.4f} B={r['B']:.4f}" + (f" AB={r['AB']:.4f}" if "AB" in r else "")  # noqa: E731
    g = lambda b: f"{b['diff']:+.4f} [{b['lo']:+.4f}, {b['hi']:+.4f}] p={b['p']:.3f}"  # noqa: E731
    o = ["Every p below except A_minus_B of the MLB-only primaries is unadjusted. League totals above are final, not to date."]
    for name, lab in (("mlb", "MLB only (PREREG_pillar1 §7)"), ("aaa", "MLB + AAA (PREREG_layer2 §6)")):
        o.append(f"== {lab} ==")
        for role in ("bat", "pit"):
            r = R[name][role]; m = r["primary" if name == "mlb" else "all"]
            o.append(f"{role} {PRIMARY[role]} entrants={r['entrants']} {f(m)}")
            o += [f"   {k}: {g(m[k])}" for k in ("A_minus_B", "C_minus_B", "C_minus_A")]
            o.append(f"   sign-flip p, A - B (secondary): {m['p_signflip_A_minus_B']:.3f}")
            for k, v in r["secondary"].items():
                o.append(f"   secondary {k}: {f(v)} | A-B {g(v['A_minus_B'])}")
            if name == "mlb":
                o.append(f"   secondary lower cut: {f(r['lower_cut'])} | A-B {g(r['lower_cut']['A_minus_B'])}")
                o.append(f"   secondary weighted: {f(r['weighted'])}; S1 {r['S1']}")
            else:
                o.append(f"   AAA-only: {r.get('aaa_only', {'n': 0})} test (a) due: {r['test_a_due']}")
                o.append(f"   both-defined: {r['both_defined']}")
    o.append(f"VERDICT H1/H2 (Holm and floor): {R['verdict']} p={R['p_one_sided']}")
    return "\n".join(o)


if __name__ == "__main__":
    out_txt, out_json = sys.argv[1:3]
    assert not os.path.exists(out_json), "already scored; it runs once"
    interim = os.path.join(HERE, "interim26.py")
    assert hashlib.md5(open(interim, "rb").read()).hexdigest() == INTERIM_MD5, "interim26.py changed"
    assert not os.path.exists(os.path.join(HERE, "..", "results", "final", "final26.json")), "already scored; it runs once"
    assert hashlib.md5(open("pred26_coef.csv", "rb").read()).hexdigest() == "cffa8c8df49af2cb9ac11c252d84b761"
    src = json.load(open(os.path.join(HERE, "..", "results", "final", "sources.json")))["pages"]
    assert len(src) == 26
    same = all(hashlib.sha256(open(p, "rb").read()).hexdigest() == h for p, h in
               ((("" if "std_" in u else "r26live/") + u.rsplit("/", 1)[1], h) for u, h in src.items()))
    assert same or os.environ.get("DRY_RUN") == "1", "these are not the recorded final pages"
    for f in ("std_c.html", "std_p.html"):
        t = re.sub(r"<[^>]+>", " ", open(f, encoding="utf-8").read())
        assert len(re.findall(r"\b143\b", t)) == 6, "season not complete"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ns = runpy.run_path(interim)
    R = main(ns)
    # the added code must reproduce interim26's own numbers
    text = buf.getvalue()
    for name, lab in (("mlb", "pillar1 (MLB only)"), ("aaa", "layer2 (MLB+AAA)")):
        for role in ("bat", "pit"):
            m = R[name][role]["primary" if name == "mlb" else "all"]
            want = f"{lab} {role} {PRIMARY[role]} " + str({"n": m["n"], "below_cut": R[name][role]["entrants"] - m["n"],
                                                           **{k: round(m[k], 4) for k in "CAB"}})
            assert want in text, ("does not match interim26.py", want)
    res = "== interim26.py, unchanged, on the final pages ==\n" + text + "\n" + lines(R) + "\n"
    open(out_txt, "w", encoding="utf-8").write(res)
    json.dump(R, open(out_json, "w"), ensure_ascii=False, indent=1)
    print(res)
