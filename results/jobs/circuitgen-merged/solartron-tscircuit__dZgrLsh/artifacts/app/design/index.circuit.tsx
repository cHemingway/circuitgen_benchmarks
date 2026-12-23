import { Fragment, type ReactNode } from "react"
import { DD50P364TXLF } from "./imports/DD50P364TXLF"
import { BF_180 } from "./imports/BF_180"
import { TLP2362_TPL_E } from "./imports/TLP2362_TPL_E"
import { TPIC6B595DWR } from "./imports/TPIC6B595DWR"
import { A_74HCT165D_653 } from "./imports/A_74HCT165D_653"
import { F0512S_1WR3 } from "./imports/F0512S_1WR3"
import { A_78L05 } from "./imports/A_78L05"
import { USBLC6_2SC6 } from "./imports/USBLC6_2SC6"
import { RP2354A } from "./imports/RP2354A"
import { AOTA_B201610S3R3_101_T } from "./imports/AOTA_B201610S3R3_101_T"
import { ABM8_272_T3 } from "./imports/ABM8_272_T3"
import { A_4D03WGJ0472T5E } from "./imports/A_4D03WGJ0472T5E"
import { A_4D03WGJ0104T5E } from "./imports/A_4D03WGJ0104T5E"
import { TS_1187A_B_A_B } from "./imports/TS_1187A_B_A_B"
import { JK_nSMD050_30 } from "./imports/JK_nSMD050_30"
import { PZ254V_11_03P } from "./imports/PZ254V_11_03P"
import { SN74LVC1G17DBVR } from "./imports/SN74LVC1G17DBVR"
import { ME6211C33M5G_N } from "./imports/ME6211C33M5G_N"
import { C, R, Led } from "./parts"
import { DSUB, INPUT_ORDER, HC165_SLOTS, DRAINS_U11, DRAINS_U12 } from "./nets"
import { boardRouter, type FixedTracks } from "./router"
import labels from "./labels.json"

const W = 100, H = 64
const net = (n: string) => `net.${n}`
const nets = (m: Record<string, string>) =>
  Object.fromEntries(Object.entries(m).map(([k, v]) => [k, net(v)]))
const col = (pins: string[]) => ({ direction: "top-to-bottom" as const, pins })
const Label = ({ t, x, y, s = 0.8, rot = 0, layer = "top" }: { t: string; x: number; y: number; s?: number; rot?: number; layer?: "top" | "bottom" }) => (
  <silkscreentext text={t} pcbX={x} pcbY={y} fontSize={s} pcbRotation={rot} layer={layer} anchorAlignment="center" />
)

/* ------------------------------------------------------------------ sheets */
const S = { usb: "USB", mcu: "MCU", iso: "ISOLATION", in1: "DATA_IN_1", in2: "DATA_IN_2", in3: "DATA_IN_3", out: "COMMANDS", con: "DVM" }
/** Schematic units are about 9.2 mm; every sheet has A4 proportions and is cropped to its contents so that it prints large. */
const Sheet = ({ name, t, i, w, notes = [] }: { name: string; t: string; i: number; w: number; notes?: [number, number, string][] }) => (
  <schematicsheet name={name} displayName={`${i}  ${t}`} sheetIndex={i - 1} sheetWidth={`${w}mm`} sheetHeight={`${w / Math.SQRT2}mm`}>
    {notes.map(([x, y, text], k) => <schematictext key={k} schX={x} schY={y} text={text} fontSize={k ? 0.2 : 0.32} anchor="left" color={k ? "#333366" : "#000000"} />)}
  </schematicsheet>
)
const Sheets = () => (
  <>
    <Sheet name={S.usb} i={1} w={205} t="USB, 3.3 V and isolated 5 V" notes={[
      [-8, 6.9, "1. USB, 3.3 V and isolated 5 V supply"],
      [-8, -5.2, "U4 bridges the isolation barrier: GND = USB side, GND_ISO = meter side."],
      [-8, -5.55, "The meter connector carries no supply, so the meter side is powered from USB through U4."]]} />
    <Sheet name={S.mcu} i={2} w={205} t="RP2354A" notes={[
      [-10.5, 6.75, "2. RP2354A microcontroller (flash inside the package)"],
      [2.6, -5.4, "Hold BOOT while pressing RESET for the USB boot loader."]]} />
    <Sheet name={S.iso} i={3} w={195} t="Opto-isolation barrier" notes={[
      [-9.6, 6.3, "3. Opto-isolation barrier"],
      [-9.6, 5.8, "GPIO low = LED on = output low. Undriven GPIOs leave every output high, so commands stay off at reset."],
      [-9.6, 5.45, "Left of U13-U16 is the USB side, right of them the meter side. U17 runs the other way."]]} />
    <Sheet name={S.in1} i={4} w={198} t="Meter data inputs 1 of 3" notes={[[-8.9, 5.8, "4. Meter data inputs, 1 of 3"], [-8.9, 5.3, "100k pull-down and 4.7k series resistor on every line. LATCH_ISO low loads the inputs, SCK_ISO shifts them out."]]} />
    <Sheet name={S.in2} i={5} w={198} t="Meter data inputs 2 of 3" notes={[[-8.9, 5.8, "5. Meter data inputs, 2 of 3"]]} />
    <Sheet name={S.in3} i={6} w={198} t="Meter data inputs 3 of 3" notes={[[-8.9, 5.8, "6. Meter data inputs, 3 of 3"],
      [-8.9, -0.4, "D4, D5 and D7 read as 0, 1 and 0; D6 reads back a spare output of U12 (LOOPBACK)."],
      [-8.9, -0.75, "Firmware uses them to prove that the whole chain works with or without the meter."]]} />
    <Sheet name={S.out} i={7} w={165} t="Meter commands (2x TPIC6B595)" notes={[[-6.4, 5.4, "7. Meter commands"],
      [-6.4, 4.95, "Open-drain outputs: a 1 in the register pulls the meter input low. All are off until CMD_EN_N_ISO goes low."],
      [-6.4, -4.9, "R18 supplies the +5 V level that the AC-coupled SAMPLE_PULSE input needs."]]} />
    <Sheet name={S.con} i={8} w={150} t="50-way D connector" notes={[[-6, 4.6, "8. 50-way D connector"],
      [-6, 4.15, "Mates with SKB on the 70754 Parallel BCD Interface Unit (service manual section 9)."],
      [-6, 3.8, "Not for the bare DVM socket SK1, whose pins differ. Names ending in _N are active low."]]} />
  </>
)

