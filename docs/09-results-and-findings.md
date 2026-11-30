# 9. Results and findings

## 9.1 The dashboard

| Row | Result |
|---|---|
| **Verdict (draft)** | **NO-GO**: the core meets the 12-instruction contract but fails the "everything else is a no-op" requirement. The team can argue *GO with waivers* instead; see REPORT |
| Tests | 12/12 pass; 37.6 s on eustis, 24.5 s on Gradescope |
| Coverage | 84/84 bins |
| Released pool | 8/8 |
| Hidden pool | 17/20 (standard 8/8, hard 7/8, very hard 2/4); detection speed 62.6/100 |
| Our pool | 14/14 |
| Strategy one | the scoreboard widened to pc + memory: 11/14 → 12/14 with no new tests |
| Strategy two | coverage holes → directed tests: 71/84 → 84/84 bins; 12/14 → 13/14 |
| Lint | 4 warnings: 3 waived, 1 open (`funct7` bits unused: the root of the security finding) |

## 9.2 The security question

> *Can any encoding outside the 12-instruction contract change architectural state? The spec says
> everything else decodes to a no-op.*

**Answer: yes.**

| Sweep | Words | Changed state | Core ≠ model |
|---|---:|---:|---:|
| the 122 opcodes no instruction uses (`test_outside_the_table`) | 122 | **0** | 0 |
| real opcodes with unlisted funct3/funct7 (`test_outside_the_table_subcodes`) | 1045 | **1000** | **58** |

**Why** (`rv32i_core.sv`, the decode block around lines 90–138):
- for R-type, any unlisted funct3 falls into `default` and runs as **add**; for I-type, as **addi**;
- `lw` and `sw` ignore funct3 completely, and so does `beq`;
- R-type reads only **one bit** of funct7 (bit 5). That's exactly what the open lint warning says
  ("bits of funct7 are not used"). The reference model requires funct7 to be exactly 0x20 for sub,
  so for 58 words the core runs **sub** while the model runs **add**.

Changed-state counts by opcode: 0x33: 982, 0x13: 5, 0x03: 6, 0x23: 7, 0x63: 0. (0x63 is 0 only
because random registers are almost never equal, so the branch isn't taken; an unlisted-funct3 beq
is still a beq.)

**Limit:** outside 0x33 this is one random sample per opcode/funct3, not every possible word. It
proves the spec claim false; it doesn't list every word that breaks it.

## 9.3 What we did *not* verify (residual risk)

- words that the core and the model treat the same wrong way (the scoreboard can't see them);
- instruction **sequences** (every bin and directed test is about one instruction);
- operand values that differ in only some bits (confirmed gap: see `TEAMMATE_TASK.md`, gap A);
- the memory wrap logic as measured by mutation (no pool mutates the memories);
- reset beyond "pc goes to 0": behavior while reset is held, and the registers' power-on values;
- glitches inside a clock cycle (we compare once per cycle);
- the hidden pool is 20 bugs: 17/20 says nothing about bugs outside that sample.

## 9.4 How we'd move it to GO

Decode funct3/funct7 fully, so every unlisted encoding goes to the no-op path. Then rerun the
subcode sweep and turn its log into an assertion (0 of 1045). Or get a written waiver that
programs only ever contain contract instructions.
