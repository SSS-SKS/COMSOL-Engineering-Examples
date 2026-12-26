// SPDX-License-Identifier: MIT
import com.comsol.model.*;
import com.comsol.model.physics.Physics;
import com.comsol.model.util.ModelUtil;

/** Manufactured solutions of a screened diffusion equation on the unit square. */
public class DiffusionSweep {
    public static void main(String[] args) {
        Model m = ModelUtil.create("Model");
        m.param().set("modeNumber", "1");
        m.component().create("c", true);
        m.component("c").geom().create("geom1", 2);
        GeomSequence g = m.component("c").geom("geom1");
        g.create("plate", "Rectangle");
        g.feature("plate").set("size", new String[]{"1[m]", "1[m]"});
        g.run();
        m.component("c").variable().create("exact");
        m.component("c").variable("exact").set("uref",
            "cos(modeNumber*pi*x/1[m])*cos(modeNumber*pi*y/1[m])");
        m.component("c").variable("exact").set("forcing",
            "(1+2*(modeNumber*pi)^2)*uref");

        m.component("c").physics().create("w", "WeakFormPDE", "geom1");
        Physics w = m.component("c").physics("w");
        // Natural zero flux on all edges. Reaction removes the constant null mode.
        w.feature("wfeq1").set("weak",
            "(forcing-u)*test(u)-1[m^2]*(ux*test(ux)+uy*test(uy))");

        m.component("c").mesh().create("mesh1");
        MeshSequence mesh = m.component("c").mesh("mesh1");
        mesh.create("map", "Map");
        for (int i = 1; i <= 2; i++) {
            mesh.feature("map").create("edge"+i, "Distribution");
            mesh.feature("map").feature("edge"+i).selection().geom("geom1", 1);
            mesh.feature("map").feature("edge"+i).selection().set(new int[]{i});
        }
        m.study().create("study");
        m.study("study").create("steady", "Stationary");
        m.result().table().create("errors", "Table");
        TableFeature table = m.result().table("errors");
        table.setColumnHeaders(new String[]{"mode","n","error_sq","reference_sq","relative_l2"});
        NumericalFeature integral = null;
        for (int n : new int[]{8, 16, 32}) {
            for (int i = 1; i <= 2; i++)
                mesh.feature("map").feature("edge"+i).set("numelem", n);
            mesh.run();
            for (int k : new int[]{1, 2}) {
                m.param().set("modeNumber", Integer.toString(k));
                m.study("study").run();
                if (integral == null) {
                    m.result().numerical().create("norm", "IntSurface");
                    integral = m.result().numerical("norm");
                    integral.set("data", "dset1");
                    integral.selection().geom("geom1", 2);
                    integral.selection().all();
                    integral.set("expr", new String[]{"(u-uref)^2", "uref^2"});
                    integral.set("intorder", 8);
                }
                double[][] values = integral.getReal();
                double error = Math.sqrt(values[0][0] / values[1][0]);
                if (!Double.isFinite(error)) throw new IllegalStateException("Non-finite error");
                table.addRow(new double[]{k,n,values[0][0],values[1][0],error});
            }
        }
        table.save("sweep.csv");
        for (String tag : new String[]{"field", "residual", "grid"}) {
            m.result().create(tag, "PlotGroup2D");
            m.result(tag).set("data","dset1");
            boolean grid = tag.equals("grid");
            m.result(tag).create("plot", grid ? "Mesh" : "Surface");
            if (!grid) m.result(tag).feature("plot").set("expr",
                tag.equals("field") ? "u" : "u-uref");
        }
    }
}
