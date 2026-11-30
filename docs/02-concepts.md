# 2. Concepts you need

You don't need a hardware background to work on this. These are the only ideas the project uses.

## 2.1 The processor we're testing

`rv32i_core.sv` is a tiny processor written in **SystemVerilog**, a hardware description language.
It runs a 12-instruction subset of **RISC-V**, an open instruction set used in real chips.

Its whole state, the "architectural state", is three things:

```
 registers  x0 .. x31    32 slots, each holding a 32-bit number. x0 is always 0.
 pc                      the "program counter": the address of the instruction about to run
 data memory             64 words (each 32 bits) that lw reads and sw writes
```

It runs **one instruction per clock tick** ("single-cycle"). Each instruction is 4 bytes, so pc
normally goes 0x00, 0x04, 0x08, and so on.

### The 12 instructions (the "contract")

| Instruction | What it does | Example |
|---|---|---|
| `add rd, rs1, rs2` | rd = rs1 + rs2 | `ADD(3, 1, 2)`: x3 = x1 + x2 |
| `sub` | rd = rs1 − rs2 | |
| `and`, `or`, `xor` | bitwise operations | |
| `addi rd, rs1, imm` | rd = rs1 + imm (imm is a 12-bit signed constant, −2048..2047) | `ADDI(1, 0, 7)`: x1 = 7 |
| `andi`, `ori` | bitwise with a constant | |
| `lw rd, imm(rs1)` | rd = memory[rs1 + imm] | `LW(3, 0, 8)`: x3 = word at byte 8 |
| `sw rs2, imm(rs1)` | memory[rs1 + imm] = rs2 | `SW(2, 0, 8)`: word at byte 8 = x2 |
| `beq rs1, rs2, off` | if rs1 == rs2, jump by `off` bytes | |
| `jal rd, off` | rd = pc + 4, then jump by `off` bytes | `JAL(5, -8)`: jump back 2 instructions |

The spec adds three rules: **x0 always reads 0**; **memory index = (address >> 2) mod 64**, so
addresses wrap around; and **every other instruction encoding is a no-op** (does nothing except
move pc forward by 4). That last rule is the track's security question.

### How an instruction is encoded

Each instruction is a 32-bit number split into fields:
```
 31        25 24   20 19   15 14  12 11    7 6       0
 [  funct7  ][  rs2 ][  rs1 ][funct3][  rd  ][ opcode ]
```
- **opcode** picks the family (0x33 = add/sub/and/or/xor, 0x13 = addi/andi/ori, 0x03 = lw,
  0x23 = sw, 0x63 = beq, 0x6F = jal).
- **funct3 / funct7** pick the exact instruction inside the family.

In the tests you never build these numbers by hand: helper functions like `ADDI(1, 0, 7)` from
`lib/models/rv32i_model.py` do it for you.

## 2.2 Verification

**Verification** means showing a design does what its spec says, or finding where it doesn't.
The main tools, all used here:

| Idea | In one sentence | In our project |
|---|---|---|
| **Testbench** | Code that drives the design and checks what it does | our `test_*.py` files and `env/` |
| **Reference model** (golden model) | A simple, trusted program that predicts the right answer | `lib/models/rv32i_model.py` (a Python RISC-V simulator, the "ISS") |
| **Scoreboard** | The part that compares the design's answer with the model's | `CoreEnv.check()` in `env/core_env.py` |
| **Directed test** | A hand-written program aimed at one feature | e.g. `test_jal_backward` |
| **Constrained-random test** | Random programs, with rules (constraints) so they stay legal | `test_random_programs`, using `env/stimulus.py` |
| **Back door** | Reading or writing the design's insides directly, not through its pins | `dut.u_core.regs[i].value` |

## 2.3 Functional coverage: "what did we actually test?"

A **coverpoint** counts how often something happened: "how many times did `beq` run, and was it
taken?" Each possible value is a **bin**. A **cross** combines two coverpoints, e.g. "beq taken
*and* jumping backward". **Coverage %** = bins hit ÷ total bins.

Coverage tells you what *ran*, never whether it was *checked*. 100% coverage with a weak
scoreboard proves nothing. That's why we also do mutation testing.

## 2.4 Mutation testing: "would our tests catch a bug?"

A **mutant** is a copy of the design with one small bug planted, for example `+` changed to `-`.
The course's **harness** (`lib/craft_mutate`) builds each mutant, runs our whole test suite on it,
and reports:
- **found**: some test failed, so our suite caught the bug;
- **survived**: everything passed, so our suite missed it.

Score = found / total. There are three pools of mutants:

| Pool | Size | Who wrote it | Where |
|---|---|---|---|
| released | 8 | the course (practice) | `mutants_released.yaml` |
| ours | 14 | us | `mutants_mine.yaml` |
| hidden | 20 | the course (secret) | only on Gradescope |

When a bug survives, we ask **why**:
- **reachability**: our tests never made the buggy situation happen (a stimulus problem);
- **observability**: it happened, but nothing compared the thing it broke (a checking problem).

## 2.5 cocotb, in one paragraph

**cocotb** lets Python control a hardware simulator (here **Icarus Verilog**). A test is an
`async def` function marked `@cocotb.test()`. It gets `dut` (the design under test), can set and
read signals (`dut.rst_n.value = 0`, `int(dut.u_core.pc.value)`), and waits for simulated time
with `await` (`await RisingEdge(dut.clk)`, `await Timer(1, "ns")`). `make` builds the simulation
and runs every test listed in the Makefile's `MODULE` line.