/* --------------------------------------------- USB side: connector + power */
const UsbAndPower = () => (
  <>
    <BF_180 name="J2" pcbX={38} pcbY={-23.4} pcbRotation={180} schX={-7} schY={5} schSheetName={S.usb}
      schPinArrangement={{ rightSide: col(["pin1", "pin2", "pin3", "pin4", "pin5", "pin6"]) }} schWidth={1.4}
      connections={nets({ pin1: "VUSB", pin2: "USB_DM", pin3: "USB_DP", pin4: "GND", pin5: "GND", pin6: "GND" })} />
    <USBLC6_2SC6 name="U3" pcbX={26.6} pcbY={-22.4} pcbRotation={90} schX={-2} schY={5} schSheetName={S.usb}
      schPinArrangement={{ leftSide: col(["pin1", "pin2", "pin3"]), rightSide: col(["pin6", "pin5", "pin4"]) }} schWidth={1.4}
      connections={nets({ pin1: "USB_DM", pin6: "USB_DM", pin3: "USB_DP", pin4: "USB_DP", pin2: "GND", pin5: "VUSB" })} />
    <JK_nSMD050_30 name="F1" pcbX={38} pcbY={-14.6} schX={2.5} schY={5.6} schSheetName={S.usb}
      connections={nets({ pin1: "VBUS", pin2: "VUSB" })} />
    <C name="C1" v="10uF" x={33} y={-14.8} rot={90} sx={-6.6} sy={1.4} srot={-90} a="VBUS" b="GND" sheet={S.usb} />
    <ME6211C33M5G_N name="U2" pcbX={28.2} pcbY={-15.2} schX={-3.4} schY={1.4} schSheetName={S.usb}
      schPinArrangement={{ leftSide: col(["pin1", "pin3", "pin2"]), rightSide: col(["pin5", "pin4"]) }} schWidth={1.4} noConnect={["pin4"]}
      connections={nets({ VIN: "VBUS", CE: "VBUS", VSS: "GND", VOUT: "V3V3" })} />
    <C name="C2" v="10uF" x={24.4} y={-15.2} rot={90} sx={-0.6} sy={1.4} srot={-90} a="V3V3" b="GND" sheet={S.usb} />
    <R name="R19" v="1k" x={27.4} y={-30.8} sx={1.6} sy={2} a="V3V3" b="LED_PWR_A" sheet={S.usb} />
    <Led name="LED1" x={30.2} y={-30.8} sx={3.6} sy={2} a="LED_PWR_A" b="GND" sheet={S.usb} />

    <F0512S_1WR3 name="U4" pcbX={-47} pcbY={-8.23} pcbRotation={90} schX={-3.4} schY={-2.6} schSheetName={S.usb}
      schPinArrangement={{ leftSide: col(["pin1", "pin2"]), rightSide: col(["pin7", "pin5"]) }} schWidth={1.8}
      connections={nets({ pin1: "VBUS", pin2: "GND", pin7: "V12_ISO", pin5: "GND_ISO" })} />
    <C name="C3" v="10uF" x={-39.4} y={-14.6} rot={-90} sx={-6.6} sy={-2.6} srot={-90} a="VBUS" b="GND" sheet={S.usb} />
    <C name="C4" v="10uF" x={-39.6} y={-1.6} rot={-90} sx={-0.4} sy={-2.6} srot={-90} a="V12_ISO" b="GND_ISO" sheet={S.usb} />
    <A_78L05 name="U5" pcbX={-35} pcbY={-3} pcbRotation={180} schX={2.4} schY={-2.6} schSheetName={S.usb}
      schPinArrangement={{ leftSide: col(["pin3", "pin2"]), rightSide: col(["pin1"]) }} schWidth={1.4}
      connections={nets({ IN: "V12_ISO", GND: "GND_ISO", OUT: "V5_ISO" })} />
    <C name="C5" v="10uF" x={-30.4} y={-3} rot={-90} sx={5} sy={-2.6} srot={-90} a="V5_ISO" b="GND_ISO" sheet={S.usb} />
    <R name="R20" v="1k" x={-28} y={-3.1} rot={-90} sx={6.8} sy={-2.0} a="V5_ISO" b="LED_ISO_A" sheet={S.usb} />
    <Led name="LED2" x={-25.6} y={-3.1} rot={-90} sx={8.6} sy={-2.0} a="LED_ISO_A" b="GND_ISO" sheet={S.usb} />
  </>
)

