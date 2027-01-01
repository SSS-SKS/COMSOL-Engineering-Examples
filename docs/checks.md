# 官方案例复算记录

[选型表](guide.md) · [流动设置](flow.md) · [分层壳设置](shell.md)

使用 Windows 本机 COMSOL Multiphysics 6.2.0.290，分别从 Application Libraries 原始 MPH 运行全部研究并另存。下表取自批处理日志，自由度不含日志另列的内部自由度。专题页链接的 6.3、6.4 文档用于核对物理含义与界面选项，节点位置可能随版本改变。

| 案例库文件名 | 研究 | 求解自由度 | 本次检查 |
|---|---|---:|---|
| buoyancy_air | 2D / 3D | 37,616 / 33,030 | 求解、保存、复查浮力设置 |
| thermal_expansion_of_a_laminated_composite_shell | Study 1 | 131,506 | 求解、保存 |
| layered_shell_structure_connection | Study 1 | 441,084 | 求解、保存 |
| variably_saturated_flow | van Genuchten / Brooks and Corey | 3,190 / 3,190 | 求解、保存 |

两个空气腔耦合节点都启用 Boussinesq，参考温度来源为传热接口。传热节点设为 T_avg，基准温差 10 K 时取 288.15 K。二维重力沿 −y，三维沿 −z。两个流场均为不可压缩流，分别存在压力点约束。检查耦合节点时先看温度来源，未启用的手动输入框也可能存有其他数值。

## 在本机复算

需要相应的 COMSOL 模块许可。下面在仓库根目录运行 PowerShell，按实际安装位置修改路径。脚本仅使用本机案例库，输出写入新目录。

```powershell
$root = "D:/COMSOL62/Multiphysics"
$dest = New-Item -ItemType Directory -Path "runs/repeat-cases" -ErrorAction Stop
$cases = @(
  "Heat_Transfer_Module/Tutorials,_Forced_and_Natural_Convection/buoyancy_air",
  "Composite_Materials_Module/Multiphysics/thermal_expansion_of_a_laminated_composite_shell",
  "Composite_Materials_Module/Tutorials/layered_shell_structure_connection",
  "Subsurface_Flow_Module/Fluid_Flow/variably_saturated_flow"
)
foreach ($case in $cases) {
  $name = Split-Path $case -Leaf
  $out = Join-Path $dest.FullName $name
  & "$root/bin/win64/comsolbatch.exe" -inputfile "$root/applications/$case.mph" -outputfile "$out.mph" -batchlog "$out.log" -np 4
  if ($LASTEXITCODE -ne 0 -or !(Test-Path "$out.mph")) { throw "Check $out.log" }
}
python docs/check_cavity.py "$($dest.FullName)/buoyancy_air.mph"
```

逐项阅读日志的研究名称、收敛信息、报错和保存状态。[Python 检查脚本](check_cavity.py) 只读比对这份 6.2 模型内部 XML 中的特定配置。其他版本、等价表达式、改名或重新建模都可能产生差异。它不判断节点是否在某一研究中激活，也不读取解向量。

## 定量复核

本次四例已求解并保存。空气腔壁面热流尚未从解中提取，未对这四例完成独立网格收敛或实验验证。以下是建议的后处理步骤。

| 案例 | 提取方法 | 比较量 |
|---|---|---|
| 空气腔 | 选择二维 Study 的解和确定的温差，Derived Values → Line Integration，分别选择两恒温壁，从表达式树选同一法向约定的总热通量 | 两壁热流收支、平均 Nu、中心线速度。三维用 Surface Integration |
| 热膨胀 | 每个热源位置分别积分实际输入、对流和恒温端散热，固定面内点输出厚度应力 | 稳态热收支、热斑位置与挠度、逐层应力 |
| 结构连接 | 对相同载荷下的混合模型和实体参考模型沿同一物理路径取值 | 远场位移、反力矩、连接附近牵引 |
| 非饱和渗流 | 两个研究分别输出同一时刻的饱和度、储水量和边界累计流量 | 传感器邻域与土体平均值、各自水量收支 |

仓库已有的 [扩散算例](../README.md#复算方法) 可用 `python verify.py` 独立复核六行参考数据。其收敛阶只适用于该算例。
