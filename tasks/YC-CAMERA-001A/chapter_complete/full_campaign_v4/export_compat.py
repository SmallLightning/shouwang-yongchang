"""Compile legacy SKFE from the same authored sources as the 1.80.8 editor project."""
import argparse,struct,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("--tool",type=Path,default=R/"_runtime/compat/Tool/Effekseer.exe")
exe=parser.parse_args().tool.resolve()
if not exe.is_file(): parser.error("Set --tool to the official portable Effekseer 1.70e executable")
out=R/"effects"
for project in sorted(out.glob("fx_*.efkproj")):
    target=project.with_suffix(".efk")
    staged=target.with_suffix(".pending.efk")
    subprocess.run([str(exe),"-cui","-in",str(project),"-e",str(staged),"-m","1"],cwd=exe.parent,timeout=45,check=True)
    binary=staged.read_bytes()
    assert binary[:4]==b"SKFE" and struct.unpack_from("<i",binary,4)[0]==1710
    staged.replace(target)
print("Six runtime binaries exported by",exe)
