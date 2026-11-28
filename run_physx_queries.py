"""Run exported cable clearance cases using Isaac Sim's Python launcher."""
import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("cases", type=Path)
args = parser.parse_args()
manifest = args.cases.resolve()
payload = manifest.read_bytes()
cases = json.loads(payload)

from isaacsim import SimulationApp

app = SimulationApp({"headless": True})

try:
    import carb
    import omni.physx
    import omni.timeline
    import omni.usd
    from pxr import Gf, PhysicsSchemaTools, Sdf, UsdGeom, UsdPhysics

    carb.settings.get_settings().set_bool("/physics/enableSceneQuerySupport", True)
    context = omni.usd.get_context()
    timeline = omni.timeline.get_timeline_interface()
    query = omni.physx.get_physx_scene_query_interface()
    overlap = getattr(query, "overlap_shape", None)
    encode = getattr(PhysicsSchemaTools, "sdfPathToInt", None)
    if not callable(overlap) or not callable(encode):
        raise RuntimeError("This Kit runtime lacks overlap_shape or sdfPathToInt.")

    def midpoint(start, end):
        return (start + end) * 0.5

    def wall_box(stage, bounds):
        lower, upper = (Gf.Vec3d(*corner) for corner in bounds)
        wall = UsdGeom.Cube.Define(stage, "/Wall")
        wall.CreateSizeAttr(1.0)
        wall.AddTranslateOp().Set(midpoint(lower, upper))
        wall.AddScaleOp(UsdGeom.XformOp.PrecisionDouble).Set(upper - lower)
        UsdPhysics.CollisionAPI.Apply(wall.GetPrim())

    def envelope(stage, path, start, end, radius):
        start, end = Gf.Vec3d(*start), Gf.Vec3d(*end)
        segment = end - start
        shape = UsdGeom.Capsule.Define(stage, path)
        shape.CreateAxisAttr("Z")
        shape.CreateRadiusAttr(radius)
        shape.CreateHeightAttr(segment.GetLength())
        shape.AddTranslateOp().Set(midpoint(start, end))
        rotation = Gf.Rotation(Gf.Vec3d(0, 0, 1), segment)
        shape.AddOrientOp(UsdGeom.XformOp.PrecisionDouble).Set(rotation.GetQuat())
        UsdPhysics.CollisionAPI.Apply(shape.GetPrim())

    # Give each case its own stage so no wall or proxy from another case can hit.
    hits = {}
    for name, case in cases.items():
        timeline.stop()
        app.update()
        if not context.new_stage():
            raise RuntimeError(f"Could not create query stage for {name}")
        stage = context.get_stage()
        UsdGeom.SetStageMetersPerUnit(stage, 1.0)
        UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
        UsdPhysics.Scene.Define(stage, "/PhysicsScene").CreateGravityMagnitudeAttr(0.0)
        wall_box(stage, case["wall"])
        paths = []
        for index, (start, end) in enumerate(zip(case["points"][:-1], case["points"][1:])):
            path = Sdf.Path(f"/Envelope_{index}")
            envelope(stage, path, start, end, case["radius"])
            paths.append(path)

        timeline.play()
        for _ in range(5):
            app.update()

        wall_hits = []

        def report(hit):
            if str(hit.collision) == "/Wall":
                wall_hits.append(True)
            return True  # Continue after hits on the query envelope or its neighbors.

        for path in paths:
            first, second = encode(path)
            overlap(first, second, report, False)
        hits[name] = bool(wall_hits)
        print(f"{name}: {'overlap' if hits[name] else 'clear'}", flush=True)

    expected_demo = {
        "Clear": (False, False),
        "Clearance violation": (False, True),
        "Physical intersection": (True, True),
    }
    for label, (physical, engineering) in expected_demo.items():
        if (hits[f"demo/{label}/physical"], hits[f"demo/{label}/engineering"]) != (physical, engineering):
            raise RuntimeError(f"PhysX calibration failed for {label}; report was not written.")

    output = manifest.with_name("physx_query_results.json")
    output.write_text(json.dumps({
        "cases_sha256": hashlib.sha256(payload).hexdigest(),
        "engine": "NVIDIA Kit PhysX overlap_shape",
        "hits": hits,
    }, indent=2) + "\n", encoding="utf-8")
    print(output, flush=True)
finally:
    app.close()
