<img src="assets/cover.svg" alt="COMSOL Engineering Examples" width="100%" />

# COMSOL Engineering Examples

[![Reference checks](https://github.com/SSS-SKS/COMSOL-Engineering-Examples/actions/workflows/check.yml/badge.svg)](https://github.com/SSS-SKS/COMSOL-Engineering-Examples/actions/workflows/check.yml) · [MIT](LICENSE) · [中文说明](#复算方法)

[Quick start](#quick-start) · [Model](DiffusionSweep.java) · [Reference results](reference.csv) · [Verification](verify.py)

A COMSOL Java automation example with an exact answer. Build a mesh, solve two forcing modes on three grids, integrate the squared error, and check the observed order of convergence. Python uses only the standard library.

| Mapped grid | Numerical solution | Signed error |
|---|---|---|
| ![Grid](grid.png) | ![Field](field.png) | ![Error](residual.png) |

## COMSOL 建模指南

[案例选型表与建模记录](docs/guide.md) · [分层壳与热应力](docs/shell.md) · [自然对流与非饱和渗流](docs/flow.md) · [官方算例复算](docs/checks.md)

按目标量选择物理场，逐项核对材料方向、连接、初值、求解与守恒。下方扩散算例展示如何用解析解检验网格误差。

## Quick start

With Python 3.10+ alone, check the [six exported rows](reference.csv) and reproduce the convergence rates.

```sh
python verify.py
```

To solve from scratch, install a licensed COMSOL environment with the Java compiler and batch executable. Tested on Windows with COMSOL 6.2. Replace the executable directory below with your installation.

```powershell
python run.py --bin "D:/COMSOL62/Multiphysics/bin/win64" --out runs/demo
python verify.py runs/demo/sweep.csv
```

Use a new output directory on each run. Add `--plots` for PNG export if the local batch environment supports graphics and permits reading the generated model and writing images. The runner does not change COMSOL permissions. The saved model contains plots even if you skip PNG export. The executable names and output filename follow the Windows 6.2 convention.

## 复算方法

[DiffusionSweep.java](DiffusionSweep.java) 从空模型建立边长 1 m 的二维正方形。在以 1 m 归一化的坐标上，求解带反应项的扩散方程，四边均为零法向通量。取解析解与对应源项

```text
u* = cos(kπx) cos(kπy),  k = 1, 2
−Δu + u = (1 + 2k²π²) u*
```

反应项排除了常数零空间。每次沿两个方向将网格划分数翻倍，使用八阶积分设置计算相对 L₂ 误差。解析解平方的面积积分为 1/4。最后一次求解保存在 Demo_Model.mph，其余工况保留在 errors 表中。

| 每边单元数 | k = 1 | k = 2 |
|---:|---:|---:|
| 8 | 4.9012e-4 | 3.8637e-3 |
| 16 | 6.1488e-5 | 4.9019e-4 |
| 32 | 7.6930e-6 | 6.1491e-5 |

[verify.py](verify.py) 核对工况完整性、积分归一化和相邻网格的误差比。观测阶次按 log₂(Eₙ/E₂ₙ) 计算。本例要求阶次落在 2.8 到 3.2，最细网格的相对误差低于 10⁻⁴。改动单元阶次或源项后应重新确定验证标准。

[run.py](run.py) 串联编译、批处理和数值检查。[ExportPlots.java](ExportPlots.java) 可选导出原生图。图中为 k = 2、32 × 32 网格的解，误差图显示 u − u*。GitHub Actions 只检查参考表，不运行商业求解器。

## Reuse

The MIT license covers the original scripts and documentation. COMSOL software is not included. The example uses analytical functions only. Keep solver files, logs, local paths and private models out of issue reports.
