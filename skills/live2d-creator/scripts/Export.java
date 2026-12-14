import io.github.psd2live.core.PSD2LivePipeline;
import io.github.psd2live.core.PipelineConfig;
import io.github.psd2live.core.ProgressListener;
import java.nio.file.Files;
import java.nio.file.Path;

// Optional baseline exporter for the tested PSD2Live 3.8.3 desktop build.
public class Export {
    public static void main(String[] args) throws Exception {
        if (args.length != 3 || !args[1].matches("[A-Za-z][A-Za-z0-9_-]*"))
            throw new IllegalArgumentException("Export <input.psd> <ModelName> <new-directory>");
        Path source = Path.of(args[0]).toRealPath();
        Path dest = Path.of(args[2]).toAbsolutePath();
        if (Files.exists(dest)) throw new IllegalArgumentException("Choose a new directory");
        var pipeline = new PSD2LivePipeline();
        ProgressListener progress = (stage, unused) -> System.out.println(stage);
        var view = pipeline.buildPreview(source, new PipelineConfig(), progress);
        System.out.println("Drawables: " + view.getRig().getPuppet().getDrawables().size());
        Files.createDirectory(dest);
        pipeline.export(view, args[1], dest, progress);
        for (String ext : new String[]{".model3.json", ".moc3", ".cmo3"})
            if (Files.size(dest.resolve(args[1] + ext)) == 0)
                throw new IllegalStateException("Empty export " + ext);
    }
}
