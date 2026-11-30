"""test_yours.py -- the guide's open "Yours" tests, as stubs to fill in.

HOW TO USE
  * Each test below is skipped (skip=True) so the suite stays green.
  * When you start one: delete `skip=True`, write the body, run
        make -s -C capstone/riscv SIM=icarus TESTCASE=<test_name>
    (from code/, PYTHONPATH set) to run just that test.
  * Every helper you need already exists:
        env = CoreEnv(dut)                 # driver + monitor + scoreboard
        await env.load(program, data=..., regs=...)   # back-door load, then reset
        await env.run(n, "name")           # n instructions, each checked vs. the ISS
        env.state()                        # (regs x1..x31, dmem[0..63], pc)
        env.halted                         # True when the next word is HALT
        env.iss                            # the reference model, after load()
  * Closest worked example for almost all of these: test_loop_backward in test_final.py.
  * When one passes, add its row to vplan.md section 4 (test -> feature IDs).

Authorship: test_jal_backward, test_x0_hardwired and test_reset_pc were written by Brandon and
corrected by Claude (AI); test_store_is_checked was written by Claude. The memory-wrap and
subcode stubs live in test_claude.py. See CONTRIBUTIONS.md.
"""
import os
import random

import cocotb
from cocotb.triggers import Timer
from models.rv32i_model import ADD, ADDI, AND, ANDI, JAL, LW, OR, ORI, SUB, SW, XOR

from env.core_env import HALT, WORDS, CoreEnv  # noqa: F401
from env.coverage import kind_of, sample, coverage_db  # noqa: F401

SEED = int(os.environ.get("SEED", "0xC0FFEE"), 0)


# ---------------------------------------------------------------------------
# 1. F12 -- jal with a NEGATIVE offset (guide section 6)
# ---------------------------------------------------------------------------
@cocotb.test()
async def test_jal_backward(dut):
    """F12: jal jumps backward and links pc + 4. Finds jal_backward_wrong."""
    # Brandon's attempt, corrected with AI help (worked example; see STUB_GUIDE.md).
    env = CoreEnv(dut)
    env.watch = sample
    await env.load([JAL(0, 12),        # 0x00  jump forward to 0x0C (skip the landing spot)
                    ADDI(6, 0, 1),     # 0x04  landing spot: x6 = 1 proves we came back here
                    HALT,              # 0x08  the end
                    JAL(5, -8)])       # 0x0C  x5 = 0x10 (pc + 4), jump BACK to 0x04
    for step in range(3):              # runs 0x00, 0x0C, 0x04 -- then HALT is next
        await env.run(1, "jal_back")   # check() compares registers...
        core_pc = int(dut.u_core.pc.value)
        assert core_pc == env.iss.pc, \
            f"step {step}: core pc = {core_pc:#x}, the ISS says {env.iss.pc:#x}"  # ...so we add pc
    assert env.halted, "the backward jal did not end at the halt"
    assert int(dut.u_core.regs[5].value) == 0x10, "jal did not link pc + 4 into x5"


# ---------------------------------------------------------------------------
# 2. F14 -- x0 reads 0 and ignores writes
# ---------------------------------------------------------------------------
@cocotb.test()
async def test_x0_hardwired(dut):
    """F14: every instruction kind that writes rd, with rd = x0, leaves x0 = 0."""
    # check() compares x1..x31 only, so this test reads x0 itself (observability gap).
    env = CoreEnv(dut)
    program = [ADD(0, 1, 2), SUB(0, 1, 2), AND(0, 1, 2), OR(0, 1, 2), XOR(0, 1, 2),
               ADDI(0, 1, 5), ANDI(0, 1, 5), ORI(0, 1, 5), LW(0, 0, 0), JAL(0, 4),
               ADD(5, 0, 0),     # READS x0: x5 must become 0 (check() compares x5)
               HALT]
    await env.load(program, regs=[0, 7, 3])          # x1 = 7, x2 = 3: results are NOT 0
    for step in range(len(program) - 1):             # every instruction except HALT
        await env.run(1, f"x0 step {step}")
        x0 = int(dut.u_core.regs[0].value)
        assert x0 == 0, f"step {step}: x0 = {x0:#x} after writing rd = 0, the spec says 0"


# ---------------------------------------------------------------------------
# 3. F16 -- reset returns pc to 0
# ---------------------------------------------------------------------------
@cocotb.test()
async def test_reset_pc(dut):
    """F16: after running somewhere, a reset brings pc back to 0."""
    env = CoreEnv(dut)
    program = [ADDI(1, 0, 7), ADD(2, 1, 1), SW(2, 0, 16), LW(3, 0, 16), HALT]
    await env.load(program)
    await env.run(4, "before reset")                 # 4 instructions -> pc is now 0x10
    pc = int(dut.u_core.pc.value)
    assert pc != 0, "pc never moved, so this test cannot show a reset"
    await env.load(program)                          # load() holds rst_n low = a reset
    await Timer(1, "ns")                             # let the values settle
    pc = int(dut.u_core.pc.value)
    assert pc == 0, f"pc = {pc:#x} right after reset, the spec says 0"
    await env.run(4, "after reset")                  # and it runs normally from 0


# ---------------------------------------------------------------------------
# 4. F10 -- a store is checked even if nothing loads it back
# ---------------------------------------------------------------------------
@cocotb.test()
async def test_store_is_checked(dut):
    """F10: stores whose values are never loaded back are still compared."""
    # check() compares all 64 memory words after every instruction (env/core_env.py),
    # so a wrong sw fails on the instruction that does it, with no lw needed.
    env = CoreEnv(dut)
    await env.load([SW(1, 0, 0),       # 0x00  word 0  = x1
                    SW(2, 0, 4),       # 0x04  word 1  = x2
                    SW(3, 0, 8),       # 0x08  word 2  = x3
                    SW(4, 0, 252),     # 0x0C  word 63 = x4  (252 = 63 * 4, the last word)
                    HALT],             # no lw anywhere: that is the point
                   regs=[0, 0x11, 0x22, 0x33, 0x44])
    await env.run(4, "stores")
    mem = env.state()[1]
    assert (mem[0], mem[1], mem[2], mem[63]) == (0x11, 0x22, 0x33, 0x44), \
        f"memory after the stores: {[hex(mem[i]) for i in (0, 1, 2, 63)]}"
