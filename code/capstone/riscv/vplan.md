# Verification plan — RV32I core (Track A, `capstone/riscv`)

**Author:** <team name>: <your name>, <teammate> · drafted by Claude (AI), edited by the team
**Spec version:** `SPEC.md` as shipped (fall 2026, rev nov16 guide) **Date:** <date>

> A vplan is an argument that "done" is definable before you write tests. Every
> row here should be something you could defend in a signoff meeting. Rows you
> cannot defend are the honest content of the Risk section, not omissions.

## 1. Scope

**In scope:** the architectural behavior of `rv32i_core.sv` for the 12-instruction contract
(add sub and or xor addi andi ori lw sw beq jal), the register model (x0 hardwired), the memory
map (64-word Harvard memories, index = (addr >> 2) mod 64), reset of pc, and the security claim
that every word outside the contract is a no-op.
**Out of scope:** timing and synthesis; byte/halfword accesses and every RV32I instruction outside
the table (the spec makes them no-ops, so we test *that*, not their RISC-V meaning); misaligned
access as a feature (see risk 4); the harness files `rv32i_top.sv`, `rv32i_imem.sv`,
`rv32i_dmem.sv` beyond the memory map they implement, since the harness never mutates them.
**Assumptions about the environment:** one 10 ns clock, one instruction retires per rising edge;
programs and data are loaded by the back door while `rst_n` is low (`CoreEnv.load()`); every
register is written at load, because the register file has no reset (risk 1).

## 2. Feature list

| ID | Feature | Req | Priority | How it is verified |
|----|---------|-----|----------|--------------------|
| F1 | add: rd = rs1 + rs2 | contract table | H | CRV vs. the ISS |
| F2 | sub: rd = rs1 − rs2 | contract table | H | CRV vs. the ISS |
| F3 | and: rd = rs1 & rs2 | contract table | H | CRV vs. the ISS |
| F4 | or: rd = rs1 \| rs2 | contract table | H | CRV vs. the ISS |
| F5 | xor: rd = rs1 ^ rs2 | contract table | H | CRV vs. the ISS |
| F6 | addi: rd = rs1 + sext(imm) | contract table; "Immediates are sign-extended" | H | CRV + directed (imm corners) |
| F7 | andi: rd = rs1 & sext(imm) | contract table | H | CRV + directed (imm corners) |
| F8 | ori: rd = rs1 \| sext(imm) | contract table | H | CRV + directed (imm corners) |
| F9 | lw: rd = DMEM[rs1 + sext(imm)] | contract table | H | CRV + directed |
| F10 | sw: DMEM[rs1 + sext(imm)] = rs2 | contract table | H | CRV + directed; memory compared every instruction |
| F11 | beq: if rs1 == rs2, pc += imm; else pc += 4 | contract table | H | CRV (forward) + directed (backward) |
| F12 | jal: rd = pc + 4; pc += imm | contract table | H | CRV (forward) + directed (backward) |
| F13 | any other word is a no-op (only pc += 4) | "Everything else decodes to a NOP" | H | directed sweeps (122 opcodes; 1045 subcodes) |
| F14 | x0 reads 0 and ignores writes | Register model | H | directed, x0 read by the back door |
| F15 | memory index = (addr >> 2) mod 64 | Memory map | M | directed (wrap past word 63, negative address) |
| F16 | reset returns pc to 0 | Reset | M | directed |

## 3. Coverage model

| ID | Coverpoint | Bins | Why these bins |
|----|-----------|------|----------------|
| C1 | `rv.kind` | the 12 table rows | every contract row runs |
| C2 | `rv.dest` | x0, other | x0 as a destination is the F14 corner |
| C3 | `rv.beq_taken` | taken, not taken | both outcomes of F11 |
| C4 | `rv.beq_dir` | backward, forward | the offset's sign: random stimulus is forward-only |
| C5 | `rv.imm_kind` | addi, andi, ori, lw | the rows whose immediate is imm_i |
| C6 | `rv.imm_band` | min (−2048), neg, zero, pos, max (2047) | sign extension breaks at the ends of the 12-bit range |
| C7 | `rv.mem_op` | lw, sw | both memory directions |
| C8 | `rv.mem_wrap` | in range (< 256), wrapped (≥ 256) | the F15 index arithmetic |
| C9 | `rv.beq_same_reg` | rs1 == rs2, two registers | equality on two different registers is what tests the comparator |

**Crosses**

| ID | Cross | The interaction it is aimed at |
|----|-------|-------------------------------|
| X1 | `rv.kind_x_dest` (C1 × C2) | a write-enable or x0-guard bug that shows for one row only |
| X2 | `rv.beq_taken_x_dir` (C3 × C4) | a branch-offset bug that only shows on backward targets |
| X3 | `rv.imm_kind_x_band` (C5 × C6) | a sign-extension bug in one row's immediate path |
| X4 | `rv.mem_op_x_wrap` (C7 × C8) | an index bug on loads or stores past word 63 |
| X5 | `rv.beq_taken_x_regs` (C3 × C9) | a comparator that only "works" when it compares a register with itself |

