"""THENGU size family for standard PVC pipe ODs (ISO/IS 4985). Every size runs the full model checks.
Run: .venv/bin/python thengu/sizes.py   ->  out/sizes/<OD>mm/*.step|stl, and a markdown table on stdout"""
import importlib
import os
import pathlib

import cadquery as cq

HERE = pathlib.Path(__file__).parent
SIZES = (40.0, 50.0, 63.0, 75.0)


def build(od):
    os.environ["THENGU_POLE_D"] = str(od)
    import model
    m = importlib.reload(model)                 # module constants are derived from THENGU_POLE_D
    report = m.run_checks()                     # asserts: lock, jam angle, fits, pawl strain/engagement/arrest
    out = HERE / "out" / "sizes" / f"{od:.0f}mm"
    out.mkdir(parents=True, exist_ok=True)
    for name, part in (("collar_A", m.collar_a()), ("collar_B", m.collar_b()), ("load_hook", m.load_hook())):
        cq.exporters.export(part, str(out / f"{name}.step"))
        cq.exporters.export(part, str(out / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    pw = m.pawl_numbers()
    return (f"| {od:.0f} mm | {m.REACH:.1f} mm | {m.min_mu_to_lock():.3f} | {m.jam_angle_deg():.1f}° | "
            f"{pw['strain']:.2%} | {pw['catch']:.0f} N | {report['collar mass A+B (g)']} g |")


if __name__ == "__main__":
    rows = [build(od) for od in SIZES]
    print("| pipe OD | arm reach e | min μ to lock | jam tilt | pawl strain | pawl arrest | collar mass |")
    print("|---|---|---|---|---|---|---|")
    print("\n".join(rows))
