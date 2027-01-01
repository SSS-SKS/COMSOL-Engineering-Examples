# 层合板、壳连接与厚度应力

[返回选型表](guide.md) · [官方算例复算](checks.md)

## 先看要提取什么量

| 模型 | 物理场与几何 | 适合回答 | 需要额外验证 |
|---|---|---|---|
| 等效单层壳 | 三维中的参考面，Shell → Linear Elastic Material, Layered | 整体刚度、挠度、膜力、弯矩 | 厚向应力恢复的适用性，尤其是软芯层和自由边 |
| 逐层壳 | 参考面 + 厚向额外维度，Layered Shell | 厚向变化、层间剪切、不同铺层对热翘曲的影响 | 各层厚向网格、界面连接及局部应力收敛 |
| 逐层实体 | 三维真实体域，Solid Mechanics | 孔边、接头、厚度突变、接触与局部压陷 | 薄层单元质量、界面条件、局部截断误差 |

同一试件可用两套接口做对照。每个 Study 只启用预期的自由度，明确载荷和数据集归属。需要共同承载时说明各自代表的材料区域及耦合方式，防止同层重复计入刚度。

## 从参考面到求解

1. 建立实际参考面，画出法向和局部 1 轴。逐片核对铺层从底到顶的次序、总厚度及参考面偏置。中面不一定等于弯曲中性面。
2. 在 Global Definitions 建立 Layered Material，在组件 Materials 用 Layered Material Link 关联边界。逐层登记材料、厚度、角度、厚向划分。显示各层纤维方向，检查曲面接缝和极点。
3. 依据试验或材料手册选本构。单向层片常用正交各向异性，三维工程常数需三向 E、三个独立泊松比和三个剪切模量，检查互易关系 νᵢⱼ/Eᵢ = νⱼᵢ/Eⱼ 和刚度正定性。刚度矩阵输入须核对分量排列及工程剪切定义。
4. 建立真实支承和面载。核查压力作用面、法向及偏心力矩。仅在几何、铺层、支承和载荷都满足相应对称条件时截取部分模型。
5. 线弹性小变形先跑单位载荷。位移会显著改变受力方向、接触或膜刚度时开启几何非线性并逐步加载。分别细化面内网格和厚向离散，监测挠度、反力与指定路径牵引。
6. 对拉伸与弯曲分别检查外力、反力及关于同一原点的力矩。若端部刚接，检查连接两侧位移与截面转动是否相容。保留远离约束尖角的定距路径，应力峰值随加密持续升高时检查奇异性。

## 两片壳看起来贴合却不传力

| 实际结构 | 应检查的节点 | 验证 |
|---|---|---|
| 同一铺层延续 | 核对公共边、相同材料链接、接口选择与自由度连续性 | 施加单位拉力，检查远端反力 |
| 不同铺层且共边 | Layered Shell → Edges → Continuity，指定 Source、Destination、连接层和 Offset | 查看实际重叠厚度及力臂，再施加弯矩 |
| 分层壳与实体或普通壳并排衔接 | Multiphysics → Layered Shell–Structure Transition | 只选真实连接的层，比较局部实体参考解 |
| 覆层与基体共享或平行表面 | Layered Shell–Structure Cladding，核对贴合区域 | 检查相对位移和载荷传递 |
| 为表达壁厚而人为留缝 | 先重建可衔接的参考几何，用偏置表达真实厚度，或显式建立过渡件 | 显示真实厚度后再核对，检查是否引入虚假偏心 |
| 真实空腔、胶层或可分离界面 | 分别建空隙与实际支撑、有限刚度胶层、接触或内聚界面 | 开口时查法向力，闭合时查穿透，胶层查剪切变形 |

两张面板之间若只有局部肋或柱，按真实连接足迹传力。将整个空腔填成等效芯材需要独立的等效刚度依据。共边 Continuity 无法直接跨越真实几何间隙。

## 热应力与结果提取

- 温度已知时将温度场传给结构热膨胀节点。要解厚向温差时采用 Heat Transfer in Shells 的分层描述，与 Layered Shell 共用一致的层序、方向和厚度。核对 Thermal Expansion 的温度来源、无应力温度和各层局部热膨胀系数。
- 变形不反作用于热边界时可先传热后结构，在结构步读取对应温度解。接触热阻随间隙变化时需反馈。以均质自由板均匀升温测试，沿自由方向应变应接近 αΔT，应力接近零。不同膨胀系数的黏结层可产生自平衡热应力。
- 官方热膨胀例为六层，每层 0.125 mm，总厚 0.75 mm。两端固定并维持室温，底面对流系数 20 W/(m²·K)，顶面热束功率 10 W。复算时逐层核对模型内角度，尤其注意正负号。热束接近边缘时积分实际落入板面的功率。

| 要画的结果 | 操作路径 | 输出注意事项 |
|---|---|---|
| 实体内部多向剖面 | Results → 3D Plot Group → Slice，分别设平行于 xy、yz、zx 的切面与位置 | 多图同色标，记录切面坐标；切面方向与应力分量分开指定 |
| 实体沿厚度曲线 | Datasets → Cut Line 3D，沿局部法向给两端点，再用 1D Plot Group → Line Graph | 横轴用弧长或有符号厚度，界面两侧分别取值 |
| 分层壳沿厚度曲线 | 1D Plot Group → More Plots → Through Thickness，选 Solution 并指定壳面位置，或使用 Cut Point 3D | 固定面内点，输出各层上下表面和界面单侧值，核对厚度坐标原点 |
| 分层壳某层面内分布 | 3D Plot Group → More Surface Plots → Layered Material Slice | 选层、层内位置和表达式，核对变形倍率及分层显示偏移 |
| 复材强度 | 通过表达式选择器选材料轴应力与对应失效指标 | 报告层号、位置、纤维或基体分支、拉压与强度来源 |

von Mises 是标量。若要比较不同方向的正应力或剪应力，应提取对应坐标系下的张量分量。完美黏结且无界面载荷时，同一法向下的界面牵引应连续，面内应力可以跳变。关闭跨层平滑再判断。失效起始、损伤扩展和最终承载极限需要分别验证。

## 官方依据

[复合材料手册](https://doc.comsol.com/6.4/doc/com.comsol.help.compmat/CompositeMaterialsModuleUsersGuide.pdf) · [结构力学手册](https://doc.comsol.com/6.4/doc/com.comsol.help.sme/StructuralMechanicsModuleUsersGuide.pdf) · [共边连接](https://doc.comsol.com/6.4/doc/com.comsol.help.sme/sme_ug_layered_shell.10.70.html) · [混合结构连接案例](https://doc.comsol.com/6.4/doc/com.comsol.help.models.compmat.layered_shell_structure_connection/layered_shell_structure_connection.html) · [热膨胀案例](https://doc.comsol.com/6.4/doc/com.comsol.help.models.compmat.thermal_expansion_of_a_laminated_composite_shell/thermal_expansion_of_a_laminated_composite_shell.html) · [厚度曲线](https://doc.comsol.com/6.4/doc/com.comsol.help.comsol/comsol_ref_results.37.198.html) · [层面切片](https://doc.comsol.com/6.4/doc/com.comsol.help.comsol/comsol_ref_results.37.146.html)
