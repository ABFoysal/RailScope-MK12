# RailScope-MK12 · Low-voltage DC power logger

RailScope compares idle and active power on low-voltage boards. It preserves the raw serial stream so a capture can be recalibrated later.

## Hardware and software

STM32F103C8T6, INA180A1, 100 mΩ shunt, KiCad 10, LTspice, Arm GNU tools and Python.

## Working principle

Ten current and voltage pairs produce one record every 10 ms. Python checks the frame, applies a two-point calibration and integrates energy only between valid records.

## System design

The amplifier produces 2 V/A at PA4. A divider sends half the load voltage to PA5. The design targets 3.3–5 V DC and up to 1 A. Read the [wiring and calibration procedure](Hardware/operation.md) before connecting power.

## Results

The ideal front end produces 0.2005 V at 100 mA and 1.6005 V at 800 mA. The synthetic capture deliberately drops a record so the integration gap is visible.

![Synthetic current, voltage and energy with a missing record](Results/demo.png)

## Project files

[Board render](Images/board.png) · [KiCad](KiCad/RailScope-MK12.kicad_pro) · [Schematic](Hardware/RailScope-MK12.svg) · [BOM](Hardware/bom.csv) · [Fabrication](Fabrication/) · [Firmware](Firmware/) · [LTspice](Simulation/frontend.cir) · [CSV](Results/demo.csv) · [Host test log](Results/tests.log)

## How to run

Host tests use Python 3.12 and GCC or Zig 0.14.1. The demo regenerates the synthetic example in Results.

```powershell
python -m pip install -r requirements.txt
python Tools/logger.py --demo
python Tests/verify.py
./Firmware/build.ps1
```

Use PowerShell 7 and Arm GNU GCC. To repeat the analog simulation run `LTspice.exe -b Simulation/frontend.cir`. See the [recorded measurements from the model](Results/frontend.log).

## Validation status and limitations

KiCad checks and C-to-Python packet tests cover the design files and data path. The PCB is unbuilt. Amplifier offset, reference error and bandwidth remain unmeasured. The inputs lack isolation and reverse-polarity protection.

[Automated checks](.github/workflows/checks.yml) · [Tests](Tests/)
