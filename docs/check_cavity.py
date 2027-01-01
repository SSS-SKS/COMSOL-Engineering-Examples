"""Read-only fingerprint of COMSOL 6.2 buoyancy_air. No solver or license needed."""
import argparse
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


def check(path):
    with ZipFile(path) as archive, archive.open("dmodel.xml") as stream:
        root = ElementTree.parse(stream).getroot()
    params = {e.get("name"): e.get("expr") for e in root.iter("expressions")}
    expected = {"L": "10[cm]", "DeltaT": "10[K]", "Tc": "283.15[K]",
                "Th": "Tc+DeltaT", "T_avg": "(Tc+Th)/2", "p_ref": "1[atm]"}
    for key, value in expected.items():
        if params.get(key) != value:
            raise ValueError(f"Unexpected {key}: {params.get(key)}")

    def groups(tag, key):
        for n in root.iter(tag):
            values = {p.get("param"): p.get("value") for p in n.findall("param")}
            if key in values:
                yield values

    def require_pair(tag, values):
        nodes = list(groups(tag, next(iter(values))))
        if len(nodes) != 2 or any(
            n.get(k) != f"1|1,'{v}'" for n in nodes for k, v in values.items()
        ):
            raise ValueError(f"Expected two matching {tag} groups for {values}")

    require_pair("PhysicsProp", {"Compressibility": "Incompressible",
                                 "IncludeGravity": "1", "pref": "p_ref"})
    require_pair("MultiphysicsCoupling", {"BoussinesqApproximation": "1",
                                          "SpecifyTref": "FromHeatTransferInterface"})
    refs = [n["Tref"] for n in groups("PhysicsProp", "Tref")]
    if refs.count("1|1,'T_avg'") != 2:
        raise ValueError("Check heat transfer reference temperatures")
    features = list(root.iter("PhysicsFeature"))
    gravity = Counter(p.get("value") for f in features if f.get("op") == "Gravity"
                      for p in f.findall("param") if p.get("param") == "g")
    if gravity != Counter(["3|1,'0'|1,'-g_const'|1,'0'",
                            "3|1,'0'|1,'0'|1,'-g_const'"]):
        raise ValueError("Check gravity vectors")
    if sum(f.get("op") == "PressurePointConstraint" for f in features) != 2:
        raise ValueError("Check pressure point constraints")
    print("Matched 2D and 3D cavity settings. Solution values were not tested.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    check(parser.parse_args().model)