**Illegal / ignore bins:**
- X1 ignores (sw, x0), (sw, other), (beq, x0), (beq, other): S- and B-type have no rd
  (SPEC.md contract table, Type column).
- X5 ignores (not taken, rs1 == rs2): a register always equals itself, so beq on one register is
  always taken (contract table, beq row).

## 4. Test matrix

| Test | Features | Kind | Pass criterion |
|------|----------|------|----------------|
| `test_smoke` | F1–F12 | directed | final state matches the ISS |
| `test_first_program` | F1, F6, F9, F10 | directed | registers, pc and memory match the ISS after every instruction |
| `test_random_programs` | F1–F12 | random | the same, for 30 programs from seed 0xC0FFEE (1652 instructions) |
| `test_loop_backward` | F11 | directed | the same, and the loop ends at the halt |
| `test_outside_the_table` | F13 | directed | registers and memory unchanged, pc + 4, for 122 unused opcodes |
| `test_jal_backward` | F12 | directed | pc and link register match after a backward jal; ends at the halt |
| `test_reset_pc` | F16 | directed | pc reads 0 right after reset, before any instruction |
| `test_x0_hardwired` | F14 | directed | x0 reads 0 after every rd-writing row writes rd = 0 |
| `test_store_is_checked` | F10 | directed | memory matches after stores that no load reads back |
| `test_memory_wrap` | F15 | directed | stores through 0x100 and −4 land in words 0 and 63 |
| `test_immediate_corners` | F6–F10 | directed | every imm_i/imm_s row at −2048, 0, 2047 matches the ISS and the spec |
| `test_outside_the_table_subcodes` | F13 | measurement | logs how many of 1045 table-opcode words with unlisted funct3/funct7 change state, and how many the core and ISS disagree on |

Every instruction in every test is compared by `CoreEnv.check()`: registers x1–x31, pc, and all
64 data-memory words, against the ISS.

## 5. Risk and spec ambiguity

| # | Ambiguity or risk | Where in the spec | How I resolved it | Residual |
|---|-------------------|-------------------|-------------------|----------|
| 1 | The register file has no reset: on Icarus an unwritten register reads X, on Verilator 0 | Reset | `CoreEnv.load()` writes all 32 registers before every program | a program on real silicon starts with undefined registers; not verified |
| 2 | While `rst_n` is low the core still executes the word at pc | Reset | `load()` fills instruction memory with no-ops during reset | a non-no-op word at pc during reset could change state; not tested |
| 3 | Instruction memory wraps: a jump past word 63 returns to word 0 | Memory map | the scoreboard compares pc, so a wrong target that wraps onto the same word is still caught | wrapping as intended control flow is not tested |
| 4 | Is a misaligned word address legal stimulus? The core and ISS both drop address bits [1:0] | "Word accesses only (aligned)" | assumed illegal: not generated deliberately | random `lw`/`sw` may form misaligned addresses; their behavior is compared, not specified |
| 5 | "Everything else decodes to a NOP" | contract table | tested both unused opcodes (0 of 122 change state) and unlisted funct3/funct7 under table opcodes | **1000 of 1045 change state; 58 disagree with the ISS**: the claim is false for this core (see REPORT) |
| 6 | The ISS shares some of the core's choices (unlisted funct3 runs as the base op) | — | the subcode sweep compares against the no-op rule, not only the ISS | a bug the core and ISS share is invisible to the scoreboard |
| 7 | F15 has no bug in the mutation pools: the index logic is in `rv32i_dmem.sv`, which is never mutated | Memory map | directed test against the spec values | the strength of `test_memory_wrap` is not measured by mutation |

**This plan does not verify** timing, reset behavior beyond pc, the register file's power-on state,
behavior while reset is held, misaligned accesses as a feature, sequences longer than 63
instructions, or any RISC-V meaning for words outside the 12-row table. It measures the no-op
claim on 1045 subcode words and 122 unused opcodes, one random sample per opcode or funct3 outside
0x33; it does not prove the claim for all 2^32 words.

## 6. Closure criteria

- Functional coverage target: **100%** of the model in section 3 (84 bins, with the 5 ignored bins above)
- Mutation target: **≥ 18/20** on the hidden pool (90%, the threshold the harness quotes); **8/8** released; **14/14** on `mutants_mine.yaml`
- Assertions: none in this suite (both strategies are simulation-based; see strategies.md)
- What I will report as **not verified**: the items in the paragraph above section 6, and F15 as unmeasured by mutation.
