import React from "react"
import {
  Crystal3225Footprint,
  DD50PFootprint,
  IF0505S1WR3Footprint,
  Inductor3015Footprint,
  RP2354AFootprint,
  SOIC16NarrowFootprint,
  TLP2361Footprint,
  TactSwitch5151Footprint,
  USBBVerticalFootprint,
} from "./footprints"
import { PARTS } from "./parts"

const RP2354A_PIN_LABELS = {
  pin1: "IOVDD_1",
  pin2: "GPIO0",
  pin3: "GPIO1",
  pin4: "GPIO2_SCK",
  pin5: "GPIO3_MOSI",
  pin6: "DVDD_6",
  pin7: "GPIO4_MISO",
  pin8: "GPIO5_RCLK",
  pin9: "GPIO6_PL",
  pin10: "GPIO7_OE",
  pin11: "IOVDD_11",
  pin12: "GPIO8_IRQ",
  pin13: "GPIO9",
  pin14: "GPIO10",
  pin15: "GPIO11",
  pin16: "GPIO12",
  pin17: "GPIO13",
  pin18: "GPIO14",
  pin19: "GPIO15",
  pin20: "IOVDD_20",
  pin21: "XIN",
  pin22: "XOUT",
  pin23: "DVDD_23",
  pin24: "SWCLK",
  pin25: "SWDIO",
  pin26: "RUN",
  pin27: "GPIO16",
  pin28: "GPIO17",
  pin29: "GPIO18",
  pin30: "IOVDD_30",
  pin31: "GPIO19",
  pin32: "GPIO20",
  pin33: "GPIO21",
  pin34: "GPIO22",
  pin35: "GPIO23",
  pin36: "GPIO24",
  pin37: "GPIO25_LED",
  pin38: "IOVDD_38",
  pin39: "DVDD_39",
  pin40: "GPIO26",
  pin41: "GPIO27",
  pin42: "GPIO28",
  pin43: "GPIO29",
  pin44: "ADC_AVDD",
  pin45: "IOVDD_45",
  pin46: "VREG_AVDD",
  pin47: "VREG_PGND",
  pin48: "VREG_LX",
  pin49: "VREG_VIN",
  pin50: "VREG_FB",
  pin51: "USB_DM",
  pin52: "USB_DP",
  pin53: "USB_OTP_VDD",
  pin54: "QSPI_IOVDD",
  pin55: "QSPI_SD3",
  pin56: "QSPI_SCLK",
  pin57: "QSPI_SD0",
  pin58: "QSPI_SD2",
  pin59: "QSPI_SD1",
  pin60: "QSPI_SS",
  pin61: "GND",
} as const

// Solartron 7075 Parallel BCD Interface Unit 70754 SKB 50-way D-Sub pin labels (Section 9, page 9.9)
const DSUB_PIN_LABELS = {
  pin1: "BCD_1E6",
  pin2: "BCD_8E5",
  pin3: "BCD_4E5",
  pin4: "BCD_2E5",
  pin5: "BCD_1E5",
  pin6: "BCD_8E4",
  pin7: "BCD_4E4",
  pin8: "BCD_2E4",
  pin9: "BCD_1E4",
  pin10: "BCD_8E3",
  pin11: "BCD_4E3",
  pin12: "BCD_2E3",
  pin13: "BCD_1E3",
  pin14: "BCD_8E2",
  pin15: "BCD_4E2",
  pin16: "BCD_2E2",
  pin17: "BCD_1E2",
  pin18: "BCD_8E1",
  pin19: "BCD_4E1",
  pin20: "BCD_2E1",
  pin21: "BCD_1E1",
  pin22: "BCD_8E0",
  pin23: "BCD_4E0",
  pin24: "BCD_2E0",
  pin25: "BCD_1E0",
  pin26: "POL_POS",
  pin27: "POL_NEG",
  pin28: "FUNC_OUT_AC",
  pin29: "FUNC_OUT_OHM",
  pin30: "RANGE_OUT_4",
  pin31: "RANGE_OUT_2",
  pin32: "RANGE_OUT_1",
  pin33: "PRINT_PULSE",
  pin34: "PRINT_LEVEL",
  pin35: "DATA_CAN_CHG",
  pin36: "OVERLOAD",
  pin37: "GND_ISO",
  pin38: "CMD_LOCKOUT_N",
  pin39: "CMD_SMP_CNT_N",
  pin40: "CMD_SMP_PLS",
  pin41: "CMD_RATIO_N",
  pin42: "CMD_FUNC_AC_N",
  pin43: "CMD_FUNC_OHM_N",
  pin44: "CMD_INT_4",
  pin45: "CMD_INT_2",
  pin46: "CMD_INT_1",
  pin47: "CMD_AUTORANGE_N",
  pin48: "CMD_RANGE_1",
  pin49: "CMD_RANGE_2",
  pin50: "CMD_RANGE_4",
} as const

const HCT165_PIN_LABELS = {
  pin1: "SH_LD_N",
  pin2: "CLK",
  pin3: "D4",
  pin4: "D5",
  pin5: "D6",
  pin6: "D7",
  pin7: "QH_N",
  pin8: "GND",
  pin9: "QH",
  pin10: "SER",
  pin11: "D0",
  pin12: "D1",
  pin13: "D2",
  pin14: "D3",
  pin15: "CLK_INH",
  pin16: "VCC",
} as const

const HC595_PIN_LABELS = {
  pin1: "QB",
  pin2: "QC",
  pin3: "QD",
  pin4: "QE",
  pin5: "QF",
  pin6: "QG",
  pin7: "QH",
  pin8: "GND",
  pin9: "QH_S",
  pin10: "SRCLR_N",
  pin11: "SRCLK",
  pin12: "RCLK",
  pin13: "OE_N",
  pin14: "SER",
  pin15: "QA",
  pin16: "VCC",
} as const

const TLP2361_PIN_LABELS = {
  pin1: "A",
  pin3: "K",
  pin4: "GND",
  pin5: "VO",
  pin6: "VCC",
} as const

// XL-1608UGC-04 (C965804) has Pin 1 = Cathode, Pin 2 = Anode
const LED_PIN_LABELS = {
  pin1: "cathode",
  pin2: "anode",
} as const

