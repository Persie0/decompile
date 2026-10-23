// Research-only focused decompiler exporter; originals never enter the port repository.
// @category PhotoSphere
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import java.io.*;
import java.nio.file.*;

public class ExportPhotoSphereFunctions extends GhidraScript {
    public void run() throws Exception {
        String[] args = getScriptArgs();
        Path out = Paths.get(args[0]);
        Files.createDirectories(out);
        long base = currentProgram.getImageBase().getOffset();
        println("Program image base: " + Long.toHexString(base));
        DecompInterface di = new DecompInterface();
        boolean opened = di.openProgram(currentProgram);
        println("Decompiler open=" + opened + " message=" + di.getLastMessage());
        for (int i = 1; i < args.length; i++) {
            long raw = Long.parseUnsignedLong(args[i], 16);
            Address addr = toAddr(base + raw);
            Function f = getFunctionContaining(addr);
            if (f == null) { disassemble(addr); f = createFunction(addr, null); }
            if (f == null) { println("No function: " + args[i]); continue; }
            DecompileResults result = di.decompileFunction(f, 120, monitor);
            String content = "/* Original audited ELF; research only. Raw ELF address 0x" + args[i]
                + "; Ghidra base 0x" + Long.toHexString(base) + "; function " + f.getEntryPoint() + " */\n";
            if (result.decompileCompleted()) content += result.getDecompiledFunction().getC();
            else content += "/* Failed: " + result.getErrorMessage() + "; interface: " + di.getLastMessage() + " */\n";
            Files.writeString(out.resolve(args[i] + ".c"), content);
            println("Exported raw " + args[i] + " as " + f.getName());
        }
        di.dispose();
    }
}
