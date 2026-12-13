# RailScope-MK12 · DC power instrumentation

A high-side shunt and a separate voltage divider sense the power drawn by a low-voltage load. The logger keeps the original serial records so a capture can be recalibrated later.

**KiCad 10 · LTspice · STM32F103**

![KiCad render of the unbuilt two-layer monitor. J1 is the source, J2 the load and J3 the measurement header.](Images/board.png)

*KiCad render of the unbuilt two-layer monitor. J1 is the source, J2 the load and J3 the measurement header.*

## Results

The LTspice model gives 0.20050 V and 1.60049 V at the current input for 100 and 800 mA load steps. The modeled 220 µs rise time agrees with the first-order RC estimate. The Python example omits a record to test energy integration.

![Current and voltage sensing paths redrawn from the BOM. U1 uses 3.3 V with 100 nF bypass.](Images/front-end.svg)

*Current and voltage sensing paths redrawn from the BOM. U1 uses 3.3 V with 100 nF bypass.*

![Synthetic power and energy replay. The logger skips integration across the missing interval.](Results/demo.png)

*Synthetic power and energy replay. The logger skips integration across the missing interval.*

## Key specifications

| Parameter | Design basis |
|---|---|
| Design range | 3.3–5 V DC, up to 1 A, common ground |
| Board | 40 × 34 mm, two copper layers |
| Current path | 100 mΩ shunt and INA180A1 gain of 20 V/V |
| Voltage path | Matched 10 kΩ pair divides the load voltage by two |
| Output | Ten sample pairs per record, nominally 100 records/s |

## Working principle

The shunt produces 100 mV at 1 A while dissipating 100 mW. Amplification gives 2 V/A. With a 3.3 V reference, a 12-bit ADC step corresponds to about 0.403 mA or 1.612 mV at the load. Two reference points per channel determine gain and offset.

At 500 mA, illustrative 1% errors in shunt, gain and reference add to about ±15 mA worst case to first order. A 100 µV offset contributes another 1 mA. These are example assumptions. The current filter has τ = 1 kΩ × 100 nF = 100 µs. The divider has τ = 5 kΩ × 22 nF = 110 µs. Neither eliminates aliasing. Use stable low and high reference loads, fit each channel separately and check a third point. See the [calibration procedure](Hardware/operation.md).

## Engineering files

[Board render](Images/board.png) · [KiCad](KiCad/RailScope-MK12.kicad_pro) · [Schematic](Hardware/RailScope-MK12.svg) · [BOM](Hardware/bom.csv) · [Fabrication](Fabrication/) · [Firmware](Firmware/) · [LTspice](Simulation/frontend.cir) · [CSV](Results/demo.csv) · [Host test log](Results/tests.log)

[Editable schematic](KiCad/RailScope-MK12.kicad_sch) · [PCB layout](KiCad/RailScope-MK12.kicad_pcb)

[Build configuration](Firmware/build.ps1) · [Host tests](Tests/) · [Host logger](Tools/logger.py)

[Reproduction instructions](Docs/reproduce.md) · [Automated checks](.github/workflows/checks.yml)

## Verification and limitations

KiCad checks, an ARM build, packet tests and the linear LTspice simulation passed. Resolution does not establish accuracy. Offset, temperature and ground error need bench calibration. No isolation or reverse-current protection is provided.
