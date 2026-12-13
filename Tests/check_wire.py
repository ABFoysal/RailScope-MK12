import sys
import subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Tools.logger import Stream
data=bytes.fromhex(subprocess.check_output([sys.argv[1] if len(sys.argv)>1 else str(Path('wire.exe').resolve())],text=True))
assert list(Stream().feed(data))==[(0,255,4294967290,12000,30000),(2,0,4,12000,30000)]
print('PASS C to Python R1 sums, fault bit and rollover')
