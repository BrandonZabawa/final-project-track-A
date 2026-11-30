# Stub guide: concepts, pictures, and pseudocode for `test_yours.py`

Written with AI help (Claude) as a study aid. The test code in `test_yours.py` is yours to write.
Open this beside `test_yours.py`. Do the stubs in this order: 2, 3, 6.
Stubs 4 and 5 (the partner's half) are implemented in `test_claude.py`; their sections below
still explain the concepts, and you can compare the code with the pseudocode.

---

## Part 0: the five building blocks every test uses

Every test in `test_final.py` is built from the same five blocks. Once you see them,
"similar to test X" means "uses blocks A, B, C... the way test X does".

```
A. SETUP     env = CoreEnv(dut)                      make the driver/monitor/scoreboard
B. PROGRAM   [ADDI(...), SW(...), ..., HALT]         a Python list; one item = one instruction
C. LOAD      await env.load(program, data=, regs=)   put program + starting memory/registers in,
                                                     hold reset, then release it (pc = 0)
D. RUN       await env.run(n, "label")               run n instructions; after EACH one,
                                                     check() compares the core with the model
E. EXTRA     assert ...                              check what check() does NOT cover
```

What happens inside block D, for every instruction:
```
        Python model (env.iss)          the real core (dut)
        ----------------------          --------------------
  1.    iss.step()   runs the          
        instruction FIRST  -----.
  2.                             \---> one clock edge: the core runs it
  3.    check(): compare  registers x1..x31   (guide's version)
                          + pc                (added: catches wrong jumps)
                          + all 64 memory words (added: catches wrong stores)
        any difference -> the test FAILS and the message names what differed
```
So you rarely need your own asserts now. Block E is only for things `check()` skips:
**x0** (it compares x1..x31) and **anything that is not one instruction step** (like reset).

### The four rules that bite beginners
1. **Addresses go up by 4.** Instruction 0 is at 0x00, instruction 1 at 0x04, instruction 2 at 0x08...
2. **Offsets and memory addresses are in BYTES.** One instruction = 4 bytes. One memory word = 4 bytes.
3. **After `env.load()`, wait before you read a signal.** Values written by `load()` show up only
   after simulation time moves. Read too early and you get the OLD value or `X`. Either run an
   instruction first (`test_outside_the_table` does this with its "setup" ADDI), or
   `await Timer(1, "ns")` (import `Timer` from `cocotb.triggers`).
4. **Every test must PASS on the clean design.** Gradescope runs your tests on the clean RTL first.
   If one fails there, the whole submission fails its baseline. A test that *measures* a problem
   logs it; it does not assert on it (see stub 5).

### Instruction helpers you will use
| Helper | Meaning | Example |
|---|---|---|
| `ADDI(rd, rs1, imm)` | rd = rs1 + imm | `ADDI(1, 0, 7)` -> x1 = 7 (x0 is always 0) |
| `ADD(rd, rs1, rs2)` | rd = rs1 + rs2 | `ADD(3, 1, 2)` -> x3 = x1 + x2 |
| `SW(rs2, rs1, imm)` | memory[rs1 + imm] = rs2 | `SW(2, 0, 8)` -> word at byte 8 (word 2) = x2 |
| `LW(rd, rs1, imm)` | rd = memory[rs1 + imm] | `LW(3, 0, 8)` -> x3 = word 2 |
| `JAL(rd, off)` | rd = pc + 4; pc += off | `JAL(5, -8)` -> jump back 2 instructions |
| `HALT` | branch to itself: the end | always the last item |

Note the argument order of `SW`: the value register comes FIRST.

---

## Stub 1: `test_jal_backward` (done; corrected from your attempt)

Since `check()` now compares pc, your `for step in range(3)` loop with the pc assert can be
shortened to `await env.run(3, "jal_back")`. Both work. Keep whichever you understand better.

---

## Stub 2: `test_reset_pc` (F16: reset returns pc to 0)

### Concept
Reset forces the core into a known start. Here `rst_n` is **active low**: 0 = "in reset".
While `rst_n` is 0, every rising clock edge sets `pc <= 0` (`rv32i_core.sv` line 183).
```
 clk     _|‾|_|‾|_|‾|_|‾|_|‾|_
 rst_n   ‾‾‾‾‾‾‾|___________|‾‾‾‾‾‾   <- env.load() pulls it low for 2 rising edges
 pc      0x0C   |   0   0    |  0 -> 0x04 -> ...
                ^ reset grabs pc     ^ released: pc must be 0 here, before anything runs
```
The test: get pc somewhere that is NOT 0, reset, and prove pc came back to 0.

### Which test it resembles, and exactly what to copy
`test_first_program` (test_final.py): copy its **block A (env = CoreEnv(dut)), block C
(env.load), block D (env.run)**. The difference: you do C and D **twice**, and add block E
(read pc) between the second load and the second run.

### Pseudocode
```
env = CoreEnv(dut)
load a program of 3 ADDIs and HALT                    # block C, first time
run 3 instructions                                    # block D -> pc is now 0x0C
read pc; assert it is NOT 0                           # proves we really moved
load the program again                                # block C: holds reset, pc <- 0
wait 1 ns   (rule 3!)
read pc: int(dut.u_core.pc.value); assert it == 0     # block E: THE check for F16
run 1 instruction                                     # proves it starts from address 0
```
### Bug it should catch
`reset_pc_4` in `mutants_mine.yaml` (reset sets pc to 4). Every test already catches it
(every test starts from reset), but this test is the one that *names* F16 in vplan.md.

---

## Stub 3: `test_x0_hardwired` (F14: x0 reads 0 and ignores writes)

### Concept
```
 register file:  x0  x1  x2  x3 ... x31
                 [0] [7] [3] [ ]     [ ]
                  ^
                  always 0. Writing to it must do nothing.
 check() looks at x1..x31 only  -> a write to x0 is INVISIBLE to it
```
**Key trick:** if the value written into x0 happens to be 0, a broken core still looks fine.
So start x1 and x2 with NON-zero values (`regs=[0, 7, 3]`), so every result written to x0
is non-zero. If x0 ever stops being 0, you see it.

### Which test it resembles, and exactly what to copy
- **Block B and C from `test_first_program`**: a program list, then `env.load(...)`, but pass
  `regs=` the way `test_random_programs` passes `regs=regs`.
- **The per-step loop from your corrected `test_jal_backward`**: `for step in range(N):
  await env.run(1, ...)` and then an assert after each step. Here the assert reads
  `dut.u_core.regs[0]` instead of `dut.u_core.pc`.

### Pseudocode
```
env = CoreEnv(dut)
program = [ one of each instruction that has a destination, ALL with rd = 0:
            ADD(0,1,2), SUB(0,1,2), AND(0,1,2), OR(0,1,2), XOR(0,1,2),
            ADDI(0,1,5), ANDI(0,1,5), ORI(0,1,5), LW(0,0,0), JAL(0,4),
            ADD(5,0,0),     # READS x0: x5 must become 0 (check() compares x5 for you)
            HALT ]
load it with regs = [0, 7, 3]          # x1 = 7, x2 = 3 -> results are not 0
for each of the 11 instructions:
    run 1 instruction
    assert int(dut.u_core.regs[0].value) == 0, message naming the step
```
`JAL(0, 4)`: jump forward 4 bytes = to the very next instruction, so it does not skip anything.
You need to import `SUB, AND, OR, XOR, ANDI, ORI` from `models.rv32i_model` (top of the file).

### Bug it should catch
`x0_writable`: the core lets x0 be written. **Right now this bug survives**: your test is the
one that catches it. FINDINGS.md: this was an **observability** gap (the write happened in
every random program; nothing looked at x0).

---

## Stub 6: `test_store_is_checked` (F10: a wrong store is caught when it happens)

### Concept
```
 BEFORE (guide's check):            NOW (check() compares memory too):
 SW wrong value -> memory           SW wrong value -> memory
 ...no LW ever reads it...          check() after this instruction:
 test PASSES (bug hidden)           dmem[i] != model's dmem[i] -> FAIL right here
```
The decision TODO 3 asks for is made: `check()` in `env/core_env.py` now compares memory
after every instruction. Measured cost: the full suite went from about 9 s to 14 s here
(about 30 s -> 45 s expected on eustis). **Measure it on eustis yourself and write both numbers
in vplan.md**; that is your evidence for the decision.

### Which test it resembles, and exactly what to copy
`test_first_program`: blocks A, B, C, D, almost line for line. Its program has one SW and one
LW; yours has several SWs and **no LW**: that is the whole point.

### Pseudocode
```
env = CoreEnv(dut)
program = [ SW(1, 0, 0),      # word 0  = x1
            SW(2, 0, 4),      # word 1  = x2
            SW(3, 0, 8),      # word 2  = x3
            SW(4, 0, 252),    # word 63 = x4   (252 = 63 * 4: the last word)
            HALT ]            # no LW anywhere
load it with regs = [0, 0x11, 0x22, 0x33, 0x44]   # distinct values, easy to recognise
run 4 instructions                                # check() compares memory after each
final, for readability:  mem = env.state()[1]
                         assert mem[0] == 0x11 ... and mem[63] == 0x44
```
### Bugs it should catch
`store_writes_rs1`, `store_never_writes`, `store_offset_wrong`. (The random test catches them
too, but only because a later LW happens to read them. This test catches them by design.)

---

## Stub 4: `test_memory_wrap` (F15: index = (addr >> 2) mod 64)

### Concept
Addresses count bytes; memory holds 64 words. The word an address reaches:
```
 word index = (address >> 2) mod 64          ">> 2" = divide by 4 (drop the low 2 bits)

 byte address      >> 2        mod 64      word
 0x000  (0)          0            0          0
 0x0FC  (252)       63           63         63      <- the last real word
 0x100  (256)       64            0          0      <- wraps around to word 0!
 0xFFFFFFFC (-4)  0x3FFFFFFF     63         63      <- a negative address wraps to the end
```
Two different addresses reaching the same word is called **aliasing**. Random programs almost
never form these addresses (their registers start at 0, 1, or 0xFFFFFFFF).

Why add your own asserts when `check()` already compares with the model? Because the **model
could be wrong too**. If the model and the core share the same mistake, `check()` stays quiet.
Asserting the value the SPEC says (`x3 == 123`) checks against the spec, not just the model.

### Which test it resembles, and exactly what to copy
`test_first_program`: its program is "ADDI a value, SW it, LW it back". Yours is the same
pattern done twice, with addresses that wrap.

### Pseudocode
```
env = CoreEnv(dut)
program = [ ADDI(1, 0, 256),   # x1 = 0x100          -> wraps to word 0
            ADDI(2, 0, 123),   # x2 = 123            (the value we store)
            SW(2, 1, 0),       # store through 0x100 -> lands in word 0
            LW(3, 0, 0),       # load from plain 0   -> x3 must be 123
            ADDI(4, 0, -4),    # x4 = 0xFFFFFFFC     -> wraps to word 63
            SW(2, 4, 0),       # store through -4    -> lands in word 63
            LW(5, 0, 252),     # load from plain 252 -> x5 must be 123
            HALT ]
load it, run 7 instructions
assert x3 == 123 and x5 == 123      # read with int(dut.u_core.regs[3].value)
```
### Bug it should catch
None in `mutants_mine.yaml`, and that is a finding: the wrap logic lives in `rv32i_dmem.sv`,
which the harness never mutates. FINDINGS.md / REPORT: "F15 is verified by a directed test,
but no bug in our pool can test that test."

Optional TODO 4 (unaligned address, e.g. `LW(3, 0, 2)`): the core and model both drop the low 2
bits. Decide whether that counts as legal stimulus, and write your decision in vplan.md.

---

## Stub 5: `test_outside_the_table_subcodes` (F13, the security question)

### Concept: how a 32-bit instruction is split up
```
 31        25 24   20 19   15 14  12 11    7 6       0
 [  funct7  ][  rs2 ][  rs1 ][funct3][  rd  ][ opcode ]
   7 bits     5 bits  5 bits  3 bits  5 bits   7 bits

 opcode = the FAMILY:   0x33 = R-type (add sub and or xor)   0x13 = addi andi ori
                        0x03 = lw   0x23 = sw   0x63 = beq    0x6F = jal
 funct3 / funct7 = WHICH member of the family. Example: 0x33 + funct3 0 + funct7 0x20 = sub
```
The spec says: anything not in the 12-row table is a no-op (changes nothing but pc + 4).
`test_outside_the_table` tested unused **opcodes**. You test the sneakier case: a **real
opcode with a funct3/funct7 the table does not list**, e.g. opcode 0x33 with funct3 = 1.
`kind_of(word)` (in `env/coverage.py`) returns `None` for exactly those words.

### What you will find (I measured it in a scratch copy, so you are not surprised)
About **1045** such words. On the clean core, about **911 of them change state**: the core runs
them as an ordinary add/addi/lw/sw/beq instead of a no-op. The model does the same, so the
scoreboard is quiet about most of them. But for about **63** words, the core and the model
**disagree** (opcode 0x33, funct3 0, funct7 with bit 5 set but not exactly 0x20: the core
decodes `sub` from one bit, line 95; the model wants the full 0x20).
That is the answer to your track's security question, and it ties to the lint warning
"bits of funct7 are not used". **It is a real finding: a NO-GO or GO-with-waivers argument.**
Your test's job is to **measure and print these counts**, which is what the REPORT cites.

### Because of rule 4, two things are different from `test_outside_the_table`
1. **Do NOT run the strange word with `env.run`.** `env.run` calls `check()`, which would FAIL on
   those 63 disagreements, so your test would fail on the clean design (rule 4). Instead, step
   the clock yourself: `await RisingEdge(dut.clk)` then `await FallingEdge(dut.clk)`
   (import both from `cocotb.triggers`). That runs one instruction with no comparison.
2. **Do NOT `assert not changed`.** Log the counts. If you want an assert, assert that the
   sweep actually ran (`len(words) > 0`).

### Which test it resembles, and exactly what to copy
`test_outside_the_table` (test_final.py), almost the whole body:
- its **loop** `for ... : word = ...` -> you make the word from three fields instead of one
- its **load line** `env.load([ADDI(1, 0, 7), word, HALT], data=..., regs=...)`: keep it
- its **"setup" run** `await env.run(1, "setup")`: keep it (this is how it avoids rule 3)
- its **before/after compare** `regs, mem, pc = env.state()` ... `env.state() != (regs, mem, pc + 4)`: keep it
- its **log line**: keep the idea, add the disagreement count
- CHANGE: its second `env.run(1, ...)` becomes the manual clock step (point 1 above)
- DELETE: its final `assert not changed` (point 2 above)

### Pseudocode
```
random.seed(SEED)
env = CoreEnv(dut)
words = []
for opcode in [0x33, 0x13, 0x03, 0x23, 0x63]:
    for funct3 in 0..7:
        for funct7 in (0..127 if opcode == 0x33 else one random value):
            word = (funct7 << 25) | (random 10 bits for rs2+rs1 << 15)
                   | (funct3 << 12) | (random rd << 7) | opcode
            if kind_of(word) is None:          # keep only words OUTSIDE the table
                words.append(word)

changed, disagree = [], []
for word in words:
    load [ADDI(1, 0, 7), word, HALT] with random data and regs   # copy from test_outside_the_table
    run 1 instruction, label "setup"                             # the ADDI, checked as normal
    before = env.state()
    env.iss.step()                       # the MODEL runs the word...
    step the clock by hand               # ...the CORE runs the word, NO check()
    after = env.state()
    if after != (before regs, before mem, before pc + 4):  changed.append(word)
    model_state = (model regs x1..x31, model dmem, model pc)  # from env.iss
    if after != model_state:                                   disagree.append(word)

log f"{len(changed)} of {len(words)} words outside the table changed state"
log f"{len(disagree)} of {len(words)} the core and the model disagree on, e.g. {first few}"
assert len(words) > 0
```
Model state: registers `[env.iss.reg(i) for i in range(1, 32)]`, memory `list(env.iss.dmem)`,
pc `env.iss.pc`. (Same three things `env.state()` returns for the core.)
Run time: about 1.5 s here, about 5 s on eustis. That is fine.

---

## After each stub
1. Run it alone: `make -s -C capstone/riscv SIM=icarus TESTCASE=<name>` (from `code/`).
2. Run the bug pool on your bugs and check the one it should catch now says `[found]`:
   `python -m craft_mutate.mutate --tb capstone/riscv --sim icarus --pool capstone/riscv/mutants_mine.yaml --dut-dir capstone/riscv`
3. Add the row to vplan.md section 4 (test name -> feature IDs -> pass criterion).
4. Commit and push.

Baseline today (before your stubs): **released pool 8/8**, **mutants_mine 12/14**
(survivors: `jal_backward_wrong`, `x0_writable`). Target after stubs 1 and 3: **14/14**.
