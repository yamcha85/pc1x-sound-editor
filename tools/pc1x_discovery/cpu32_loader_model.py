"""Read-only replay of the CPU32 arithmetic and branches used by object lookup."""

from __future__ import annotations

from capstone import m68k as m

from . import cpu32_arguments as args
from . import cpu32_memory as mem
from . import cpu32_trace as cpu

INDEXED = (m.M68K_AM_AREGI_INDEX_8_BIT_DISP, m.M68K_AM_AREGI_INDEX_BASE_DISP)


def number(value):
    if isinstance(value, args.Address) and value.space == "image":
        return value.offset
    if isinstance(value, args.Word):
        return value.value
    return None


class Frame(args.Frame):
    def __init__(self, image, arguments, globals_, overlay):
        super().__init__(image, {key: value for key, value in arguments.items() if not isinstance(value, args.Word)},
                         globals_)
        self.stores.update({("entry_stack", key, value.width): value for key, value in arguments.items()
                            if isinstance(value, args.Word)})
        self.overlay = overlay
        self.flags = None

    def read(self, address, width):
        if address.space == "image":
            data = [self.overlay.get(address.offset + i) for i in range(width)]
            if all(v is not None for v in data):
                return args.Word(address, width, int.from_bytes(bytes(data), "big"))
            if any(v is not None for v in data):
                raise args.UnsupportedPath("partial synthetic memory read")
        return super().read(address, width)

    def address(self, insn, operand, width=0):
        if operand.address_mode in INDEXED:
            index = operand.mem
            base = self.regs.get(index.base_reg)
            value = number(self.regs.get(index.index_reg))
            if not isinstance(base, args.Address) or value is None or index.in_disp or index.out_disp:
                raise args.UnsupportedPath("unresolved indexed address")
            displacement = mem.signed(value, 32 if index.index_size else 16) * (index.scale or 1) + index.disp
            return args.Address(base.space, base.offset + displacement)
        return super().address(insn, operand, width)

    def step(self, insn):
        operation = cpu.operation(insn)
        operands = insn.operands
        width = mem.size(insn)
        if operation in {"sub", "cmp", "cmpi", "add", "tst"}:
            dst = operands[-1]
            src = self.source(insn, operands[0], width) if len(operands) == 2 else None
            left = self.source(insn, dst, width)
            rhs = 0 if operation == "tst" else number(src)
            lhs = number(left)
            if lhs is None or rhs is None or width not in (1, 2, 4):
                raise args.UnsupportedPath("unresolved arithmetic")
            self.flags = lhs, rhs, width
            if operation in {"add", "sub"}:
                if dst.type != m.M68K_OP_REG:
                    raise args.UnsupportedPath("arithmetic destination is not a register")
                value = lhs + (rhs if operation == "add" else -rhs)
                self.regs[dst.reg] = args.Word(args.Address("computed", 0), width, value & ((1 << (width * 8)) - 1))
                if operation == "add":
                    self.flags = None
            return
        if (operation in {"addq", "addi", "andi", "asr", "lsl", "bclr"}
                and operands[0].type == m.M68K_OP_IMM and operands[-1].type == m.M68K_OP_REG
                and m.M68K_REG_D0 <= operands[-1].reg <= m.M68K_REG_D7):
            reg = operands[-1].reg
            value = number(self.regs.get(reg))
            if value is None:
                raise args.UnsupportedPath("unresolved immediate operation")
            by = operands[0].imm
            results = {
                "addq": lambda: value + by, "addi": lambda: value + by, "andi": lambda: value & by,
                "asr": lambda: mem.signed(value, width * 8) >> by, "lsl": lambda: value << by,
                "bclr": lambda: value & ~(1 << by),
            }
            size = self.regs[reg].width if operation == "bclr" else width
            if size not in (1, 2, 4):
                raise args.UnsupportedPath("unsupported arithmetic width")
            self.regs[reg] = args.Word(args.Address("computed", 0), size, results[operation]() & ((1 << (size * 8)) - 1))
            self.flags = None
            return
        is_data_move = (operation == "move" and operands[1].type == m.M68K_OP_REG
                        and m.M68K_REG_D0 <= operands[1].reg <= m.M68K_REG_D7)
        previous = self.regs.get(operands[1].reg) if is_data_move else None
        super().step(insn)
        if is_data_move:
            reg = operands[1].reg
            current = self.regs[reg]
            value = number(current)
            self.flags = (value, 0, width) if value is not None else None
            if isinstance(previous, args.Word) and width < previous.width and previous.value is not None:
                mask = (1 << (width * 8)) - 1
                if isinstance(current, args.Word) and current.value is not None:
                    combined = (previous.value & ~mask) | (current.value & mask)
                    self.regs[reg] = args.Word(current.source, previous.width, combined)
        elif operation in {"moveq", "clr"}:
            value = number(self.regs.get(operands[-1].reg))
            self.flags = (value, 0, 4 if operation == "moveq" else width) if value is not None else None
        elif operation not in {"lea", "movea", "nop"}:
            self.flags = None

    def take(self, operation):
        if operation == "bra":
            return True
        if self.flags is None:
            raise args.UnsupportedPath("unresolved branch flags")
        left, right, width = self.flags
        a, b = mem.signed(left, width * 8), mem.signed(right, width * 8)
        mask = (1 << (width * 8)) - 1
        comparisons = {"bge": a >= b, "blt": a < b, "ble": a <= b, "bgt": a > b,
                       "beq": a == b, "bne": a != b, "bcs": (left & mask) < (right & mask),
                       "bcc": (left & mask) >= (right & mask)}
        if operation not in comparisons:
            raise args.UnsupportedPath("branch outside signed comparison subset")
        return comparisons[operation]


