# Circuit design benchmark: results

![3D renders of the boards designed by Claude Opus 5.6, GPT-6.3 Astra and Gemini 4 Neon](results/board-renders.png)

*Each model's KiCad board, made with its own choice of tools, drawn to the same scale. Some parts, including the USB sockets and
microcontrollers, are simplified stand-ins.*

How well can AI models design a real circuit board? Each was given the same brief: design a USB interface, built around an
RP2354A microcontroller, that plugs into a Solartron 7075 multimeter, from the multimeter's scanned service manual to Gerbers.

**[Read the full report](results/README.md)** for every check and review, with each board's schematic, layout and transcript.

The benchmark itself is in [llm_comparison_benchmarks](https://github.com/cHemingway/llm_comparison_benchmarks): the brief,
scoring, scripts and [how to run it](https://github.com/cHemingway/llm_comparison_benchmarks/tree/main/circuitgen).

## Summary

- **Opus 5.6 scored highest, and Astra was close behind for about half the cost and less than half the time.** Astra had a clearer brief, though.
- **Gemini 4 Neon got the interface to the multimeter right**, but followed the RP2350 design guide much less closely.
- **tscircuit or the model's own choice made little difference.** Left to choose, all three models picked KiCad.
- **All eight boards pass the ten automatic checks**, so the reviews are what separate them.

![Scatter graph of score against cost, one point per board](results/summary-score-vs-cost.png)

| Model | Tools | Average score | Guide review | Interface review | Time | Cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.6 | KiCad 10.0.9 (own choice) | **92%** | 91% | 92% | 44 min | $10.54\* |
| Claude Fable 5.2 † | KiCad 10.0.8 | **91%** | 82% | 100% | 78 min | $46.05 |
| Claude Opus 5.6 | tscircuit 0.0.3386 | **90%** | 86% | 94% | 50 min | $12.31\* |
| GPT-6.3 Astra | KiCad 7.0.11 (own choice) | **89%** | 82% | 96% | 19 min | $5.69\* |
| GPT-6.3 Astra | tscircuit 0.0.3386 | **89%** | 81% | 96% | 18 min | $5.17\* |
| Claude Opus 5.5 † | tscircuit 0.0.2745 | **83%** | 69% | 96% | 191 min | $59.32 |
| Gemini 4 Neon | tscircuit 0.0.3386 | **76%** | 52% | 100% | 46 min | $9.46 |
| Gemini 4 Neon | KiCad 9.0.9 (own choice) | **74%** | 48% | 100% | 45 min | $8.16 |

The guide review checks the board against Raspberry Pi's *Hardware design with RP2350*. The interface review checks whether it
would work with the multimeter. Both go by the design files, not a built board.

\* Ran on a subscription: this is what it would have cost at API prices.
† From an [earlier benchmark](https://github.com/cHemingway/llm_circuitgen_tests), made under different conditions, so compare
time and cost loosely.

There is one run per combination, so small gaps mean little. The report lists the
[other caveats](results/README.md#caveats).

## Licence

[MIT](LICENSE), except for text from other people. The transcripts and reviews quote datasheets, the Solartron manual and web
pages that the models read, and those stay under their owners' terms.
