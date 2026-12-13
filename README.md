# RailScope-MK12
Abul Bashar Foysal · Embedded instrumentation · STM32F103C8T6

A low-voltage DC logger for comparing board idle and active power. The STM32 samples a high-side shunt amplifier and load divider. Python validates the serial stream, applies two-point calibration and integrates energy only across valid intervals.

![Generated example with a deliberately missing record](demo.png)

**Evidence** — Firmware compiled, host tests passed and the linear front end was simulated in LTspice. The example is synthetic. No PCB fabrication, calibration measurements or measured accuracy claims.

## Signal path

![KiCad render of the current monitor](hardware/board.png)

[KiCad design](hardware/RailScope-MK12.kicad_pro) · [Schematic](hardware/views/RailScope-MK12.svg) · [Fabrication archive](hardware/RailScope-MK12-fab.zip)

40 × 34 mm. J1 receives the monitored 3.3–5 V DC supply, J2 feeds the load. On both connectors pin 1 is positive and pin 2 is ground. J3 from left to right connects to PA4, GND, 3.3 V and PA5 on CoreBoard-STM32-MK15. Use a separate supply for the instrument and common ground. Avoid any secondary supply path through the load. Power the instrument before applying the monitored rail. Use current limiting and stay within the 1 A design target. This board has no fuse, isolation, reverse polarity protection or reverse-current measurement.

R1 is a 100 mΩ, 1%, 1 W 2512 shunt. Separate sense traces leave its pads. At 1 A expect 100 mV burden and 100 mW dissipation. U1 is the A-pinout [TI INA180A1](https://www.ti.com/lit/ds/symlink/ina180.pdf), nominal gain 20 V/V. Its 2 V/A output goes through 1 kΩ and 100 nF to PA4. The 10 kΩ pair and 22 nF feed half the load voltage to PA5. Choose a matched 0.1% pair for R3/R4. The divider adds about 0.25 mA at 5 V, included in the shunt measurement. The software reports total sensed current.

At assumed VDDA 3.300 V, one nominal count corresponds to 0.403 mA or 1.612 mV at the load. Resolution is not accuracy. At 500 mA a hypothetical 1% gain error, 1% shunt error and 1% reference error contribute about 15 mA combined worst-case to first order, before amplifier offset, ground error and temperature. A 100 µV input offset adds 1 mA. Check small currents against independent references because the output cannot swing fully to ground.

## Timing and simulation

The nominal 4 MHz ADC uses 239.5 sample cycles plus 12.5 conversion cycles per channel. The pairs are sequential, about 63 µs apart. Ten nominal 1 ms pairs produce a 100 Hz record. Current and voltage are averaged separately, so energy is approximate for fast correlated ripple. The filters have 100 and 110 µs time constants. They do not suppress all aliases above 500 Hz. Use this instrument for steady and slowly changing loads.

Run `LTspice.exe -b frontend.cir` in this directory. The [recorded simulation](frontend.log) gives 0.20050 V and 1.60049 V at the current ADC for 100 and 800 mA loads and 2.45999 V at the bus ADC under heavy load. A 220.05 µs rise agrees with the 2.197 RC approximation. The ideal linear source excludes saturation, noise, offset, ADC loading and temperature. The [netlist](frontend.cir) includes divider current.

## Operation

```powershell
python logger.py --demo
python logger.py --port COM4 --seconds 30 --out recordings/run01
python logger.py --replay recordings/run01.bin --cal calibration.json --out recordings/cal01
```

Replace COM4 with the USB UART adapter connected to PA9 TX and ground. Raw captures, [CSV](demo.csv) and plots share one basename. A calibration JSON file contains two rows ordered low then high. Each row holds sum_i, reference mA, sum_v and reference mV. Use averaged sums and independently measured references at two stable points with both channels increasing, for example around 3.3 V / 100 mA and 5 V / 800 mA. The fit is affine for each channel. Reject calibrations that fail an independent midpoint check.

R1 packets are 14 bytes little-endian. ASCII R1, flags u8, sequence u8, end timestamp u32 ms, current and voltage sums u16 each, then CRC-16/CCITT-FALSE over the preceding 12 bytes. Flags 1, 2 and 4 indicate a missed tick, conversion failure and near-full-scale count. Check flags before using raw rows. Red markers show discontinuities. Trapezoids touching invalid readings or spanning gaps are omitted, so totals cover only accepted intervals. The 799-frame demonstration deliberately drops a frame.

## Bench acceptance plan

Inspect solder joints, check rail resistance with power off, then verify J3 supply and reference with a meter. Confirm both ADC voltages with a current-limited source and known load before logging. Record zero-load offset, then compare 100, 250, 500 and 800 mA against a calibrated meter after warm-up. Keep one level out of calibration. Target ±(3% of reading + 5 mA) and ±2% load voltage at room temperature. Record ambient temperature, reference uncertainty and shunt temperature. Compare a 60 s steady run with V × I × time. These are proposed criteria, unverified on hardware.

## Reproduce the checks

Use PowerShell 7, Python with the packages in requirements.txt, Arm GNU tools and Zig 0.14.1. Run from the repository root.

```powershell
python -m pip install -r requirements.txt
./build.ps1
./check.ps1
```

The build script discovers arm-none-eabi-gcc on PATH or under C:/ST. Pass -Compiler with a full GCC path if needed. check.ps1 accepts -Python and -Zig paths. See [build output](build.log) and [host test output](tests.log). Host tests exercise the actual C packet code with a substitute byte sink. They do not execute the peripherals. The register layer and startup are adapted from CoreDrive-STM32. Use a separate CoreBoard for each instrument if running both simultaneously. Flash instrument.hex over SWD with the target powered separately and a shared ground. Use only 3.3 V UART logic, 115200 8N1. The firmware takes over the MCU and replaces its previous application.

## Hardware files

Open the project under hardware in KiCad 10.0.7. [BOM in pin order](hardware/bom.csv) · [ERC](hardware/erc.txt) · [DRC and schematic parity](hardware/drc.txt) · [Placement](hardware/placement.csv).

Two copper layers, 1.6 mm FR-4, proposed 1 oz copper, top assembly, 2.54 mm vertical headers. Use 0603 X7R capacitors where fitted and 1% resistors unless specified. The square connector pad marks pin 1. Placement coordinates are absolute KiCad mm, positive Y down. Confirm orientation, stack, clearances, hole sizes and footprint compatibility with the fabricator before release. The archive contains Gerber and metric drill files. A clean design check does not establish electrical performance.

The KiCad files are editable directly. To regenerate the original design in a disposable copy, run board.py inside hardware with KiCad's bundled Python and Windows footprint library. This overwrites board, schematic and BOM. Repeat ERC, DRC with schematic parity and manufacturing exports after changes.

Reference for the peripheral registers and DMA assignments is ST [RM0008](https://www.st.com/resource/en/reference_manual/rm0008-stm32f101xx-stm32f102xx-stm32f103xx-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf).

### Capture integrity

The logger checks output collisions and calibration inputs before opening the port. Each row must contain four finite numbers with sums from 0 to 40950 and references within 0–1000 mA and 0–5000 mV. Each channel needs at least 1000 summed counts of span. A completed acquisition is written to the binary file before decoding. If a clock reset prevents integration, retain that file and inspect the sessions separately.

## Source checks

Install Python 3.12 or later and a host GCC toolchain or Zig 0.14.1. Install dependencies with `python -m pip install -r requirements.txt`. Run `python verify.py` in this directory. The [GitHub workflow](.github/workflows/checks.yml) runs the same host checks. Hardware verification is separate.