def execute(image, routine, arguments, globals_, overlay):
    frame = Frame(image, arguments, globals_, overlay)
    site = routine.entry
    for _ in range(60):
        insn = routine.nodes.get(site)
        if insn is None:
            break
        operation = cpu.operation(insn)
        if operation == "rts":
            if frame.global_writes or frame.other_writes:
                raise args.UnsupportedPath("lookup attempted a write")
            result = number(frame.regs.get(args.RETURN))
            if result is not None:
                return result
            break
        if operation.startswith("b") and any(o.type == m.M68K_OP_BR_DISP for o in insn.operands):
            site = cpu.branch_target(insn) if frame.take(operation) else site + insn.size
        else:
            frame.step(insn)
            site += insn.size
    raise args.UnsupportedPath("lookup did not reach a resolved return")


def place(overlay, address, value, width):
    overlay.update((address + i, octet) for i, octet in enumerate(value.to_bytes(width, "big")))


def directory_probe(image, routine, root_slot, prefix):
    """Exercise nonzero bounds, distinct child trees, and null entries."""
    root, left, right = 0x80000000, 0x80000100, 0x80000200
    tree = {}
    for table, first, pointers in (
        (root, 100, (left, 0, right)),
        (left, 201, (0x80000408, 0, 0x80000434)),
        (right, 317, (0, 0x80000458, 0x8000049c)),
    ):
        place(tree, table + prefix, first, 2)
        place(tree, table + prefix + 2, len(pointers) - 1, 2)
        for index, address in enumerate(pointers):
            place(tree, table + prefix + 4 + index * 4, address, 4)
    pointer = args.Word(args.Address("synthetic", 0), 4, root)
    model = {(100, 201): 0x80000408, (100, 203): 0x80000434, (102, 318): 0x80000458, (102, 319): 0x8000049c}
    observations = {}
    for key in (99, 100, 101, 102, 103):
        for ident in (200, 201, 202, 203, 204, 316, 317, 318, 319, 320):
            actual = execute(image, routine, {4: key, 6: ident}, {(root_slot, 4): pointer}, tree)
            observations[key, ident] = actual == model.get((key, ident), 0)
    return dict(cases=len(observations), successful=sum(observations.values()),
                populated_routes=len(model), rejected_or_empty_routes=len(observations) - len(model))


def payload_probe(image, routine, base_adjustment):
    """Check the relative word projection, including the unsigned high half."""
    base = 0x80000500
    controls = (0, 1, 2, 17, 255, 256, 32767, 32768, 65535)
    matched = 0
    for offset in controls:
        backing = {}
        place(backing, base + base_adjustment, offset, 2)
        pointer = args.Word(args.Address("synthetic", 0), 4, base)
        matched += execute(image, routine, {4: pointer}, {}, backing) == base + base_adjustment + offset
    nil = execute(image, routine, {4: args.Word(args.Address("synthetic", 0), 4, 0)}, {}, {}) == 0
    return dict(cases=len(controls) + 1, successful=matched + nil, high_word_cases=2)
