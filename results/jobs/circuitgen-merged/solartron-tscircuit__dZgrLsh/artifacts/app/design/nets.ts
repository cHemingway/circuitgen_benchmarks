/** Solartron 7075 / 70754 interface unit, connector SKB (service manual section 9, p9.9). */
export const DSUB: Record<number, string> = {
  1: "BCD6_1",
  2: "BCD5_8", 3: "BCD5_4", 4: "BCD5_2", 5: "BCD5_1",
  6: "BCD4_8", 7: "BCD4_4", 8: "BCD4_2", 9: "BCD4_1",
  10: "BCD3_8", 11: "BCD3_4", 12: "BCD3_2", 13: "BCD3_1",
  14: "BCD2_8", 15: "BCD2_4", 16: "BCD2_2", 17: "BCD2_1",
  18: "BCD1_8", 19: "BCD1_4", 20: "BCD1_2", 21: "BCD1_1",
  22: "BCD0_8", 23: "BCD0_4", 24: "BCD0_2", 25: "BCD0_1",
  26: "POL_POS", 27: "POL_NEG", 28: "FUNC_OUT_AC_N", 29: "FUNC_OUT_OHM_N",
  30: "RANGE_OUT_4", 31: "RANGE_OUT_2", 32: "RANGE_OUT_1",
  33: "PRINT_PULSE", 34: "PRINT_LEVEL", 35: "DATA_CAN_CHANGE_N", 36: "OVERLOAD",
  37: "GND_ISO",
  38: "FP_LOCKOUT_N", 39: "SAMPLE_CONTACT_N", 40: "SAMPLE_PULSE", 41: "RATIO_N",
  42: "FUNC_CMD_AC_N", 43: "FUNC_CMD_OHM_N",
  44: "INT_CMD_4", 45: "INT_CMD_2", 46: "INT_CMD_1",
  47: "AUTORANGE_N", 48: "RANGE_CMD_1", 49: "RANGE_CMD_2", 50: "RANGE_CMD_4",
}

/** Meter outputs in the order the connector pins lie across the board, right to left. */
export const INPUT_ORDER = [
  1, 18, 34, 2, 19, 35, 3, 20,
  36, 4, 21, 5, 22, 6, 23, 7,
  24, 8, 25, 9, 26, 10, 27, 11,
  28, 12, 29, 13, 30, 14, 31, 15,
  32, 16, 33, 17,
]

/** 74HCT165 data inputs taken by the 8 signals of a chip: even ones above the chip, odd ones below. */
export const HC165_SLOTS = ["D0", "D7", "D1", "D6", "D2", "D5", "D3", "D4"] as const

/** TPIC6B595 drain -> D-sub pin. */
export const DRAINS_U11: Record<string, number> = {
  DRAIN0: 41, DRAIN1: 40, DRAIN2: 39, DRAIN3: 38, DRAIN4: 43, DRAIN5: 44, DRAIN6: 45, DRAIN7: 46,
}
export const DRAINS_U12: Record<string, number> = {
  DRAIN3: 42, DRAIN4: 47, DRAIN5: 48, DRAIN6: 49, DRAIN7: 50,
}
