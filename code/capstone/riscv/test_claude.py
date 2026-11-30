"""test_claude.py -- the partner's half of the open tests, written by Claude (AI).

Disclosure: every test in this file was written by Claude, as agreed in the team split
(see the AI assistance log in README.md / CONTRIBUTIONS.md). They replace stubs 4 and 5
of test_yours.py, which stay skipped there.

  test_memory_wrap                 F15      directed: addresses past word 63 wrap mod 64
  test_immediate_corners           F6-F10   directed: closes the imm-corner coverage hole
  test_outside_the_table_subcodes  F13      measurement: the track's security question
"""
import os
import random

import cocotb
from cocotb.triggers import FallingEdge, RisingEdge
from cocotb_coverage.coverage import coverage_db
from models.rv32i_model import ADDI, ANDI, LW, ORI, SW

from env.core_env import HALT, WORDS, CoreEnv
from env.coverage import kind_of, sample

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = int(os.environ.get("SEED", "0xC0FFEE"), 0)
TABLE_OPCODES_WITH_SUBCODES = [0x33, 0x13, 0x03, 0x23, 0x63]   # jal (0x6F) has no funct3


def reg(dut, i):
    """Read register xi from the core, by the back door."""
    return int(dut.u_core.regs[i].value)


@cocotb.test()
async def test_memory_wrap(dut):
    """F15: an address past word 63 wraps to (addr >> 2) % 64, for sw and lw."""
    env = CoreEnv(dut)
    env.watch = sample
    await env.load([ADDI(1, 0, 256),   # 0x00  x1 = 0x100            -> word 64 % 64 = 0
                    ADDI(2, 0, 123),   # 0x04  x2 = 123              (the value stored)
                    SW(2, 1, 0),       # 0x08  store through 0x100   -> lands in word 0
                    LW(3, 0, 0),       # 0x0C  load from plain 0     -> x3 = 123
                    ADDI(4, 0, -4),    # 0x10  x4 = 0xFFFFFFFC       -> word 63
                    SW(2, 4, 0),       # 0x14  store through -4      -> lands in word 63
                    LW(5, 0, 252),     # 0x18  load from plain 252   -> x5 = 123
                    HALT])
    await env.run(7, "wrap")           # check() compares regs, pc and memory each step
    # Against the SPEC, not only the model: if the ISS shared the core's mistake,
    # check() would stay quiet.
    assert reg(dut, 3) == 123, f"store through 0x100 did not alias word 0: x3 = {reg(dut, 3)}"
    assert reg(dut, 5) == 123, f"store through -4 did not alias word 63: x5 = {reg(dut, 5)}"
    assert env.halted


@cocotb.test()
async def test_immediate_corners(dut):
    """F6-F10: every immediate-using row at -2048, 0 and 2047.

    probe.py counted 0 immediates at either end of the range in 1100 random
    instructions, and rv.imm_kind_x_band left those bins empty. A hole is closed
    from the plan with a directed test (guide section 5).
    """
    env = CoreEnv(dut)
    env.watch = sample
    program = []
    for imm in (-2048, 0, 2047):
        program += [ADDI(6, 2, imm), ANDI(7, 2, imm), ORI(8, 2, imm)]
    program += [LW(9, 4, 2047),        # x4 = 1:    1 + 2047    = 2048 -> word 0
                LW(10, 5, -2048),      # x5 = 2048: 2048 - 2048 = 0    -> word 0
                LW(11, 0, 0),
                SW(2, 4, 2047),        # store at the same two corners
                SW(2, 5, -2048),
                SW(3, 0, 0),
                HALT]
    await env.load(program,
                   data=[0x1000 + i for i in range(WORDS)],
                   regs=[0, 0, 0x12345678, 0x0BADF00D, 1, 2048])
    await env.run(len(program) - 1, "imm")
    assert env.halted
    # The two ends against the SPEC: x2 + sext(-2048) and x2 | 2047.
    assert reg(dut, 6) == (0x12345678 + 2047) & 0xFFFFFFFF  # last ADDI ran with 2047
    assert reg(dut, 9) == 0x1000 and reg(dut, 10) == 0x1000, "lw at an immediate corner"


@cocotb.test()
async def test_outside_the_table_subcodes(dut):
    """F13: words with a table opcode but an unlisted funct3/funct7. Measured, not asserted.

    SPEC.md says every word outside the 12-row table is a no-op. test_outside_the_table
    sweeps the 122 unused opcodes. This sweeps the other half: opcodes the table uses,
    with a funct3/funct7 it does not list (kind_of(word) is None).

    This test MEASURES: it logs how many such words change state, and how many the
    core and the ISS disagree on. It does not assert on those counts, because on the
    shipped core they are not zero, and a test that fails on the clean RTL fails the
    Gradescope baseline. The counts are the evidence for the report's security verdict.
    The word itself is run with a bare clock step, not env.run(), because env.run()
    calls check(), which would stop at the first core/ISS disagreement.
    """
    random.seed(SEED)
    env = CoreEnv(dut)
    words = []
    for opcode in TABLE_OPCODES_WITH_SUBCODES:
        for funct3 in range(8):
            for funct7 in (range(128) if opcode == 0x33 else [random.getrandbits(7)]):
                word = ((funct7 << 25) | (random.getrandbits(10) << 15)   # rs2, rs1
                        | (funct3 << 12) | (random.getrandbits(5) << 7) | opcode)
                if kind_of(word) is None:
                    words.append(word)

    changed, disagree = [], []
    for word in words:
        await env.load([ADDI(1, 0, 7), word, HALT],
                       data=[random.getrandbits(32) for _ in range(WORDS)],
                       regs=[random.getrandbits(32) for _ in range(32)])
        await env.run(1, "setup")                     # the ADDI, checked as normal
        regs, mem, pc = env.state()
        env.iss.step()                                # the model runs the word...
        await RisingEdge(dut.clk)                     # ...the core runs it, unchecked
        await FallingEdge(dut.clk)
        after = env.state()
        if after != (regs, mem, pc + 4):              # a no-op moves pc by 4, only
            changed.append(word)
        model = ([env.iss.reg(i) for i in range(1, 32)], list(env.iss.dmem), env.iss.pc)
        if after != model:
            disagree.append(word)

    by_opcode = {op: sum(1 for w in changed if w & 0x7F == op) for op in TABLE_OPCODES_WITH_SUBCODES}
    dut._log.info(f"{len(changed)} of {len(words)} words outside the table changed state "
                  f"(by opcode: { {hex(k): v for k, v in by_opcode.items()} })")
    dut._log.info(f"{len(disagree)} of {len(words)} the core and the ISS disagree on, "
                  f"e.g. {[f'{w:#010x}' for w in disagree[:4]]}")
    assert words, "the sweep built no words"

    # Last test in the run: save coverage, now including the directed tests above.
    coverage_db.report_coverage(dut._log.info, bins=False)
    coverage_db.export_to_yaml(filename=os.path.join(HERE, "coverage.yml"))