/* ----------------------------------------------------------------- RP2354A */
const MX = 8, MY = -22.6
const V = "V3V3", G = "GND"
const Mcu = () => (
  <>
    <RP2354A name="U1" pcbX={MX} pcbY={MY} pcbRotation={-90} schX={0} schY={0} schSheetName={S.mcu} schWidth={3.2} schPinSpacing={0.2}
      schPinArrangement={{
        leftSide: col(["pin1", "pin11", "pin20", "pin30", "pin38", "pin45", "pin54", "pin53", "pin44", "pin49", "pin46", "pin48", "pin50", "pin6", "pin23", "pin39", "pin47", "pin61", "pin21", "pin22", "pin26", "pin24", "pin25", "pin52", "pin51", "pin60"]),
        rightSide: col(["pin7", "pin8", "pin9", "pin10", "pin12", "pin27", "pin2", "pin3", "pin4", "pin5", "pin13", "pin14", "pin15", "pin16", "pin17", "pin18", "pin19", "pin28", "pin29", "pin31", "pin32", "pin33", "pin34", "pin35", "pin36", "pin37", "pin40", "pin41", "pin42", "pin43", "pin55", "pin56", "pin57", "pin58", "pin59"]),
      }}
      noConnect={["pin2", "pin3", "pin4", "pin5", "pin13", "pin14", "pin15", "pin16", "pin17", "pin18", "pin19", "pin28", "pin29", "pin31", "pin32", "pin33", "pin34", "pin35", "pin36", "pin37", "pin40", "pin41", "pin42", "pin43", "pin55", "pin56", "pin57", "pin58", "pin59"]}
      connections={nets({
        pin1: V, pin11: V, pin20: V, pin30: V, pin38: V, pin45: V, pin54: V, pin53: V, pin44: V, pin49: V,
        pin46: "VREG_AVDD", pin48: "VREG_LX", pin50: "V1V1", pin6: "V1V1", pin23: "V1V1", pin39: "V1V1",
        pin47: G, pin61: G, pin21: "XIN", pin22: "XOUT", pin26: "RUN", pin24: "SWCLK", pin25: "SWDIO",
        pin52: "USB_DP_MCU", pin51: "USB_DM_MCU", pin60: "BOOTSEL",
        pin7: "SPI_MISO", pin8: "LATCH", pin9: "SPI_SCK", pin10: "SPI_MOSI", pin12: "CMD_EN_N", pin27: "LED_STATUS",
      })} />
    {/* Core regulator: laid out as in figure 22 of the RP2350 datasheet, turned a quarter turn. L1 pin 2 is the dot (VOUT) end. */}
    <C name="C6" v="4.7uF" x={MX + 5.35} y={MY - 2.0} rot={-90} sx={-8.5} sy={2.5} srot={-90} a="V3V3" b="GND" sheet={S.mcu} />
    <C name="C7" v="4.7uF" x={MX + 6.75} y={MY - 2.0} rot={-90} sx={-8.5} sy={-0.2} srot={-90} a="V1V1" b="GND" sheet={S.mcu} />
    <AOTA_B201610S3R3_101_T name="L1" pcbX={MX + 9.0} pcbY={MY - 2.0} pcbRotation={90} schX={-6.2} schY={0.6} schSheetName={S.mcu}
      connections={nets({ pin1: "VREG_LX", pin2: "V1V1" })} />
    <R name="R4" v="33" x={MX + 5.4} y={MY - 5.4} rot={180} sx={-6.2} sy={2.9} a="V3V3" b="VREG_AVDD" sheet={S.mcu} />
    <C name="C8" v="4.7uF" x={MX + 5.4} y={MY - 4.2} sx={-4.7} sy={2.5} srot={-90} a="VREG_AVDD" b="GND" sheet={S.mcu} />
    {/* 1.1 V core */}
    <C name="C9" v="4.7uF" x={MX - 5.7} y={MY - 0.15} rot={180} sx={-7.4} sy={-0.2} srot={-90} a="V1V1" b="GND" sheet={S.mcu} />
    <C name="C10" v="100nF" x={MX + 1.6} y={MY + 5.35} rot={90} sx={-6.3} sy={-0.8} srot={-90} a="V1V1" b="GND" sheet={S.mcu} />
    <C name="C11" v="100nF" x={MX + 0.7} y={MY - 5.4} rot={-90} sx={-5.2} sy={-0.8} srot={-90} a="V1V1" b="GND" sheet={S.mcu} />
    {/* 3.3 V decoupling */}
    {([
      ["C12", MX + 3.0, MY + 5.4, 90], ["C13", MX - 3.0, MY + 5.4, 90], ["C14", MX - 5.7, MY + 1.7, 180],
      ["C15", MX - 5.7, MY - 2.8, 180], ["C16", MX - 0.5, MY - 5.4, -90], ["C17", MX + 3.3, MY - 5.4, -90],
      ["C18", MX + 5.5, MY + 2.3, 0], ["C19", MX + 5.5, MY + 1.2, 0], ["C20", MX + 2.1, MY - 5.4, -90],
    ] as const).map(([n, x, y, r], i) => (
      <C key={n} name={n} v="100nF" x={x} y={y} rot={r} sx={-10 + i * 1.1} sy={5.2} srot={-90} a="V3V3" b="GND" sheet={S.mcu} />
    ))}
    {/* 12 MHz crystal, values from the Raspberry Pi hardware design guide */}
    <ABM8_272_T3 name="X1" loadCapacitance="10pF" pcbX={MX - 11.1} pcbY={MY + 0.15} pcbRotation={0} schX={-7} schY={-3.2} schSheetName={S.mcu}
      connections={nets({ pin1: "XTAL_OUT", pin2: "GND", pin3: "XIN", pin4: "GND" })} />
    <R name="R3" v="1k" x={MX - 7.75} y={MY - 0.2} rot={0} sx={-3.7} sy={-3.0} a="XTAL_OUT" b="XOUT" sheet={S.mcu} />
    <C name="C21" v="15pF" x={MX - 10} y={MY + 3.0} rot={90} sx={-9.4} sy={-4.2} srot={-90} a="XIN" b="GND" sheet={S.mcu} />
    <C name="C22" v="15pF" x={MX - 12.2} y={MY - 2.5} rot={-90} sx={-8.2} sy={-4.8} srot={-90} a="XTAL_OUT" b="GND" sheet={S.mcu} />
    <R name="R1" v="27" x={MX + 8.2} y={MY + 0.75} sx={-5.4} sy={-6} a="USB_DM_MCU" b="USB_DM" sheet={S.mcu} />
    <R name="R2" v="27" x={MX + 8.2} y={MY + 2.0} sx={-5.4} sy={-5.2} a="USB_DP_MCU" b="USB_DP" sheet={S.mcu} />
    {/* Reset, boot select, SWD, status LED */}
    <R name="R5" v="10k" x={-8.6} y={-28.4} rot={90} sx={5} sy={4} a="RUN" b="V3V3" sheet={S.mcu} />
    <TS_1187A_B_A_B name="SW2" pcbX={-13.5} pcbY={-28.3} schX={7} schY={3.6} schSheetName={S.mcu}
      connections={nets({ pin1: "RUN", pin2: "RUN", pin3: "GND", pin4: "GND" })} />
    <R name="R6" v="1k" x={14.6} y={-17.6} rot={180} sx={5} sy={2} a="BOOT_SW" b="BOOTSEL" sheet={S.mcu} />
    <TS_1187A_B_A_B name="SW1" pcbX={22.3} pcbY={-28.8} schX={7} schY={1.4} schSheetName={S.mcu}
      connections={nets({ pin1: "BOOT_SW", pin2: "BOOT_SW", pin3: "GND", pin4: "GND" })} />
    <PZ254V_11_03P name="J3" pcbX={-10} pcbY={-20.6} pcbRotation={90} schX={7} schY={-1.4} schSheetName={S.mcu}
      schPinArrangement={{ leftSide: col(["pin1", "pin2", "pin3"]) }} schWidth={1.2}
      connections={nets({ pin1: "SWCLK", pin2: "GND", pin3: "SWDIO" })} />
    <R name="R21" v="1k" x={-0.6} y={-30.4} rot={180} sx={5.4} sy={-4} a="LED_STATUS" b="LED_ST_A" sheet={S.mcu} />
    <Led name="LED3" x={-3.8} y={-30.4} rot={180} sx={7.4} sy={-4} a="LED_ST_A" b="GND" sheet={S.mcu} />
  </>
)