export default () => (
  <board
    width="110mm"
    height="76mm"
    layers={4}
    routeRemaining={true}
    title="Solartron 7075 RP2354A Opto-Isolated USB Interface"
  >
    {/* ===================================================================== */}
    {/* ISOLATION BARRIER KEEPOUT & SPLIT GROUND PLANES                       */}
    {/* Horizontal 4.4 mm isolation moat centered at y = -3.0 mm              */}
    {/* ===================================================================== */}
    <keepout
      shape="rect"
      pcbX={0}
      pcbY={-3.0}
      width="110mm"
      height="3.1mm"
      layers={["top", "bottom", "inner1", "inner2"]}
      allowTraces={false}
      allowPlacements={true}
      excludeRefs={["U10", "U11", "U12", "U13", "U14", "U15", "U16", "U17"]}
    />

    {/* Split ground pours on inner1 (strictly separated across y = -5.2 to -0.8 mm) */}
    <copperpour
      name="GND_USB_PLANE"
      layer="inner1"
      connectsTo="net.GND"
      clearance="0.25mm"
      outline={[
        { x: -54, y: -37 },
        { x: 54, y: -37 },
        { x: 54, y: -5.2 },
        { x: -54, y: -5.2 },
      ]}
    />
    <copperpour
      name="GND_ISO_PLANE"
      layer="inner1"
      connectsTo="net.GND_ISO"
      clearance="0.25mm"
      outline={[
        { x: -54, y: -0.8 },
        { x: 54, y: -0.8 },
        { x: 54, y: 37 },
        { x: -54, y: 37 },
      ]}
    />

    {/* Board Silkscreen Annotations */}
    <silkscreenline x1={-54} y1={-3.0} x2={54} y2={-3.0} strokeWidth="0.25mm" layer="top" />
    <silkscreenline x1={-54} y1={-3.0} x2={54} y2={-3.0} strokeWidth="0.25mm" layer="bottom" />
    <silkscreentext
      text="SOLARTRON 7075 USB INTERFACE (RP2354A)"
      pcbX={0}
      pcbY={35.2}
      fontSize="1.6mm"
      layer="top"
    />
    <silkscreentext
      text="ISOLATION BARRIER"
      pcbX={-44}
      pcbY={-1.6}
      fontSize="0.95mm"
      layer="top"
    />
    <silkscreentext
      text="SOLARTRON 7075 SIDE (+5V_ISO)"
      pcbX={-38}
      pcbY={33.0}
      fontSize="1.0mm"
      layer="top"
    />
    <silkscreentext
      text="USB / RP2354A SIDE (+3V3 / GND)"
      pcbX={-36}
      pcbY={-11.5}
      fontSize="1.0mm"
      layer="top"
    />
    <silkscreentext
      text="J1 DD50P ON BOTTOM - MATES TO 70754 SKB"
      pcbX={0}
      pcbY={13.5}
      fontSize="1.3mm"
      layer="bottom"
    />
    <silkscreentext text="RESET" pcbX={-44} pcbY={-13.8} fontSize="1.0mm" layer="top" />
    <silkscreentext text="BOOTSEL" pcbX={-44} pcbY={-33.5} fontSize="1.0mm" layer="top" />
    <silkscreentext text="USB-B" pcbX={39} pcbY={-32.5} fontSize="1.2mm" layer="top" />
    <silkscreentext text="SWD" pcbX={-28} pcbY={-19.5} fontSize="1.0mm" layer="top" />
    <silkscreentext text="U1 RP2354A" pcbX={0} pcbY={-34.8} fontSize="1.0mm" layer="top" />
    <silkscreentext text="U10 IF0505S" pcbX={48} pcbY={10.2} fontSize="0.9mm" layer="top" />

    {/* Schematic Section Titles */}
    <schematictext
      text="SOLARTRON 7075 RP2354A OPTO-ISOLATED USB INTERFACE"
      schX={0}
      schY={18}
      fontSize={0.55}
    />
    <schematictext text="USB / RP2354A DOMAIN (GND)" schX={-17} schY={16.5} fontSize={0.38} />
    <schematictext text="ISOLATION BARRIER" schX={0} schY={16.5} fontSize={0.38} />
    <schematictext text="SOLARTRON 70754 ISOLATED DOMAIN (GND_ISO)" schX={18} schY={16.5} fontSize={0.38} />

    {/* ===================================================================== */}
    {/* SECTION 1: USB-B CONNECTOR, ESD PROTECTION, AND 3.3V LDO              */}
    {/* ===================================================================== */}
    <chip
      name="J2"
      layer="top"
      manufacturerPartNumber={PARTS.USBB_VERT.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.USBB_VERT.lcsc] }}
      footprint={<USBBVerticalFootprint />}
      pinLabels={{
        pin1: "VBUS",
        pin2: "DM",
        pin3: "DP",
        pin4: "GND",
        pin5: "SH1",
        pin6: "SH2",
      }}
      pcbX={39}
      pcbY={-24}
      schX={-28}
      schY={11}
      schWidth={1.48}
      schPinArrangement={{
        rightSide: {
          direction: "top-to-bottom",
          pins: ["VBUS", "DM", "DP", "GND", "SH1", "SH2"],
        },
      }}
      connections={{
        VBUS: "net.VBUS",
        DM: "net.USB_DM_CONN",
        DP: "net.USB_DP_CONN",
        GND: "net.GND",
        SH1: "net.GND",
        SH2: "net.GND",
      }}
    />

    <chip
      name="D1"
      layer="top"
      manufacturerPartNumber={PARTS.USBLC6.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.USBLC6.lcsc] }}
      footprint="sot23_6"
      pinLabels={{
        pin1: "IO1_A",
        pin2: "GND",
        pin3: "IO2_A",
        pin4: "IO2_B",
        pin5: "VBUS",
        pin6: "IO1_B",
      }}
      pcbX={27}
      pcbY={-24}
      schX={-21}
      schY={11}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["IO1_A", "IO2_A", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["IO1_B", "IO2_B", "VBUS"] },
      }}
      connections={{
        IO1_A: "net.USB_DM_CONN",
        IO1_B: "net.USB_DM_ESD",
        IO2_A: "net.USB_DP_CONN",
        IO2_B: "net.USB_DP_ESD",
        VBUS: "net.VBUS",
        GND: "net.GND",
      }}
    />

    <resistor
      name="R1"
      resistance="27ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_27.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_27.lcsc] }}
      pcbX={18}
      pcbY={-21}
      schX={-15}
      schY={12}
      connections={{ pin1: "net.USB_DM_ESD", pin2: "net.USB_DM_MCU" }}
    />
    <resistor
      name="R2"
      resistance="27ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_27.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_27.lcsc] }}
      pcbX={18}
      pcbY={-24}
      schX={-15}
      schY={10}
      connections={{ pin1: "net.USB_DP_ESD", pin2: "net.USB_DP_MCU" }}
    />

    <chip
      name="U9"
      layer="top"
      manufacturerPartNumber={PARTS.LDO_3V3.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.LDO_3V3.lcsc] }}
      footprint="sot23_5"
      pinLabels={{
        pin1: "VIN",
        pin2: "GND",
        pin3: "EN",
        pin4: "NC",
        pin5: "VOUT",
      }}
      pcbX={38}
      pcbY={-12}
      schX={-24}
      schY={4.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VIN", "EN", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["VOUT", "NC"] },
      }}
      connections={{
        VIN: "net.VBUS",
        EN: "net.VBUS",
        GND: "net.GND",
        VOUT: "net.V3V3",
      }}
    />
    <capacitor
      name="C1"
      capacitance="10uF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_10U.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_10U.lcsc] }}
      pcbX={43}
      pcbY={-12}
      pcbRotation={90}
      schX={-28}
      schY={4.5}
      schRotation={-90}
      connections={{ pin1: "net.VBUS", pin2: "net.GND" }}
    />
    <capacitor
      name="C2"
      capacitance="10uF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_10U.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_10U.lcsc] }}
      pcbX={33}
      pcbY={-12}
      pcbRotation={90}
      schX={-20}
      schY={4.5}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />
    <capacitor
      name="C3"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={29}
      pcbY={-12}
      pcbRotation={90}
      schX={-17}
      schY={4.5}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />

    {/* ===================================================================== */}
    {/* SECTION 2: RP2354A MICROCONTROLLER & SUPPORT CIRCUITRY                */}
    {/* ===================================================================== */}
    <chip
      name="U1"
      layer="top"
      manufacturerPartNumber={PARTS.RP2354A.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.RP2354A.lcsc] }}
      footprint={<RP2354AFootprint />}
      pinLabels={RP2354A_PIN_LABELS}
      pcbX={0}
      pcbY={-22}
      pcbRotation={-90}
      schX={-13}
      schY={-3.5}
      schWidth={3.1}
      schHeight={4.2}
      schPinArrangement={{
        leftSide: {
          direction: "top-to-bottom",
          pins: [
            "USB_DM",
            "USB_DP",
            "XIN",
            "XOUT",
            "RUN",
            "QSPI_SS",
            "SWCLK",
            "SWDIO",
            "VREG_VIN",
            "VREG_AVDD",
            "VREG_LX",
            "VREG_FB",
            "VREG_PGND",
            "GND",
          ],
        },
        rightSide: {
          direction: "top-to-bottom",
          pins: [
            "IOVDD_1",
            "IOVDD_11",
            "IOVDD_20",
            "IOVDD_30",
            "IOVDD_38",
            "IOVDD_45",
            "ADC_AVDD",
            "USB_OTP_VDD",
            "QSPI_IOVDD",
            "DVDD_6",
            "DVDD_23",
            "DVDD_39",
            "GPIO2_SCK",
            "GPIO3_MOSI",
            "GPIO4_MISO",
            "GPIO5_RCLK",
            "GPIO6_PL",
            "GPIO7_OE",
            "GPIO8_IRQ",
            "GPIO25_LED",
          ],
        },
      }}
      connections={{
        IOVDD_1: "net.V3V3",
        IOVDD_11: "net.V3V3",
        IOVDD_20: "net.V3V3",
        IOVDD_30: "net.V3V3",
        IOVDD_38: "net.V3V3",
        IOVDD_45: "net.V3V3",
        ADC_AVDD: "net.V3V3",
        USB_OTP_VDD: "net.V3V3",
        QSPI_IOVDD: "net.V3V3",
        VREG_VIN: "net.V3V3",
        VREG_AVDD: "net.VREG_AVDD",
        VREG_PGND: "net.GND",
        VREG_LX: "net.VREG_LX",
        VREG_FB: "net.V1V1",
        DVDD_6: "net.V1V1",
        DVDD_23: "net.V1V1",
        DVDD_39: "net.V1V1",
        GND: "net.GND",
        USB_DM: "net.USB_DM_MCU",
        USB_DP: "net.USB_DP_MCU",
        XIN: "net.XTAL_IN",
        XOUT: "net.XTAL_XOUT",
        RUN: "net.MCU_RUN",
        QSPI_SS: "net.MCU_BOOTSEL",
        SWCLK: "net.SWCLK",
        SWDIO: "net.SWDIO",
        GPIO2_SCK: "net.MCU_SR_CLK",
        GPIO3_MOSI: "net.MCU_SR_MOSI",
        GPIO4_MISO: "net.MCU_SR_MISO",
        GPIO5_RCLK: "net.MCU_SR_RCLK",
        GPIO6_PL: "net.MCU_SR_PL",
        GPIO7_OE: "net.MCU_SR_OE",
        GPIO8_IRQ: "net.MCU_PRINT_IRQ_N",
        GPIO25_LED: "net.MCU_STATUS_LED",
      }}
    />

    {/* RP2354A Internal 1.1V SMPS */}
    <inductor
      name="L1"
      inductance="3.3uH"
      manufacturerPartNumber={PARTS.IND_3U3.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.IND_3U3.lcsc] }}
      footprint={<Inductor3015Footprint />}
      pcbX={11}
      pcbY={-17}
      schX={-23}
      schY={-7}
      connections={{ pin1: "net.VREG_LX", pin2: "net.V1V1" }}
    />
    <resistor
      name="R3"
      resistance="33ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_33.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_33.lcsc] }}
      pcbX={11}
      pcbY={-13}
      schX={-23}
      schY={-4}
      connections={{ pin1: "net.V3V3", pin2: "net.VREG_AVDD" }}
    />
    <capacitor
      name="C4"
      capacitance="4.7uF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_4U7.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_4U7.lcsc] }}
      pcbX={16}
      pcbY={-13}
      pcbRotation={90}
      schX={-27}
      schY={-4}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />
    <capacitor
      name="C5"
      capacitance="4.7uF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_4U7.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_4U7.lcsc] }}
      pcbX={19}
      pcbY={-13}
      pcbRotation={90}
      schX={-19.5}
      schY={-4}
      schRotation={-90}
      connections={{ pin1: "net.VREG_AVDD", pin2: "net.GND" }}
    />
    <capacitor
      name="C6"
      capacitance="4.7uF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_4U7.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_4U7.lcsc] }}
      pcbX={16}
      pcbY={-17}
      pcbRotation={90}
      schX={-19.5}
      schY={-7}
      schRotation={-90}
      connections={{ pin1: "net.V1V1", pin2: "net.GND" }}
    />
    <capacitor
      name="C7"
      capacitance="4.7uF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_4U7.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_4U7.lcsc] }}
      pcbX={-8}
      pcbY={-17}
      pcbRotation={90}
      schX={-27}
      schY={-7}
      schRotation={-90}
      connections={{ pin1: "net.V1V1", pin2: "net.GND" }}
    />

    {/* RP2354A 3.3V and 1.1V Decoupling Capacitors (placed cleanly below U1 in schematic) */}
    <capacitor
      name="C8"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-6}
      pcbY={-14}
      schX={-18}
      schY={-10.5}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />
    <capacitor
      name="C9"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={6}
      pcbY={-14}
      schX={-16}
      schY={-10.5}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />
    <capacitor
      name="C10"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-6}
      pcbY={-30}
      schX={-14}
      schY={-10.5}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />
    <capacitor
      name="C11"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={6}
      pcbY={-30}
      schX={-12}
      schY={-10.5}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />
    <capacitor
      name="C12"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={10}
      pcbY={-27}
      schX={-10}
      schY={-10.5}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />
    <capacitor
      name="C13"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={0}
      pcbY={-31}
      schX={-18}
      schY={-13.5}
      schRotation={-90}
      connections={{ pin1: "net.V1V1", pin2: "net.GND" }}
    />
    <capacitor
      name="C14"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-9}
      pcbY={-26}
      schX={-16}
      schY={-13.5}
      schRotation={-90}
      connections={{ pin1: "net.V1V1", pin2: "net.GND" }}
    />

    {/* 12 MHz Crystal Oscillator */}
    <chip
      name="Y1"
      layer="top"
      manufacturerPartNumber={PARTS.XTAL_12M.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.XTAL_12M.lcsc] }}
      footprint={<Crystal3225Footprint />}
      pinLabels={{ pin1: "OSC1", pin2: "GND1", pin3: "OSC2", pin4: "GND2" }}
      pcbX={-15}
      pcbY={-23}
      schX={-24}
      schY={0}
      connections={{
        OSC1: "net.XTAL_IN",
        GND1: "net.GND",
        OSC2: "net.XTAL_OUT",
        GND2: "net.GND",
      }}
    />
    <resistor
      name="R4"
      resistance="1kohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_1K.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_1K.lcsc] }}
      pcbX={-10}
      pcbY={-21}
      schX={-20}
      schY={-0.5}
      connections={{ pin1: "net.XTAL_XOUT", pin2: "net.XTAL_OUT" }}
    />
    <capacitor
      name="C15"
      capacitance="33pF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_33P.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_33P.lcsc] }}
      pcbX={-19}
      pcbY={-21}
      pcbRotation={90}
      schX={-28}
      schY={0.5}
      schRotation={-90}
      connections={{ pin1: "net.XTAL_IN", pin2: "net.GND" }}
    />
    <capacitor
      name="C16"
      capacitance="33pF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_33P.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_33P.lcsc] }}
      pcbX={-19}
      pcbY={-25}
      pcbRotation={90}
      schX={-28}
      schY={-1.8}
      schRotation={-90}
      connections={{ pin1: "net.XTAL_OUT", pin2: "net.GND" }}
    />

    {/* Reset (RUN), BOOTSEL, and SWD Debug Header */}
    <resistor
      name="R5"
      resistance="10kohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_10K.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_10K.lcsc] }}
      pcbX={-36}
      pcbY={-16}
      schX={-24}
      schY={-11}
      connections={{ pin1: "net.V3V3", pin2: "net.MCU_RUN" }}
    />
    <capacitor
      name="C17"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-36}
      pcbY={-20}
      schX={-21}
      schY={-11}
      schRotation={-90}
      connections={{ pin1: "net.MCU_RUN", pin2: "net.GND" }}
    />
    <chip
      name="SW1"
      layer="top"
      manufacturerPartNumber={PARTS.TACT_SW.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.TACT_SW.lcsc] }}
      footprint={<TactSwitch5151Footprint />}
      pinLabels={{ pin1: "A1", pin2: "A2", pin3: "B1", pin4: "B2" }}
      internallyConnectedPins={[
        ["A1", "A2"],
        ["B1", "B2"],
      ]}
      pcbX={-44}
      pcbY={-18}
      schX={-28}
      schY={-11}
      connections={{ A1: "net.MCU_RUN", B1: "net.GND" }}
    />
    <resistor
      name="R6"
      resistance="1kohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_1K.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_1K.lcsc] }}
      pcbX={-36}
      pcbY={-29}
      schX={-24}
      schY={-14.5}
      connections={{ pin1: "net.MCU_BOOTSEL", pin2: "net.BOOTSEL_SW" }}
    />
    <chip
      name="SW2"
      layer="top"
      manufacturerPartNumber={PARTS.TACT_SW.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.TACT_SW.lcsc] }}
      footprint={<TactSwitch5151Footprint />}
      pinLabels={{ pin1: "A1", pin2: "A2", pin3: "B1", pin4: "B2" }}
      internallyConnectedPins={[
        ["A1", "A2"],
        ["B1", "B2"],
      ]}
      pcbX={-44}
      pcbY={-29}
      schX={-28}
      schY={-14.5}
      connections={{ A1: "net.BOOTSEL_SW", B1: "net.GND" }}
    />
    <pinheader
      name="J3"
      pinCount={3}
      pitch="2.54mm"
      gender="male"
      manufacturerPartNumber={PARTS.SWD_HDR.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.SWD_HDR.lcsc] }}
      pcbX={-28}
      pcbY={-24}
      pcbRotation={90}
      schX={-24}
      schY={-18}
      pinLabels={{ pin1: "SWCLK", pin2: "GND", pin3: "SWDIO" }}
      connections={{
        pin1: "net.SWCLK",
        pin2: "net.GND",
        pin3: "net.SWDIO",
      }}
    />

    {/* MCU Side Status & Power LEDs (C965804: pin1=cathode, pin2=anode) */}
    <resistor
      name="R13"
      resistance="1kohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_1K.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_1K.lcsc] }}
      pcbX={-18}
      pcbY={-32}
      schX={-14}
      schY={-16.5}
      connections={{ pin1: "net.MCU_STATUS_LED", pin2: "net.LED_STAT_A" }}
    />
    <led
      name="D3"
      color="green"
      footprint="0603"
      pinLabels={LED_PIN_LABELS}
      manufacturerPartNumber={PARTS.LED_GRN.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.LED_GRN.lcsc] }}
      pcbX={-13}
      pcbY={-32}
      schX={-11}
      schY={-16.5}
      connections={{ anode: "net.LED_STAT_A", cathode: "net.GND" }}
    />
    <resistor
      name="R14"
      resistance="1kohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_1K.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_1K.lcsc] }}
      pcbX={-28}
      pcbY={-33}
      schX={-14}
      schY={-19}
      connections={{ pin1: "net.V3V3", pin2: "net.LED_3V3_A" }}
    />
    <led
      name="D2"
      color="green"
      footprint="0603"
      pinLabels={LED_PIN_LABELS}
      manufacturerPartNumber={PARTS.LED_GRN.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.LED_GRN.lcsc] }}
      pcbX={-23}
      pcbY={-33}
      schX={-11}
      schY={-19}
      connections={{ anode: "net.LED_3V3_A", cathode: "net.GND" }}
    />

    {/* ===================================================================== */}
    {/* SECTION 3: ISOLATION BARRIER (U10 DC-DC + U11..U17 OPTOCOUPLERS)      */}
    {/* ===================================================================== */}

    <chip
      name="U10"
      layer="top"
      manufacturerPartNumber={PARTS.IF0505S.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.IF0505S.lcsc] }}
      footprint={<IF0505S1WR3Footprint />}
      pinLabels={{
        pin1: "VIN",
        pin2: "GND",
        pin4: "GND_ISO",
        pin6: "VOUT_ISO",
      }}
      pcbX={48}
      pcbY={-3.0}
      pcbRotation={90}
      schX={0}
      schY={13.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VIN", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["VOUT_ISO", "GND_ISO"] },
      }}
      connections={{
        VIN: "net.VBUS",
        GND: "net.GND",
        GND_ISO: "net.GND_ISO",
        VOUT_ISO: "net.V5_ISO",
      }}
    />
    <capacitor
      name="C18"
      capacitance="4.7uF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_4U7.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_4U7.lcsc] }}
      pcbX={48}
      pcbY={-12}
      schX={-4}
      schY={13.5}
      schRotation={-90}
      connections={{ pin1: "net.VBUS", pin2: "net.GND" }}
    />
    <capacitor
      name="C19"
      capacitance="10uF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_10U.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_10U.lcsc] }}
      pcbX={48}
      pcbY={12.5}
      schX={4}
      schY={13.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />
    <capacitor
      name="C20"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={48}
      pcbY={15.5}
      schX={6}
      schY={13.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />
    <resistor
      name="R21"
      resistance="220ohm"
      footprint="1206"
      manufacturerPartNumber={PARTS.R_220_1206.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_220_1206.lcsc] }}
      pcbX={48}
      pcbY={20}
      schX={8}
      schY={13.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />
    <resistor
      name="R20"
      resistance="1kohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_1K.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_1K.lcsc] }}
      pcbX={48}
      pcbY={24}
      schX={10.5}
      schY={14}
      connections={{ pin1: "net.V5_ISO", pin2: "net.LED_ISO_A" }}
    />
    <led
      name="D4"
      color="green"
      footprint="0603"
      pinLabels={LED_PIN_LABELS}
      manufacturerPartNumber={PARTS.LED_GRN.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.LED_GRN.lcsc] }}
      pcbX={48}
      pcbY={27}
      schX={13}
      schY={14}
      connections={{ anode: "net.LED_ISO_A", cathode: "net.GND_ISO" }}
    />

    {/* U11: SR_CLK Optocoupler (MCU -> ISO) */}
    <resistor
      name="R7"
      resistance="330ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_330.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_330.lcsc] }}
      pcbX={-30}
      pcbY={-9.5}
      schX={-4.5}
      schY={9.5}
      connections={{ pin1: "net.MCU_SR_CLK", pin2: "net.OPTO11_A" }}
    />
    <chip
      name="U11"
      layer="top"
      manufacturerPartNumber={PARTS.TLP2361.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.TLP2361.lcsc] }}
      footprint={<TLP2361Footprint />}
      pinLabels={TLP2361_PIN_LABELS}
      pcbX={-30}
      pcbY={-3.0}
      pcbRotation={90}
      schX={0}
      schY={9.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["A", "K"] },
        rightSide: { direction: "top-to-bottom", pins: ["VCC", "VO", "GND"] },
      }}
      connections={{
        A: "net.OPTO11_A",
        K: "net.GND",
        VCC: "net.V5_ISO",
        VO: "net.ISO_SCK",
        GND: "net.GND_ISO",
      }}
    />
    <capacitor
      name="C21"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-30}
      pcbY={2.5}
      schX={4.5}
      schY={9.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    {/* U12: SR_MOSI Optocoupler (MCU -> ISO) */}
    <resistor
      name="R8"
      resistance="330ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_330.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_330.lcsc] }}
      pcbX={-20}
      pcbY={-9.5}
      schX={-4.5}
      schY={5.5}
      connections={{ pin1: "net.MCU_SR_MOSI", pin2: "net.OPTO12_A" }}
    />
    <chip
      name="U12"
      layer="top"
      manufacturerPartNumber={PARTS.TLP2361.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.TLP2361.lcsc] }}
      footprint={<TLP2361Footprint />}
      pinLabels={TLP2361_PIN_LABELS}
      pcbX={-20}
      pcbY={-3.0}
      pcbRotation={90}
      schX={0}
      schY={5.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["A", "K"] },
        rightSide: { direction: "top-to-bottom", pins: ["VCC", "VO", "GND"] },
      }}
      connections={{
        A: "net.OPTO12_A",
        K: "net.GND",
        VCC: "net.V5_ISO",
        VO: "net.ISO_MOSI",
        GND: "net.GND_ISO",
      }}
    />
    <capacitor
      name="C22"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-20}
      pcbY={2.5}
      schX={4.5}
      schY={5.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    {/* U13: SR_RCLK Optocoupler (MCU -> ISO) */}
    <resistor
      name="R9"
      resistance="330ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_330.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_330.lcsc] }}
      pcbX={-10}
      pcbY={-9.5}
      schX={-4.5}
      schY={1.5}
      connections={{ pin1: "net.MCU_SR_RCLK", pin2: "net.OPTO13_A" }}
    />
    <chip
      name="U13"
      layer="top"
      manufacturerPartNumber={PARTS.TLP2361.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.TLP2361.lcsc] }}
      footprint={<TLP2361Footprint />}
      pinLabels={TLP2361_PIN_LABELS}
      pcbX={-10}
      pcbY={-3.0}
      pcbRotation={90}
      schX={0}
      schY={1.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["A", "K"] },
        rightSide: { direction: "top-to-bottom", pins: ["VCC", "VO", "GND"] },
      }}
      connections={{
        A: "net.OPTO13_A",
        K: "net.GND",
        VCC: "net.V5_ISO",
        VO: "net.ISO_RCLK",
        GND: "net.GND_ISO",
      }}
    />
    <capacitor
      name="C23"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-10}
      pcbY={2.5}
      schX={4.5}
      schY={1.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    {/* U14: SR_PL Optocoupler (MCU -> ISO) */}
    <resistor
      name="R10"
      resistance="330ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_330.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_330.lcsc] }}
      pcbX={0}
      pcbY={-9.5}
      schX={-4.5}
      schY={-2.5}
      connections={{ pin1: "net.MCU_SR_PL", pin2: "net.OPTO14_A" }}
    />
    <chip
      name="U14"
      layer="top"
      manufacturerPartNumber={PARTS.TLP2361.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.TLP2361.lcsc] }}
      footprint={<TLP2361Footprint />}
      pinLabels={TLP2361_PIN_LABELS}
      pcbX={0}
      pcbY={-3.0}
      pcbRotation={90}
      schX={0}
      schY={-2.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["A", "K"] },
        rightSide: { direction: "top-to-bottom", pins: ["VCC", "VO", "GND"] },
      }}
      connections={{
        A: "net.OPTO14_A",
        K: "net.GND",
        VCC: "net.V5_ISO",
        VO: "net.ISO_PL_N",
        GND: "net.GND_ISO",
      }}
    />
    <capacitor
      name="C24"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={0}
      pcbY={2.5}
      schX={4.5}
      schY={-2.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    {/* U15: SR_OE Optocoupler (MCU -> ISO) */}
    <resistor
      name="R12"
      resistance="10kohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_10K.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_10K.lcsc] }}
      pcbX={6}
      pcbY={-11.5}
      schX={-7}
      schY={-6.5}
      schRotation={-90}
      connections={{ pin1: "net.MCU_SR_OE", pin2: "net.GND" }}
    />
    <resistor
      name="R11"
      resistance="330ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_330.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_330.lcsc] }}
      pcbX={10}
      pcbY={-9.5}
      schX={-4.5}
      schY={-6.5}
      connections={{ pin1: "net.MCU_SR_OE", pin2: "net.OPTO15_A" }}
    />
    <chip
      name="U15"
      layer="top"
      manufacturerPartNumber={PARTS.TLP2361.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.TLP2361.lcsc] }}
      footprint={<TLP2361Footprint />}
      pinLabels={TLP2361_PIN_LABELS}
      pcbX={10}
      pcbY={-3.0}
      pcbRotation={90}
      schX={0}
      schY={-6.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["A", "K"] },
        rightSide: { direction: "top-to-bottom", pins: ["VCC", "VO", "GND"] },
      }}
      connections={{
        A: "net.OPTO15_A",
        K: "net.GND",
        VCC: "net.V5_ISO",
        VO: "net.ISO_OE_N",
        GND: "net.GND_ISO",
      }}
    />
    <capacitor
      name="C25"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={10}
      pcbY={2.5}
      schX={4.5}
      schY={-6.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />
    <resistor
      name="R15"
      resistance="10kohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_10K.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_10K.lcsc] }}
      pcbX={14}
      pcbY={2.5}
      schX={7}
      schY={-6.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.ISO_OE_N" }}
    />

    {/* U16: SR_MISO Optocoupler (ISO -> MCU) */}
    <resistor
      name="R16"
      resistance="680ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_680.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_680.lcsc] }}
      pcbX={20}
      pcbY={2.5}
      schX={4.5}
      schY={-10.5}
      connections={{ pin1: "net.ISO_MISO_N", pin2: "net.OPTO16_A" }}
    />
    <chip
      name="U16"
      layer="top"
      manufacturerPartNumber={PARTS.TLP2361.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.TLP2361.lcsc] }}
      footprint={<TLP2361Footprint />}
      pinLabels={TLP2361_PIN_LABELS}
      pcbX={20}
      pcbY={-3.0}
      pcbRotation={-90}
      schX={0}
      schY={-10.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VCC", "VO", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["A", "K"] },
      }}
      connections={{
        A: "net.OPTO16_A",
        K: "net.GND_ISO",
        VCC: "net.V3V3",
        VO: "net.MCU_SR_MISO",
        GND: "net.GND",
      }}
    />
    <capacitor
      name="C26"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={20}
      pcbY={-9.5}
      schX={-4.5}
      schY={-10.5}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />

    {/* U17: PRINT_IRQ Optocoupler (ISO -> MCU, buffered by Q1 AO3400A) */}
    <chip
      name="Q1"
      layer="top"
      manufacturerPartNumber={PARTS.AO3400A.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.AO3400A.lcsc] }}
      footprint="sot23"
      pinLabels={{ pin1: "G", pin2: "S", pin3: "D" }}
      pcbX={40}
      pcbY={21}
      schX={7.5}
      schY={-15}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["D", "S"] },
        rightSide: { direction: "top-to-bottom", pins: ["G"] },
      }}
      connections={{
        G: "net.PRINT_LEVEL",
        S: "net.GND_ISO",
        D: "net.OPTO17_K",
      }}
    />
    <resistor
      name="R17"
      resistance="680ohm"
      footprint="0603"
      manufacturerPartNumber={PARTS.R_680.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.R_680.lcsc] }}
      pcbX={40}
      pcbY={17.5}
      schX={4.5}
      schY={-14.5}
      connections={{ pin1: "net.V5_ISO", pin2: "net.OPTO17_A" }}
    />
    <chip
      name="U17"
      layer="top"
      manufacturerPartNumber={PARTS.TLP2361.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.TLP2361.lcsc] }}
      footprint={<TLP2361Footprint />}
      pinLabels={TLP2361_PIN_LABELS}
      pcbX={30}
      pcbY={-3.0}
      pcbRotation={-90}
      schX={0}
      schY={-15}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VCC", "VO", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["A", "K"] },
      }}
      connections={{
        A: "net.OPTO17_A",
        K: "net.OPTO17_K",
        VCC: "net.V3V3",
        VO: "net.MCU_PRINT_IRQ_N",
        GND: "net.GND",
      }}
    />
    <capacitor
      name="C27"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={30}
      pcbY={-9.5}
      schX={-4.5}
      schY={-15}
      schRotation={-90}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }}
    />

    {/* ===================================================================== */}
    {/* SECTION 4: SOLARTRON ISOLATED SHIFT REGISTERS (U2..U8) & 50-WAY DSUB  */}
    {/* ===================================================================== */}

    <chip
      name="U2"
      layer="top"
      manufacturerPartNumber={PARTS.HCT165.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.HCT165.lcsc] }}
      footprint={<SOIC16NarrowFootprint />}
      pinLabels={HCT165_PIN_LABELS}
      pcbX={26}
      pcbY={9}
      schX={14.5}
      schY={9.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VCC", "SH_LD_N", "CLK", "CLK_INH", "SER", "QH", "QH_N", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"] },
      }}
      connections={{
        VCC: "net.V5_ISO",
        GND: "net.GND_ISO",
        SH_LD_N: "net.ISO_PL_N",
        CLK: "net.ISO_SCK",
        CLK_INH: "net.GND_ISO",
        SER: "net.GND_ISO",
        QH: "net.SR165_1_TO_2",
        D0: "net.BCD_1E6",
        D1: "net.BCD_8E5",
        D2: "net.BCD_4E5",
        D3: "net.BCD_2E5",
        D4: "net.BCD_1E5",
        D5: "net.BCD_8E4",
        D6: "net.BCD_4E4",
        D7: "net.BCD_2E4",
      }}
    />
    <capacitor
      name="C28"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={26}
      pcbY={15.2}
      schX={10.5}
      schY={9.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    <chip
      name="U3"
      layer="top"
      manufacturerPartNumber={PARTS.HCT165.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.HCT165.lcsc] }}
      footprint={<SOIC16NarrowFootprint />}
      pinLabels={HCT165_PIN_LABELS}
      pcbX={2}
      pcbY={9}
      schX={14.5}
      schY={4.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VCC", "SH_LD_N", "CLK", "CLK_INH", "SER", "QH", "QH_N", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"] },
      }}
      connections={{
        VCC: "net.V5_ISO",
        GND: "net.GND_ISO",
        SH_LD_N: "net.ISO_PL_N",
        CLK: "net.ISO_SCK",
        CLK_INH: "net.GND_ISO",
        SER: "net.SR165_1_TO_2",
        QH: "net.SR165_2_TO_3",
        D0: "net.BCD_1E4",
        D1: "net.BCD_8E3",
        D2: "net.BCD_4E3",
        D3: "net.BCD_2E3",
        D4: "net.BCD_1E3",
        D5: "net.BCD_8E2",
        D6: "net.BCD_4E2",
        D7: "net.BCD_2E2",
      }}
    />
    <capacitor
      name="C29"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={2}
      pcbY={15.2}
      schX={10.5}
      schY={4.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    <chip
      name="U4"
      layer="top"
      manufacturerPartNumber={PARTS.HCT165.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.HCT165.lcsc] }}
      footprint={<SOIC16NarrowFootprint />}
      pinLabels={HCT165_PIN_LABELS}
      pcbX={14}
      pcbY={9}
      schX={14.5}
      schY={-0.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VCC", "SH_LD_N", "CLK", "CLK_INH", "SER", "QH", "QH_N", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"] },
      }}
      connections={{
        VCC: "net.V5_ISO",
        GND: "net.GND_ISO",
        SH_LD_N: "net.ISO_PL_N",
        CLK: "net.ISO_SCK",
        CLK_INH: "net.GND_ISO",
        SER: "net.SR165_2_TO_3",
        QH: "net.SR165_3_TO_4",
        D0: "net.BCD_1E2",
        D1: "net.BCD_8E1",
        D2: "net.BCD_4E1",
        D3: "net.BCD_2E1",
        D4: "net.BCD_1E1",
        D5: "net.BCD_8E0",
        D6: "net.BCD_4E0",
        D7: "net.BCD_2E0",
      }}
    />
    <capacitor
      name="C30"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={14}
      pcbY={15.2}
      schX={10.5}
      schY={-0.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    <chip
      name="U5"
      layer="top"
      manufacturerPartNumber={PARTS.HCT165.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.HCT165.lcsc] }}
      footprint={<SOIC16NarrowFootprint />}
      pinLabels={HCT165_PIN_LABELS}
      pcbX={-10}
      pcbY={9}
      schX={14.5}
      schY={-5.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VCC", "SH_LD_N", "CLK", "CLK_INH", "SER", "QH", "QH_N", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"] },
      }}
      connections={{
        VCC: "net.V5_ISO",
        GND: "net.GND_ISO",
        SH_LD_N: "net.ISO_PL_N",
        CLK: "net.ISO_SCK",
        CLK_INH: "net.GND_ISO",
        SER: "net.SR165_3_TO_4",
        QH: "net.SR165_4_TO_5",
        D0: "net.BCD_1E0",
        D1: "net.POL_POS",
        D2: "net.POL_NEG",
        D3: "net.FUNC_OUT_AC",
        D4: "net.FUNC_OUT_OHM",
        D5: "net.RANGE_OUT_4",
        D6: "net.RANGE_OUT_2",
        D7: "net.RANGE_OUT_1",
      }}
    />
    <capacitor
      name="C31"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-10}
      pcbY={15.2}
      schX={10.5}
      schY={-5.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    <chip
      name="U6"
      layer="top"
      manufacturerPartNumber={PARTS.HCT165.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.HCT165.lcsc] }}
      footprint={<SOIC16NarrowFootprint />}
      pinLabels={HCT165_PIN_LABELS}
      pcbX={38}
      pcbY={9}
      schX={14.5}
      schY={-10.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VCC", "SH_LD_N", "CLK", "CLK_INH", "SER", "QH", "QH_N", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"] },
      }}
      connections={{
        VCC: "net.V5_ISO",
        GND: "net.GND_ISO",
        SH_LD_N: "net.ISO_PL_N",
        CLK: "net.ISO_SCK",
        CLK_INH: "net.GND_ISO",
        SER: "net.SR165_4_TO_5",
        QH_N: "net.ISO_MISO_N",
        D0: "net.PRINT_PULSE",
        D1: "net.PRINT_LEVEL",
        D2: "net.DATA_CAN_CHG",
        D3: "net.OVERLOAD",
        D4: "net.GND_ISO",
        D5: "net.GND_ISO",
        D6: "net.GND_ISO",
        D7: "net.GND_ISO",
      }}
    />
    <capacitor
      name="C32"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={38}
      pcbY={15.2}
      schX={10.5}
      schY={-10.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    <chip
      name="U7"
      layer="top"
      manufacturerPartNumber={PARTS.HC595.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.HC595.lcsc] }}
      footprint={<SOIC16NarrowFootprint />}
      pinLabels={HC595_PIN_LABELS}
      pcbX={-24}
      pcbY={9}
      schX={14.5}
      schY={-15.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VCC", "SER", "SRCLK", "RCLK", "OE_N", "SRCLR_N", "QH_S", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["QA", "QB", "QC", "QD", "QE", "QF", "QG", "QH"] },
      }}
      connections={{
        VCC: "net.V5_ISO",
        GND: "net.GND_ISO",
        SER: "net.ISO_MOSI",
        SRCLK: "net.ISO_SCK",
        RCLK: "net.ISO_RCLK",
        OE_N: "net.ISO_OE_N",
        SRCLR_N: "net.V5_ISO",
        QH_S: "net.SR595_1_TO_2",
        QA: "net.CMD_LOCKOUT_N",
        QB: "net.CMD_SMP_CNT_N",
        QC: "net.CMD_SMP_PLS",
        QD: "net.CMD_RATIO_N",
        QE: "net.CMD_FUNC_AC_N",
        QF: "net.CMD_FUNC_OHM_N",
        QG: "net.CMD_INT_4",
        QH: "net.CMD_INT_2",
      }}
    />
    <capacitor
      name="C33"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-24}
      pcbY={15.2}
      schX={10.5}
      schY={-15.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    <chip
      name="U8"
      layer="top"
      manufacturerPartNumber={PARTS.HC595.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.HC595.lcsc] }}
      footprint={<SOIC16NarrowFootprint />}
      pinLabels={HC595_PIN_LABELS}
      pcbX={-38}
      pcbY={9}
      schX={14.5}
      schY={-20.5}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VCC", "SER", "SRCLK", "RCLK", "OE_N", "SRCLR_N", "QH_S", "GND"] },
        rightSide: { direction: "top-to-bottom", pins: ["QA", "QB", "QC", "QD", "QE", "QF", "QG", "QH"] },
      }}
      connections={{
        VCC: "net.V5_ISO",
        GND: "net.GND_ISO",
        SER: "net.SR595_1_TO_2",
        SRCLK: "net.ISO_SCK",
        RCLK: "net.ISO_RCLK",
        OE_N: "net.ISO_OE_N",
        SRCLR_N: "net.V5_ISO",
        QA: "net.CMD_INT_1",
        QB: "net.CMD_AUTORANGE_N",
        QC: "net.CMD_RANGE_1",
        QD: "net.CMD_RANGE_2",
        QE: "net.CMD_RANGE_4",
      }}
    />
    <capacitor
      name="C34"
      capacitance="100nF"
      footprint="0603"
      manufacturerPartNumber={PARTS.C_100N.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.C_100N.lcsc] }}
      pcbX={-38}
      pcbY={15.2}
      schX={10.5}
      schY={-20.5}
      schRotation={-90}
      connections={{ pin1: "net.V5_ISO", pin2: "net.GND_ISO" }}
    />

    {/* J1: 50-Way Male Vertical PCB-Mount D-Sub Connector (DD50P364TXLF, Bottom Side) */}
    <chip
      name="J1"
      layer="bottom"
      manufacturerPartNumber={PARTS.DD50P.mpn}
      supplierPartNumbers={{ jlcpcb: [PARTS.DD50P.lcsc] }}
      footprint={<DD50PFootprint />}
      pinLabels={DSUB_PIN_LABELS}
      pcbX={0}
      pcbY={24}
      schX={22.5}
      schY={-3.5}
      schWidth={3.29}
      schHeight={5.6}
      schPinArrangement={{
        leftSide: {
          direction: "top-to-bottom",
          pins: [
            "BCD_1E6",
            "BCD_8E5",
            "BCD_4E5",
            "BCD_2E5",
            "BCD_1E5",
            "BCD_8E4",
            "BCD_4E4",
            "BCD_2E4",
            "BCD_1E4",
            "BCD_8E3",
            "BCD_4E3",
            "BCD_2E3",
            "BCD_1E3",
            "BCD_8E2",
            "BCD_4E2",
            "BCD_2E2",
            "BCD_1E2",
            "BCD_8E1",
            "BCD_4E1",
            "BCD_2E1",
            "BCD_1E1",
            "BCD_8E0",
            "BCD_4E0",
            "BCD_2E0",
            "BCD_1E0",
          ],
        },
        rightSide: {
          direction: "top-to-bottom",
          pins: [
            "POL_POS",
            "POL_NEG",
            "FUNC_OUT_AC",
            "FUNC_OUT_OHM",
            "RANGE_OUT_4",
            "RANGE_OUT_2",
            "RANGE_OUT_1",
            "PRINT_PULSE",
            "PRINT_LEVEL",
            "DATA_CAN_CHG",
            "OVERLOAD",
            "GND_ISO",
            "CMD_LOCKOUT_N",
            "CMD_SMP_CNT_N",
            "CMD_SMP_PLS",
            "CMD_RATIO_N",
            "CMD_FUNC_AC_N",
            "CMD_FUNC_OHM_N",
            "CMD_INT_4",
            "CMD_INT_2",
            "CMD_INT_1",
            "CMD_AUTORANGE_N",
            "CMD_RANGE_1",
            "CMD_RANGE_2",
            "CMD_RANGE_4",
          ],
        },
      }}
      connections={{
        BCD_1E6: "net.BCD_1E6",
        BCD_8E5: "net.BCD_8E5",
        BCD_4E5: "net.BCD_4E5",
        BCD_2E5: "net.BCD_2E5",
        BCD_1E5: "net.BCD_1E5",
        BCD_8E4: "net.BCD_8E4",
        BCD_4E4: "net.BCD_4E4",
        BCD_2E4: "net.BCD_2E4",
        BCD_1E4: "net.BCD_1E4",
        BCD_8E3: "net.BCD_8E3",
        BCD_4E3: "net.BCD_4E3",
        BCD_2E3: "net.BCD_2E3",
        BCD_1E3: "net.BCD_1E3",
        BCD_8E2: "net.BCD_8E2",
        BCD_4E2: "net.BCD_4E2",
        BCD_2E2: "net.BCD_2E2",
        BCD_1E2: "net.BCD_1E2",
        BCD_8E1: "net.BCD_8E1",
        BCD_4E1: "net.BCD_4E1",
        BCD_2E1: "net.BCD_2E1",
        BCD_1E1: "net.BCD_1E1",
        BCD_8E0: "net.BCD_8E0",
        BCD_4E0: "net.BCD_4E0",
        BCD_2E0: "net.BCD_2E0",
        BCD_1E0: "net.BCD_1E0",
        POL_POS: "net.POL_POS",
        POL_NEG: "net.POL_NEG",
        FUNC_OUT_AC: "net.FUNC_OUT_AC",
        FUNC_OUT_OHM: "net.FUNC_OUT_OHM",
        RANGE_OUT_4: "net.RANGE_OUT_4",
        RANGE_OUT_2: "net.RANGE_OUT_2",
        RANGE_OUT_1: "net.RANGE_OUT_1",
        PRINT_PULSE: "net.PRINT_PULSE",
        PRINT_LEVEL: "net.PRINT_LEVEL",
        DATA_CAN_CHG: "net.DATA_CAN_CHG",
        OVERLOAD: "net.OVERLOAD",
        GND_ISO: "net.GND_ISO",
        CMD_LOCKOUT_N: "net.CMD_LOCKOUT_N",
        CMD_SMP_CNT_N: "net.CMD_SMP_CNT_N",
        CMD_SMP_PLS: "net.CMD_SMP_PLS",
        CMD_RATIO_N: "net.CMD_RATIO_N",
        CMD_FUNC_AC_N: "net.CMD_FUNC_AC_N",
        CMD_FUNC_OHM_N: "net.CMD_FUNC_OHM_N",
        CMD_INT_4: "net.CMD_INT_4",
        CMD_INT_2: "net.CMD_INT_2",
        CMD_INT_1: "net.CMD_INT_1",
        CMD_AUTORANGE_N: "net.CMD_AUTORANGE_N",
        CMD_RANGE_1: "net.CMD_RANGE_1",
        CMD_RANGE_2: "net.CMD_RANGE_2",
        CMD_RANGE_4: "net.CMD_RANGE_4",
      }}
    />
  </board>
)
