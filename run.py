# SPDX-License-Identifier: MIT
"""Compile and run in a new directory. No licence or security settings are changed."""
import argparse
from pathlib import Path
import shutil
import subprocess
from verify import check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, required=True, help="Directory containing COMSOL executables")
    parser.add_argument("--out", type=Path, default=Path("runs/demo"))
    parser.add_argument("--plots", action="store_true")
    args = parser.parse_args()
    tools = args.bin.resolve()
    out = args.out.resolve()
    if not all(shutil.which(str(tools/name)) for name in ("comsolcompile", "comsolbatch")):
        parser.error("Expected comsolcompile and comsolbatch in --bin")
    out.mkdir(parents=True, exist_ok=False)

    def run(name, output, graphics=False):
        java = name + ".java"
        shutil.copyfile(Path(__file__).with_name(java), out/java)
        subprocess.run([shutil.which(str(tools/"comsolcompile")), java], cwd=out, check=True)
        if not (out/(name+".class")).exists():
            raise RuntimeError("Compilation did not produce a class file")
        command = [shutil.which(str(tools/"comsolbatch")), "-inputfile", name+".class",
                   "-batchlog", name+".log", "-np", "4"]
        if output:
            command += ["-outputfile", output]
        if graphics:
            command += ["-graphics"]
        subprocess.run(command, cwd=out, check=True)

    run("DiffusionSweep", "Demo.mph")
    check(out/"sweep.csv")
    if not (out/"Demo_Model.mph").is_file():
        raise RuntimeError("Check batch log and version-specific model filename")
    if args.plots:
        run("ExportPlots", None, True)
        for tag in ("field", "grid", "residual"):
            if not (out/(tag+".png")).stat().st_size:
                raise RuntimeError("Missing plot: "+tag)


if __name__ == "__main__":
    main()