/* ----------------------------------------------------------- opto-isolators */
const BY = -9.5
/** USB -> meter channel. The LED sits between 3.3 V and the GPIO, so GPIO low = LED on = output low (no inversion), GPIO high or undriven = output high. */
const OptoOut = ({ u, r, pu, c, x, i, gpio, out }: { u: string; r: string; pu: string; c: string; x: number; i: number; gpio: string; out: string }) => {
  const sy = 4.2 - i * 2.2
  return (
    <>
      <TLP2362_TPL_E name={u} pcbX={x} pcbY={BY} pcbRotation={-90} schX={0} schY={sy} schSheetName={S.iso}
        connections={nets({ pin1: `${u}_A`, pin3: gpio, pin4: "GND_ISO", pin5: out, pin6: "V5_ISO" })} />
      <R name={r} v="150" x={x - 1.27} y={BY - 5.5} rot={90} sx={-3} sy={sy + 0.2} a="V3V3" b={`${u}_A`} sheet={S.iso} />
      <R name={pu} v="1k" x={x} y={BY + 5.5} rot={90} sx={3.4} sy={sy} srot={0} a={out} b="V5_ISO" sheet={S.iso} />
      <C name={c} v="100nF" x={x - 1.45} y={BY + 5.5} rot={90} sx={5.6} sy={sy} srot={-90} a="V5_ISO" b="GND_ISO" sheet={S.iso} />
    </>
  )
}
const Isolation = () => (
  <>
    <OptoOut u="U13" r="R7" pu="R12" c="C23" x={-10} i={0} gpio="CMD_EN_N" out="CMD_EN_N_ISO" />
    <OptoOut u="U14" r="R8" pu="R13" c="C24" x={-3} i={1} gpio="SPI_MOSI" out="MOSI_ISO" />
    <OptoOut u="U15" r="R9" pu="R14" c="C25" x={4} i={2} gpio="SPI_SCK" out="SCK_ISO" />
    <OptoOut u="U16" r="R10" pu="R15" c="C26" x={11} i={3} gpio="LATCH" out="LATCH_ISO" />
    <TLP2362_TPL_E name="U17" pcbX={18} pcbY={BY} pcbRotation={90} schX={0} schY={-4.6} schSheetName={S.iso}
      connections={nets({ pin1: "U17_A", pin3: "MISO_LED_K", pin4: "GND", pin5: "SPI_MISO", pin6: "V3V3" })} />
    <R name="R11" v="330" x={19.27} y={BY + 5.6} rot={-90} sx={-3} sy={-4.4} a="V5_ISO" b="U17_A" sheet={S.iso} />
    <R name="R16" v="1k" x={18} y={BY - 5.5} rot={-90} sx={3.4} sy={-4.6} a="SPI_MISO" b="V3V3" sheet={S.iso} />
    <C name="C27" v="100nF" x={19.45} y={BY - 5.5} rot={-90} sx={5.6} sy={-4.6} srot={-90} a="V3V3" b="GND" sheet={S.iso} />
    <SN74LVC1G17DBVR name="U18" pcbX={23.4} pcbY={-4.2} pcbRotation={180} schX={-6.6} schY={-4.6} schSheetName={S.iso} noConnect={["pin1"]}
      schPinArrangement={{ leftSide: col(["pin2", "pin3"]), rightSide: col(["pin5", "pin4"]) }} schWidth={1.4}
      connections={nets({ A: "MISO_ISO", GND: "GND_ISO", Y: "MISO_LED_K", VCC: "V5_ISO" })} />
    <C name="C28" v="100nF" x={26.4} y={-4.6} rot={-90} sx={-9.4} sy={-4.6} srot={-90} a="V5_ISO" b="GND_ISO" sheet={S.iso} />
  </>
)

