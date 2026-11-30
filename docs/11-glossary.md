# 11. Glossary

| Term | Meaning |
|---|---|
| **architectural state** | everything a program can observe: registers x0–x31, pc, data memory |
| **assertion** (`assert`) | a check that stops the test with a message if it's false |
| **back door** | reading or writing the design's insides directly (`dut.u_core.regs[i].value`), not through its pins |
| **baseline** | the clean-core run Gradescope does first; every test must pass it |
| **beq** | branch if equal: jump by an offset if two registers are equal |
| **bin** | one value or range a coverpoint counts |
| **cocotb** | the Python library that drives the simulator; tests are `async def` functions marked `@cocotb.test()` |
| **constraint** | a rule on random values (`legal_c`: what's legal; `shape_c`: where we want the test to spend its time) |
| **contract** | the 12 supported instructions in SPEC.md |
| **coverage** (functional) | how much of a list of interesting situations the tests made happen; `coverage.yml` |
| **coverpoint** | one thing coverage counts (e.g. which instruction ran) |
| **cross** | coverage of two coverpoints combined (e.g. instruction × destination register) |
| **detection speed** | how early in the run bugs get caught (0–100); reported, not graded |
| **directed test** | a hand-written program aimed at one feature |
| **DUT** | design under test: `rv32i_core.sv` (cocotb's `dut` handle is the top, `rv32i_top`) |
| **eustis** | the course's Linux server where the tools are installed |
| **found / survived** | a mutant is *found* if some test fails on it, and *survives* if every test passes |
| **funct3 / funct7** | instruction fields that pick the exact operation inside an opcode family |
| **GO / GO with waivers / NO-GO** | the sign-off verdicts |
| **HALT** | `BEQ(0, 0, 0)`, a branch to itself; every test program ends with it |
| **harness** | `lib/craft_mutate`, the tool that plants bugs and scores the suite |
| **hidden pool** | 20 secret bugs only Gradescope runs |
| **Icarus Verilog** | the open-source simulator we use (`SIM=icarus`) |
| **immediate** (`imm`) | a constant inside an instruction; 12-bit signed for addi/andi/ori/lw/sw (−2048..2047) |
| **ISS** | instruction-set simulator: `lib/models/rv32i_model.py`, our reference model |
| **jal** | jump and link: rd = pc + 4, then jump |
| **lint** | a static check of the RTL for suspicious code (Verilator `--lint-only -Wall`) |
| **mutant** | a copy of the design with one small bug planted |
| **no-op** (NOP) | an instruction that changes nothing except pc + 4 |
| **observability gap** | the bug happened, but no check compared what it broke |
| **opcode** | the low 7 bits of an instruction; picks the instruction family |
| **pc** | program counter: the address of the instruction about to run |
| **pyvsc** | the Python library that generates constrained-random values |
| **reachability gap** | the tests never made the buggy situation happen |
| **reference / golden model** | trusted code that predicts the right answer |
| **released pool** | the 8 practice bugs in `mutants_released.yaml` |
| **reset** (`rst_n`) | forces the core to a known start (pc = 0); `_n` = active low, 0 means "in reset" |
| **RISC-V / RV32I** | an open instruction set / its 32-bit base integer subset |
| **RTL** | register-transfer level: the hardware source code (`.sv` files) |
| **scoreboard** | the comparison of design vs. model: `CoreEnv.check()` |
| **seed** | the starting number for random generation; same seed, same programs (default `0xC0FFEE`) |
| **sign-off** | the verdict, plus the evidence for it, that a design is ready |
| **sw / lw** | store word / load word (memory write / read) |
| **SystemVerilog** | the hardware description language the design is written in |
| **x0** | register 0, always reads 0 and ignores writes |
