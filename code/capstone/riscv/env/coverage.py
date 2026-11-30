"""env/coverage.py -- functional coverage for the RV32I core (cocotb-coverage)."""
from cocotb_coverage.coverage import CoverCross, CoverPoint, coverage_db

from env.core_env import HALT

R_TYPE = {(0, 0x00): "add", (0, 0x20): "sub", (7, 0x00): "and", (6, 0x00): "or", (4, 0x00): "xor"}
OTHERS = {(0x13, 0): "addi", (0x13, 7): "andi", (0x13, 6): "ori",
          (0x03, 2): "lw", (0x23, 2): "sw", (0x63, 0): "beq"}
NAMES = list(R_TYPE.values()) + list(OTHERS.values()) + ["jal"]
NO_DEST = ["sw", "beq"]                       # S and B types have no rd (SPEC.md table)


def kind_of(word):
    """The contract-table row an instruction word belongs to, or None."""
    opcode, funct3, funct7 = word & 0x7F, (word >> 12) & 7, word >> 25
    if opcode == 0x33:
        return R_TYPE.get((funct3, funct7))
    return "jal" if opcode == 0x6F else OTHERS.get((opcode, funct3))


@CoverPoint("rv.kind", xf=lambda kind, word: kind, bins=NAMES)
@CoverPoint("rv.dest", xf=lambda kind, word: (word >> 7) & 31 == 0, bins=[True, False],
            bins_labels=["x0", "other"])
@CoverCross("rv.kind_x_dest", items=["rv.kind", "rv.dest"],
            ign_bins=[(k, d) for k in NO_DEST for d in ("x0", "other")])
def sample_instr(kind, word):
    """Every instruction: which row of the table, and is its destination x0?"""


@CoverPoint("rv.beq_taken", xf=lambda taken, back: taken, bins=[True, False],
            bins_labels=["taken", "not taken"])
@CoverPoint("rv.beq_dir", xf=lambda taken, back: back, bins=[True, False],
            bins_labels=["backward", "forward"])
@CoverCross("rv.beq_taken_x_dir", items=["rv.beq_taken", "rv.beq_dir"])
def sample_beq(taken, back):
    """beq only: the outcome, and which way the target lies."""


# --- Added (partner's portion, written by Claude): operand, immediate, and address bins ---
# The model above never looked at values. These three ask the plan's harder questions.
I_IMM = ["addi", "andi", "ori", "lw"]          # rows whose immediate is imm_i (SPEC.md table)


def imm_i_of(word):
    """The sign-extended 12-bit I-type immediate."""
    v = word >> 20
    return v - 4096 if v & 0x800 else v


def imm_s_of(word):
    """The sign-extended 12-bit S-type immediate (sw)."""
    v = ((word >> 25) << 5) | ((word >> 7) & 31)
    return v - 4096 if v & 0x800 else v


def imm_band(imm):
    """Which part of the 12-bit range: the two ends are their own bins."""
    if imm == -2048:
        return "min"
    if imm == 2047:
        return "max"
    return "neg" if imm < 0 else "zero" if imm == 0 else "pos"


@CoverPoint("rv.imm_kind", xf=lambda kind, band: kind, bins=I_IMM)
@CoverPoint("rv.imm_band", xf=lambda kind, band: band,
            bins=["min", "neg", "zero", "pos", "max"])
@CoverCross("rv.imm_kind_x_band", items=["rv.imm_kind", "rv.imm_band"])
def sample_imm(kind, band):
    """F6-F9: every I-type row, at both ends of the immediate range and in between."""


@CoverPoint("rv.mem_op", xf=lambda op, wrapped: op, bins=["lw", "sw"])
@CoverPoint("rv.mem_wrap", xf=lambda op, wrapped: wrapped, bins=[False, True],
            bins_labels=["in range", "wrapped"])
@CoverCross("rv.mem_op_x_wrap", items=["rv.mem_op", "rv.mem_wrap"])
def sample_mem(op, wrapped):
    """F15: lw and sw, with the address inside 0..255 and past it (index wraps mod 64)."""


@CoverPoint("rv.beq_same_reg", xf=lambda taken, same: same, bins=[True, False],
            bins_labels=["rs1 == rs2", "two registers"])
# Ignored: ("not taken", "rs1 == rs2") cannot happen -- a register always equals itself,
# so beq on one register is always taken (SPEC.md, beq row). Defend it in closure.md section 3.
@CoverCross("rv.beq_taken_x_regs", items=["rv.beq_taken", "rv.beq_same_reg"],
            ign_bins=[("not taken", "rs1 == rs2")])
def sample_beq_regs(taken, same):
    """F11: taken on two DIFFERENT registers is the case that tests the comparator."""


def sample(word, iss):
    """The env calls this before each instruction: the word, and the state before it."""
    kind = kind_of(word)
    if kind is None or word == HALT:          # not in the table, or the halt
        return
    sample_instr(kind, word)
    if kind == "beq":
        rs1, rs2 = (word >> 15) & 31, (word >> 20) & 31
        sample_beq(iss.reg(rs1) == iss.reg(rs2), bool(word >> 31))  # bit 31: the offset's sign
        sample_beq_regs(iss.reg(rs1) == iss.reg(rs2), rs1 == rs2)
    if kind in I_IMM:
        sample_imm(kind, imm_band(imm_i_of(word)))
    if kind in ("lw", "sw"):
        imm = imm_i_of(word) if kind == "lw" else imm_s_of(word)
        addr = (iss.reg((word >> 15) & 31) + imm) & 0xFFFFFFFF
        sample_mem(kind, addr >= 4 * 64)


def pct(name):
    return coverage_db[name].cover_percentage