/* ------------------------------------------------- meter data: 5x 74HCT165 */
const CY = 8.2
const HC_X = [33, 22, 11, 0, -11]
const HC_REF = ["U6", "U7", "U8", "U9", "U10"]
/** One 4-line group: 4.7k series array next to the shift register, 100k pull-down array on the connector side of it. */
const Group = ({ n, x, upper, raw, buf, sx, sy, sheet }: { n: number; x: number; upper: boolean; raw: string[]; buf: string[]; sx: number; sy: number; sheet: string }) => {
  const s = upper ? 1 : -1
  // raw/buf are listed left to right as seen on the board
  // arrays above the chip are turned half round, so that pins 1-4 always face away from the chip
  const near = upper ? ["pin5", "pin6", "pin7", "pin8"] : ["pin8", "pin7", "pin6", "pin5"]
  const far = upper ? ["pin4", "pin3", "pin2", "pin1"] : ["pin1", "pin2", "pin3", "pin4"]
  const ser: Record<string, string> = {}, pd: Record<string, string> = {}
  for (let i = 0; i < 4; i++) {
    ser[near[i]] = buf[i]; ser[far[i]] = raw[i]
    pd[near[i]] = raw[i]; pd[far[i]] = "GND_ISO"
  }
  return (
    <>
      <A_4D03WGJ0472T5E name={`RN${n}`} pcbX={x} pcbY={CY + s * 5.5} schX={sx} schY={sy} pcbRotation={upper ? 180 : 0} schSheetName={sheet}
        connections={nets(ser)} />
      <A_4D03WGJ0104T5E name={`RN${n + 9}`} pcbX={x} pcbY={CY + s * 8.9} schX={sx - 4.2} schY={sy} pcbRotation={upper ? 180 : 0} schSheetName={sheet}
        connections={nets(pd)} />
    </>
  )
}
const DataInputs = () => (
  <>
    {HC_REF.map((ref, k) => {
      const sig = INPUT_ORDER.slice(k * 8, k * 8 + 8).map((p) => DSUB[p])
      const slot: Record<string, string> = {}
      sig.forEach((s, i) => { if (k < 4) slot[HC165_SLOTS[i]] = s })
      if (k === 4) { // last chip: four lines, plus a fixed pattern and a command loop-back so firmware can check the whole chain
        slot.D0 = sig[0]; slot.D1 = sig[1]; slot.D2 = sig[2]; slot.D3 = sig[3]
      }
      const b = (d: string) => (slot[d] ? `${slot[d]}_IN` : "")
      const q = (j: number) => (j === 0 ? "MISO_ISO" : `CHAIN${j}`)
      const spare = { D4: "GND_ISO", D5: "V5_ISO", D6: "LOOPBACK", D7: "GND_ISO" } as Record<string, string>
      const sheet = [S.in1, S.in1, S.in2, S.in2, S.in3][k], sx = -4, sy = k % 2 ? -3 : 2.4
      const up = ["D3", "D2", "D1", "D0"], lo = ["D4", "D5", "D6", "D7"]
      return (
        <Fragment key={ref}>
          <A_74HCT165D_653 name={ref} pcbX={HC_X[k]} pcbY={CY} schX={sx + 5} schY={sy} schSheetName={sheet} schWidth={1.6}
            schPinArrangement={{ leftSide: col(["D3", "D2", "D1", "D0", "D4", "D5", "D6", "D7"]), rightSide: col(["VCC", "Q7", "N_Q7", "DS", "CP", "N_PL", "N_CE", "GND"]) }}
            noConnect={["N_Q7"]}
            connections={nets({
              N_PL: "LATCH_ISO", CP: "SCK_ISO", N_CE: "GND_ISO", GND: "GND_ISO", VCC: "V5_ISO", Q7: q(k), DS: k === 4 ? "GND_ISO" : q(k + 1),
              ...Object.fromEntries([...up, ...lo].map((d) => [d, slot[d] ? b(d) : spare[d]])),
            })} />
          <C name={`C${29 + k}`} v="100nF" x={HC_X[k] - 4.6} y={CY + 5.2} rot={90} sx={sx + 7.9} sy={sy} srot={-90} a="V5_ISO" b="GND_ISO" sheet={sheet} />
          <Group n={2 * k + 1} x={HC_X[k]} upper raw={up.map((d) => slot[d])} buf={up.map(b)} sx={sx} sy={sy + 1.2} sheet={sheet} />
          {k < 4 && <Group n={2 * k + 2} x={HC_X[k]} upper={false} raw={lo.map((d) => slot[d])} buf={lo.map(b)} sx={sx} sy={sy - 1.2} sheet={sheet} />}
        </Fragment>
      )
    })}
  </>
)

