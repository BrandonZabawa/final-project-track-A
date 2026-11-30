# 5. Code walkthrough

The four pieces worth understanding, in the order a test uses them. Paths are relative to
`code/capstone/riscv/`.

## 5.1 `env/core_env.py`: the engine (read this one fully)

### Constants
```python
WORDS = 64                 # each memory holds 64 words (SPEC.md, Memory map)
HALT = BEQ(0, 0, 0)        # "if x0 == x0, jump 0 bytes": always true, so pc never moves.
                           # Every test program ends with HALT; env.halted checks for it.
```

### `load(program, data=None, regs=None)`: the driver
Puts a program into the simulated core and resets it. Step by step:

| Lines | What happens | Why |
|---|---|---|
| `if not self.clocked: ... Clock(d.clk, 10, units="ns")` | start a 10 ns clock, once per test | the core only moves on clock edges |
| `d.rst_n.value = 0` | hold reset | reset forces `pc` to 0 |
| loop writing `0` into `u_imem.mem[i]` | fill instruction memory with no-ops | the core still runs the word at pc *during* reset (a known risk) |
| two `RisingEdge`, one `FallingEdge` | wait for reset to take effect | |
| `words = (list(program) + [0]*WORDS)[:WORDS]` | pad the program to 64 words with zeros | same for `data` (memory) and `regs` |
| `regs = [0] + (...)[1:32]` | x0 is forced to 0 whatever you pass | so `regs=[0, 7, 3]` means x1 = 7, x2 = 3 |
| loops writing `u_imem.mem`, `u_dmem.mem`, `u_core.regs` | **back-door** writes into the design's arrays | much faster than running a loader program |
| `d.rst_n.value = 1` | release reset | the core starts at pc = 0 on the next edge |
| `self.iss = RV32I(words)` ... | build the reference model with the **same** program, memory and registers | so both start identical |

### `run(n, name)`: the monitor and the lockstep
For each of `n` instructions:
1. `pc = self.iss.pc`: the address about to run, used in error messages.
2. `if self.watch: self.watch(word, iss)`: tell the coverage model what's about to run.
   Tests turn this on with `env.watch = sample`.
3. `self.iss.step()`: the model runs the instruction first.
4. `await RisingEdge` then `await FallingEdge`: the core runs it, and its state settles.
5. `self.check(...)`: compare everything (below).

### `check(where)`: the scoreboard
Compares, after every instruction:
- **registers x1–x31** with `self.iss.reg(i)`. x0 is skipped, which is why `test_x0_hardwired` exists;
- **pc** with `self.iss.pc`. Added by us: a wrong jump can land on an address that wraps onto the
  same instruction, so the registers stay right while pc is wrong;
- **all 64 data-memory words** with `self.iss.dmem`. Added by us: catches a bad store right away.

Any difference raises an `AssertionError` whose message names the instruction, the pc and the
exact register or word, e.g. `x0 step 3: x5 = 0x00000004, the ISS says 0x0000000a`.

### `state()` and `halted`
- `state()` returns `(registers x1..x31, memory[0..63], pc)` read from the **core**. Tests use it
  for their own checks: `env.state()[1]` is the memory list.
- `halted` is True when the next instruction is `HALT`; tests `assert env.halted` at the end.

## 5.2 Anatomy of a test: `test_jal_backward` (`test_yours.py`)

```python
@cocotb.test()                                    # cocotb runs every function with this mark
async def test_jal_backward(dut):                 # dut = the simulated rv32i_top
    env = CoreEnv(dut)                            # A. setup
    env.watch = sample                            #    (optional) feed coverage
    await env.load([JAL(0, 12),                   # B+C. program + load
                    ADDI(6, 0, 1),
                    HALT,
                    JAL(5, -8)])
    for step in range(3):                         # D. run, one instruction at a time
        await env.run(1, "jal_back")
        core_pc = int(dut.u_core.pc.value)        # E. extra checks (here pc, which check()
        assert core_pc == env.iss.pc, ...         #    now also compares; kept for clarity)
    assert env.halted, "..."                      #    and it reached the end
    assert int(dut.u_core.regs[5].value) == 0x10  #    the link register holds pc + 4
```

Every test in the project is these five blocks: **A** setup, **B** a program (a Python list
ending in `HALT`), **C** `load`, **D** `run`, **E** extra asserts for anything `check()` doesn't cover.

