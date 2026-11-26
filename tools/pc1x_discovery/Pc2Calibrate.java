// Report only aggregate CPU32 calibration, leaving decompiler output local.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;

public class Pc2Calibrate extends GhidraScript {
    @Override
    protected void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length != 3) {
            throw new IllegalArgumentException("Expected two instruction addresses and an output file");
        }
        Address first = toAddr(Long.decode(args[0]));
        Address second = toAddr(Long.decode(args[1]));
        if (!disassemble(first)) {
            throw new IllegalStateException("Cannot disassemble the first instruction");
        }
        Instruction a = getInstructionAt(first);
        if (getInstructionAt(second) == null) {
            disassemble(second);
        }
        Instruction b = getInstructionAt(second);
        Function function = createFunction(first, "bounded_candidate");
        if (function == null || b == null) {
            throw new IllegalStateException("Cannot create calibration function or second instruction");
        }
        DecompInterface decompiler = new DecompInterface();
        decompiler.openProgram(currentProgram);
        DecompileResults result = decompiler.decompileFunction(function, 30, monitor);
        String summary = String.format(
            "{\"first_mnemonic\":\"%s\",\"second_mnemonic\":\"%s\",\"decompilation_completed\":%s}",
            a.getMnemonicString(), b.getMnemonicString(), result.decompileCompleted()
        );
        Files.write(Path.of(args[2]), summary.getBytes(StandardCharsets.UTF_8), StandardOpenOption.CREATE_NEW);
        decompiler.dispose();
    }
}