/* ------------------------------------------------ meter commands: 2x TPIC6B595 */
const TPIC_SIDES = {
  leftSide: col(["SER_IN", "SRCK", "RCK", "N_G", "N_SRCLR", "VCC", "GND1", "GND2", "GND3"]),
  rightSide: col(["DRAIN0", "DRAIN1", "DRAIN2", "DRAIN3", "DRAIN4", "DRAIN5", "DRAIN6", "DRAIN7", "SER_OUT"]),
}
const Commands = () => {
  const d = (m: Record<string, number>) => Object.fromEntries(Object.entries(m).map(([k, p]) => [k, DSUB[p]]))
  const common = { SRCK: "SCK_ISO", RCK: "LATCH_ISO", N_G: "CMD_EN_N_ISO", N_SRCLR: "V5_ISO", VCC: "V5_ISO", GND1: "GND_ISO", GND2: "GND_ISO", GND3: "GND_ISO" }
  return (
    <>
      <TPIC6B595DWR name="U11" pcbX={-24} pcbY={8.6} schX={-1} schY={2.6} schSheetName={S.out} schWidth={2}
        schPinArrangement={TPIC_SIDES} noConnect={["NC1", "NC2"]}
        connections={nets({ ...common, SER_IN: "MOSI_ISO", SER_OUT: "CMD_CHAIN", ...d(DRAINS_U11) })} />
      <TPIC6B595DWR name="U12" pcbX={-38} pcbY={8.6} schX={-1} schY={-2.6} schSheetName={S.out} schWidth={2}
        schPinArrangement={TPIC_SIDES} noConnect={["NC1", "NC2", "SER_OUT", "DRAIN0", "DRAIN1"]}
        connections={nets({ ...common, SER_IN: "CMD_CHAIN", DRAIN2: "LOOPBACK", ...d(DRAINS_U12) })} />
      <C name="C34" v="100nF" x={-28.4} y={1.6} rot={0} sx={-5.6} sy={2.4} srot={-90} a="V5_ISO" b="GND_ISO" sheet={S.out} />
      <C name="C35" v="100nF" x={-40.1} y={1.4} rot={0} sx={-5.6} sy={-2.6} srot={-90} a="V5_ISO" b="GND_ISO" sheet={S.out} />
      <R name="R17" v="10k" x={-35} y={1.4} rot={180} sx={4.4} sy={-1.8} a="LOOPBACK" b="V5_ISO" sheet={S.out} />
      <R name="R18" v="1k" x={-22.4} y={1.6} rot={180} sx={4.4} sy={3.2} a="SAMPLE_PULSE" b="V5_ISO" sheet={S.out} />
    </>
  )
}

