export interface PartSpec {
  value: string
  mpn: string
  lcsc: string
  footprint: string
}

export const PARTS = {
  RP2354A: {
    value: "RP2354A",
    mpn: "RP2354A",
    lcsc: "C41378174",
    footprint: "QFN-60-EP_7x7mm_P0.4mm",
  },
  DD50P: {
    value: "DD50P 50-Way D-Sub Male",
    mpn: "DD50P364TXLF",
    lcsc: "C5402574",
    footprint: "DSUB-50_Male_Vertical_P2.76x2.84mm",
  },
  USBB_VERT: {
    value: "USB-B Vertical Female",
    mpn: "5787834-1",
    lcsc: "C592900",
    footprint: "USB_B_TE_5787834-1_Vertical",
  },
  SWD_HDR: {
    value: "1x3 Pin Header 2.54mm",
    mpn: "PZ254V-11-03P",
    lcsc: "C2937625",
    footprint: "PinHeader_1x03_P2.54mm_Vertical",
  },
  HCT165: {
    value: "74HCT165D",
    mpn: "74HCT165D,653",
    lcsc: "C456131",
    footprint: "SOIC-16_3.9x9.9mm_P1.27mm",
  },
  HC595: {
    value: "74HC595D",
    mpn: "74HC595D,118",
    lcsc: "C5947",
    footprint: "SOIC-16_3.9x9.9mm_P1.27mm",
  },
  TLP2361: {
    value: "TLP2361",
    mpn: "TLP2361(TPL,E",
    lcsc: "C107626",
    footprint: "SO6-5_Toshiba_11-4L1S",
  },
  IF0505S: {
    value: "IF0505S-1WR3",
    mpn: "IF0505S-1WR3",
    lcsc: "C7465211",
    footprint: "SIP-7_4Lead_19.65x6.0mm_P2.54mm",
  },
  LDO_3V3: {
    value: "AP2112K-3.3",
    mpn: "AP2112K-3.3TRG1",
    lcsc: "C23380830",
    footprint: "SOT-23-5",
  },
  USBLC6: {
    value: "USBLC6-2SC6",
    mpn: "USBLC6-2SC6",
    lcsc: "C2827654",
    footprint: "SOT-23-6",
  },
  AO3400A: {
    value: "AO3400A",
    mpn: "AO3400A",
    lcsc: "C20917",
    footprint: "SOT-23",
  },
  XTAL_12M: {
    value: "12MHz 20pF",
    mpn: "X322512MSB4SI",
    lcsc: "C9002",
    footprint: "Crystal_SMD_3225-4Pin",
  },
  IND_3U3: {
    value: "3.3uH",
    mpn: "SWPA3015S3R3MT",
    lcsc: "C48020",
    footprint: "L_Sunlord_SWPA3015",
  },
  TACT_SW: {
    value: "Tactile Switch",
    mpn: "TS-1187A-B-A-B",
    lcsc: "C318884",
    footprint: "SW_SPST_TS-1187A_5.1x5.1mm",
  },
  LED_GRN: {
    value: "Green LED",
    mpn: "XL-1608UGC-04",
    lcsc: "C965804",
    footprint: "0603",
  },
  R_27: {
    value: "27R",
    mpn: "0603WAF270JT5E",
    lcsc: "C25190",
    footprint: "0603",
  },
  R_33: {
    value: "33R",
    mpn: "0603WAF330JT5E",
    lcsc: "C23140",
    footprint: "0603",
  },
  R_330: {
    value: "330R",
    mpn: "0603WAF3300T5E",
    lcsc: "C23138",
    footprint: "0603",
  },
  R_680: {
    value: "680R",
    mpn: "0603WAF6800T5E",
    lcsc: "C23228",
    footprint: "0603",
  },
  R_1K: {
    value: "1k",
    mpn: "0603WAF1001T5E",
    lcsc: "C21190",
    footprint: "0603",
  },
  R_10K: {
    value: "10k",
    mpn: "0603WAF1002T5E",
    lcsc: "C25804",
    footprint: "0603",
  },
  R_220_1206: {
    value: "220R 0.25W",
    mpn: "RC1206FR-07220RL",
    lcsc: "C137353",
    footprint: "1206",
  },
  C_33P: {
    value: "33pF",
    mpn: "CL10C330JB8NNNC",
    lcsc: "C1663",
    footprint: "0603",
  },
  C_100N: {
    value: "100nF",
    mpn: "CC0603KRX7R9BB104",
    lcsc: "C14663",
    footprint: "0603",
  },
  C_4U7: {
    value: "4.7uF",
    mpn: "CL10A475KO8NNNC",
    lcsc: "C19666",
    footprint: "0603",
  },
  C_10U: {
    value: "10uF",
    mpn: "CL10A106KP8NNNC",
    lcsc: "C19702",
    footprint: "0603",
  },
} as const satisfies Record<string, PartSpec>