**The program, drawn out.** Addresses go up by 4, and offsets are in **bytes**:
```
0x00  JAL(0, 12)    jump to 0x00 + 12 = 0x0C ─────────┐   (runs 1st)
0x04  ADDI(6,0,1)   x6 = 1  <──────────────┐          │   (runs 3rd)
0x08  HALT          end                    │          │
0x0C  JAL(5, -8)    x5 = 0x10, jump to 0x04┘ <────────┘   (runs 2nd)
```

## 5.3 `env/stimulus.py`: random programs

- `Instr` is a **pyvsc random object**: `kind` (which of the 12 rows), `rd`, `rs1`, `rs2`, `imm`
  and `hop` (jump distance, in instructions).
- **`legal_c`** constraint = the contract: `kind < 12`, `imm` within −2048..2047.
- **`shape_c`** constraint = our choices: registers drawn from a small pool so instructions use each
  other's results, and `0 < hop <= 4`, `hop <= left`: jumps go **forward only** and never past the
  halt, so every random program ends. (So backward jumps need directed tests.)
- `random_program(it, pool)` builds 63 random instructions plus `HALT`.
- `random_state()` draws starting registers and memory from `VALUES = [0, 1, 0xFFFFFFFF]`, so values
  often match each other and `beq` gets taken. Side effect: values never differ only in their
  high bits, which is gap A in `TEAMMATE_TASK.md`.
- `test_random_programs` seeds Python's `random` with `SEED` (default `0xC0FFEE`) so runs repeat
  exactly; set `SEED=...` to try another.

## 5.4 `env/coverage.py`: the coverage model

`sample(word, iss)` is called before every instruction (via `env.watch`). It works out which
contract row the word is (`kind_of(word)`; `None` if it's not in the table) and feeds the
coverpoints:

| Cross | Bins | Asks |
|---|---|---|
| `rv.kind_x_dest` | 12 rows × {x0, other}, minus sw/beq (no rd) = 20 | did every row write both x0 and a real register? |
| `rv.beq_taken_x_dir` | {taken, not} × {backward, forward} = 4 | did beq go both ways, in both directions? |
| `rv.imm_kind_x_band` | {addi, andi, ori, lw} × {min, neg, zero, pos, max} = 20 | were immediates tried at −2048, 0, 2047? |
| `rv.mem_op_x_wrap` | {lw, sw} × {in range, wrapped} = 4 | did addresses go past word 63? |
| `rv.beq_taken_x_regs` | {taken, not} × {same reg, two regs}, minus (not taken, same reg) = 3 | did beq compare two different registers? |

Plus the individual coverpoints: 84 bins in all. **Ignored bins** are combinations that can't
happen, each with its reason in a comment (e.g. a register always equals itself, so beq on one
register is never "not taken").

## 5.5 `test_claude.py :: test_outside_the_table_subcodes`: the security sweep

1. Builds every word that uses a **real** opcode (0x33, 0x13, 0x03, 0x23, 0x63) with a funct3/funct7
   the table **doesn't** list: all 1019 for 0x33, plus one per unlisted funct3 for the others.
   That's 1045 words.
2. For each one: load `[ADDI(1, 0, 7), word, HALT]` with random registers and memory, run the ADDI
   normally, then save the state.
3. Run the strange word **by stepping the clock by hand** (not `env.run`), because `env.run`'s
   `check()` would stop at the first word where the core and the model disagree.
4. Count words that changed anything other than pc + 4 (**1000**), and words where core ≠ model (**58**).
5. **Log** the counts instead of asserting: the shipped core really does change state, and a test
   that fails on the clean core fails the whole Gradescope baseline.

## 5.6 The reference model: `lib/models/rv32i_model.py`

- Helper functions build instruction words: `ADD(rd, rs1, rs2)`, `ADDI(rd, rs1, imm)`,
  `SW(rs2, rs1, imm)` (**value register first**), `BEQ(rs1, rs2, off)`, `JAL(rd, off)`, and so on.
- `RV32I` is the simulator: `.regs`, `.pc`, `.dmem`, `.imem`, `.reg(i)` (x0 → 0) and `.step()`.
  Read `step()` to see in plain Python exactly what each instruction should do.