/* ------------------------------------------------------------------- board */
/** Declared first, so that they are source_net_0, 1, 2... in the routing problem. */
const NAMED_NETS = ["GND", "GND_ISO", "V3V3", "V5_ISO", "VBUS", "VUSB", "V12_ISO", "V1V1", "XIN", "XOUT", "XTAL_OUT"]
const NET_IDS = Object.fromEntries(NAMED_NETS.map((n, i) => [`source_net_${i}`, n]))
/** Crystal tracks: short, on the top layer only, laid before the autorouter starts. */
const FIXED: FixedTracks = {
  XIN: [[[MX - 3.57, MY + 0.8], [MX - 10, MY + 0.8]], [[MX - 10, MY + 1.0], [MX - 10, MY + 2.49]]],
  XOUT: [[[MX - 3.57, MY + 0.4], [MX - 6.7, MY + 0.4], [MX - 7.24, MY - 0.14]]],
  XTAL_OUT: [[[MX - 8.26, MY - 0.2], [MX - 8.26, MY - 1.1], [MX - 8.76, MY - 1.6], [MX - 11.81, MY - 1.6], [MX - 12.2, MY - 1.99]], [[MX - 12.2, MY - 1.99], [MX - 12.2, MY - 0.7]]],
}
const range = (a: number, b: number) => Array.from({ length: b - a + 1 }, (_, i) => `pin${a + i}`)
const poly = (x0: number, x1: number, y0: number, y1: number) => [{ x: x0, y: y0 }, { x: x1, y: y0 }, { x: x1, y: y1 }, { x: x0, y: y1 }]
const E = 0.5
/** Copper-free isolation band: 5.0 mm on every layer. */
const BAND: [number, number] = [BY - 2.5, BY + 2.5]
const isoArea = poly(-W / 2 + E, W / 2 - E, BAND[1] + 0.05, H / 2 - E)
const usbArea = poly(-W / 2 + E, W / 2 - E, -H / 2 + E, BAND[0] - 0.05)

