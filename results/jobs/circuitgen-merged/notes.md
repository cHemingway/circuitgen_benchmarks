- **One run per combination**, so small gaps mean little. Run again, a model could swap places with its neighbours.
- **Astra had a clearer brief.** Its first two boards were for the wrong 50-way connector, because the brief didn't say that the
  70754 interface unit is fitted. The brief was corrected and only Astra was run again. Opus and Gemini had worked it out themselves.
- **The two boards marked † were made under different conditions**, for an
  [earlier benchmark](https://github.com/cHemingway/llm_circuitgen_tests), so compare their time and cost loosely. They were scored
  the same way as the rest.
- **The layout rules were set after seeing the first six boards.** A person settled the doubtful cases, then all six were reviewed
  again with the new rules. The reviewer is itself a Claude model.

<details>
<summary>Smaller points</summary>

- Gemini's trials are also a rerun, with the original brief. A fault in this benchmark's OpenRouter adapter stopped its first
  attempts within a minute, before any design work.
- The six trials run here come from three jobs on the same day, and the start time shown is that of the first.
- A separate 1.1 V regulator (both Astra boards) counts as a valid choice, because the RP2350 datasheet allows it.
- The crystal rule was tightened after the first six boards were reviewed: the load capacitors must also lie along the crystal's
  body. None of the six does that with both capacitors, so no mark changes, but their evidence talks mostly about track length.
- A person asked for some fixes to the outputs of the Opus 5.5 board. Its score and cost are both for the original design, not the
  version improved later after review comments.

</details>
