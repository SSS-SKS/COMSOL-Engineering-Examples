// SPDX-License-Identifier: MIT
import com.comsol.model.*;
import com.comsol.model.util.ModelUtil;

/** Optional graphics step, after running DiffusionSweep with output name Demo.mph. */
public class ExportPlots {
    public static void main(String[] args) throws Exception {
        Model model = ModelUtil.load("Model", "Demo_Model.mph");
        for (String tag : new String[]{"grid", "field", "residual"}) {
            model.result(tag).run();
            String id = tag + "Image";
            model.result().export().create(id, tag, "Image");
            ExportFeature image = model.result().export(id);
            image.set("pngfilename", tag + ".png");
            image.set("size", "manualweb");
            image.set("width", 1080);
            image.set("height", 800);
            image.set("antialias", "on");
            image.set("options2d", "on");
            image.set("legend2d", "on");
            image.set("title2d", "on");
            image.run();
        }
    }
}