export const Design = ({ children, routed = true }: { children?: ReactNode; routed?: boolean }) => (
  <board width={W} height={H} layers={4} title="Solartron 7075 USB interface" routingDisabled={!routed}
    autorouter={{ algorithmFn: boardRouter(NET_IDS, FIXED) } as any} routeRemaining preflightRoutingCheckPolicy="none"
    minTraceWidth={0.15} nominalTraceWidth={0.15} minViaHoleDiameter={0.3} minViaPadDiameter={0.5}
    minBoardEdgeClearance={0.4} defaultViaTenting isViaInPadAllowed>
    <Sheets />
    {NAMED_NETS.map((n) => <net key={n} name={n} isGround={n.startsWith("GND")} isForPower={n.startsWith("V")} />)}
    <DD50P364TXLF name="J1" layer="bottom" pcbX={0} pcbY={23} schX={0} schY={0} schSheetName={S.con} schWidth={3}
      schPinArrangement={{ leftSide: col(range(1, 25)), rightSide: col([...range(26, 50), "pin51", "pin52"]) }}
      noConnect={["pin51", "pin52"]}
      connections={nets(Object.fromEntries(Object.entries(DSUB).map(([p, n]) => [`pin${p}`, n])))} />
    <UsbAndPower />
    <Mcu />
    <Isolation />
    <DataInputs />
    <Commands />

    <keepout shape="rect" pcbX={0} pcbY={BY} width={W} height={5} layers={["top", "inner1", "inner2", "bottom"]} allowPlacements />

    {[-30.555, 30.555].map((x) => <keepout key={x} shape="circle" pcbX={x} pcbY={22.7} radius={3.7} layers={["top", "bottom"]} allowPlacements />)}
    {/* no plane under the core regulator's inductor (RP2350 datasheet, figure 23) */}
    <keepout shape="rect" pcbX={MX + 8.9} pcbY={MY - 2} width={2.4} height={3.0} layers={["inner1"]} allowPlacements />

    <copperpour connectsTo="net.GND_ISO" layer="inner1" outline={isoArea} clearance={0.2} useThermalReliefs />
    <copperpour connectsTo="net.GND" layer="inner1" outline={usbArea} clearance={0.2} useThermalReliefs />
    <copperpour connectsTo="net.V5_ISO" layer="inner2" outline={isoArea} clearance={0.2} useThermalReliefs />
    <copperpour connectsTo="net.V3V3" layer="inner2" outline={usbArea} clearance={0.2} useThermalReliefs />
    {(["top", "bottom"] as const).map((l) => (
      <Fragment key={l}>
        <copperpour connectsTo="net.GND_ISO" layer={l} outline={isoArea} clearance={0.2} useThermalReliefs />
        <copperpour connectsTo="net.GND" layer={l} outline={usbArea} clearance={0.2} useThermalReliefs />
      </Fragment>
    ))}

    <silkscreenline x1={-W / 2 + 1} x2={W / 2 - 1} y1={BY + 2.35} y2={BY + 2.35} strokeWidth={0.15} />
    <silkscreenline x1={-W / 2 + 1} x2={W / 2 - 1} y1={BY - 2.35} y2={BY - 2.35} strokeWidth={0.15} />
    <Label t="ISOLATION BARRIER 5mm" x={34} y={BY} s={1.2} />
    <Label t="DVM SIDE (GND_ISO)" x={39} y={-4.6} s={1} />
    <Label t="USB SIDE (GND)" x={-24} y={-14} s={1} />
    <Label t="SOLARTRON 7075 USB INTERFACE" x={-32} y={-21} s={1.2} />
    <Label t="REV A" x={-32} y={-23.4} s={1.2} />
    <Label t="FITS SKB ON 70754 BCD UNIT" x={-32} y={-26} s={1} />
    <Label t="NOT THE BARE DVM SOCKET SK1" x={-32} y={-28} s={1} />
    <Label t="4-40 JACKSCREW" x={-40} y={25.5} s={0.9} />
    <Label t="4-40 JACKSCREW" x={40} y={25.5} s={0.9} />
    <Label t="BOOT" x={22.3} y={-25.3} s={0.9} />
    <Label t="RESET" x={-19.5} y={-28.3} s={0.9} />
    <Label t="PWR" x={34.1} y={-30.8} s={0.9} />
    <Label t="STAT" x={-7.5} y={-30.4} s={0.8} />
    <Label t="CLK" x={-13} y={-23.1} s={0.8} /><Label t="GND" x={-13} y={-20.6} s={0.8} /><Label t="DIO" x={-13} y={-18.1} s={0.8} />
    {/* K marks the cathode of each LED; the footprint's own bracket is at the anode */}
    <Label t="K" x={32.0} y={-30.8} s={0.8} /><Label t="K" x={-5.7} y={-30.4} s={0.8} /><Label t="K" x={-25.6} y={-5.0} s={0.8} />
    <Label t="J1" x={0} y={12.2} s={1} layer="bottom" />
    <Label t="J1 IS ON THE UNDERSIDE" x={0} y={29.6} s={1} /><Label t="J1 PIN 1" x={22} y={27.2} s={0.8} />
    {/* reference designators, positioned by scripts/place_labels.py */}
    {labels.map((l) => <Label key={l.t} {...l} />)}
    {children}
  </board>
)
export default () => <Design />
