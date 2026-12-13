# Reproduce the checks

[Project overview](../README.md)

Start in a disposable checkout at the repository root. Some examples regenerate tracked outputs.



Host tests use Python 3.12 and GCC or Zig 0.14.1. The demo regenerates the synthetic example in Results.

```powershell
python -m pip install -r requirements.txt
python Tools/logger.py --demo
python Tests/verify.py
./Firmware/build.ps1
```

Use PowerShell 7 and Arm GNU GCC. To repeat the analog simulation run `LTspice.exe -b Simulation/frontend.cir`. See the [recorded measurements from the model](../Results/frontend.log).
