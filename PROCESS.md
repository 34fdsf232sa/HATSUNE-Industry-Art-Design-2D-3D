# 初音重工 · 设计记录

[回到定稿](README.md) · [按文件夹查脚本](archive/SCRIPTS.md) · [按原始路径查大文件](archive/PACKAGES.md)

## 从主视觉到周边

1. **色彩研究**　从 [2010–2025 年色板](01_Video_16Years_ThemeColors/RacingMiku_2010_2025_ThemeColors.md) 找到各年主视觉，再用 [近四年档案](02_Recent4Years_ColorArchive) 对照关键帧、色卡与色值。2016、2018、2020 另有[补充档案](05_2016_2018_2020_ColorArchive)。原始影片位于分包 `01-Media-01.zip`。
2. **服装拆解**　以 [21 份高清原图](03_PS_Layered_Costumes/HD_Originals) 为基准，对照[物品目录](03_PS_Layered_Costumes/Costume_Style_And_Items_Catalog.md)、[蒙版](03_PS_Layered_Costumes/masks)、[验收图](03_PS_Layered_Costumes/qa_proofs)和[重建报告](03_PS_Layered_Costumes/Cutout_Rebuild_Report.md)。分层 PSD 见 `03-PSD-*`。早期取色和 Photoshop 批处理保留了结果、清单和执行记录，未找到当时的专用提取与拆层脚本。归档中有通用 [Photoshop JSX 工具库](08_Tools_And_MCP/servers/photoshop-mcp/jsx_lib.jsx)、[21 份输入清单](03_PS_Layered_Costumes/manifest_es3.txt)与[批处理记录](03_PS_Layered_Costumes/ps_batch_rebuild_log.txt)。
3. **字形与打样**　[RM2027](09_Merch_Deliverables/RM2027_WordCloud_4K) 中保留字云、字体实验、RM00 系列、PureFont 系列、印刷稿和效果图。[PureFont 打样说明](09_Merch_Deliverables/RM2027_WordCloud_4K/PureFont_v2/打样说明.md) 可和同目录下的 PDF、刀线、白墨稿配合查看。字体实验脚本 `render_dji_pure_mechamaster.py` 使用本机 Downloads 路径，移机时把两个 PDF 常量指向[同目录 inputs](09_Merch_Deliverables/RM2027_WordCloud_4K/font_lab_24/dji_official/inputs)。

## 从三维角色到平面海报

[脸模资料](10_Team_Mascot/Face_Library)保存脸模、调色和投影研究。[Mechanical 系列](10_Team_Mascot) 从单体造型延伸到多视图、服装和绑定。第 12 阶段的 [Route、Overdrive、Focus](10_Team_Mascot/Mechanical_12_Posters/Posters) 可用于对照构图。第 13 阶段的 [角色与手部](10_Team_Mascot/Mechanical_13_Rig) 和[球体参考](11_RM_42mm_Ball) 进入近景构图。

在 [Focus 工作目录](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle) 中，`build.py` 从 DimpleOnly 场景调整持球姿态，`compose.py` 合成彩稿，`halftone.py` 生成网点版。保留[彩稿](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Halftone/Color.png)和[网点版](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Halftone/Focus_06B.png)供比较。

### 为何选 6F

缩小时，原来「重」上部的两道横容易被看成「童」的立字头。先试着强化撇的方向，再把注意力放到横画之间的留白。最终保留全套标题的直角笔形，放宽横画间距。

| 版本 | 观察和改动 | 对照 |
| --- | --- | --- |
| [6B](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6B) | 帽檐高光出现直角色块。用 `BrimFix/fix.py` 修正网点，保留角色其余部分。 | [帽檐局部](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6B/Brim_comparison.png) |
| [6C](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6C) | 改成两级阶梯撇，收窄中部，字高维持 185 px。 | [字形试验](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/_tests/zhong_trials.png) |
| [6D](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6D) | 撇增至三级。固定高度下，中部空间更紧。 | [两级与三级](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6D/Title_comparison.png) |
| [6E](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6E) | 退回两级撇，字高增至 213 px，「工」随之下移 28 px。 | [高度对照](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6E/Title_comparison.png) |
| [6F](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F) | 恢复水平顶横，保留 213 px 高度与原笔画粗细。 | [定稿对照](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F/Title_comparison.png) |

![从左到右分别为 6B、6E、6F](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F/Title_comparison.png)

## 复现 6F

先按 [README](README.md) 还原归档。请在工作副本中操作，历史制作脚本会写入同名输出。下面命令从已有 6B 图层和 6E 对照图开始，仅重建 6F。需要 Python、Pillow、NumPy 和可在命令行运行的 Blender。旧脚本 `retitle_6F.py` 顶部注释沿用 6E，实际输出由 `out` 指向 6F。

```powershell
cd 10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle
python retitle_6F.py
blender -b --factory-startup --python-exit-code 1 -P pack_6F.py
blender -b --factory-startup --python-exit-code 1 -P verify_6F.py
```

合成顺序从底到顶为 Paper、Title_6B、Portrait、Eyes、Ball、Dots、Print、Marks。打包脚本还会读取 `Mechanical_11_Textile/HH_11_Apron.blend` 中的署名。验证脚本检查八张贴图是否全部打包且与图层文件逐字节相等。

从 6B 回看其他实验时，`python retitle.py A` 对应 6C，`python retitle.py D` 对应 6D，`python retitle_tall.py` 对应 6E。部分对照图需要前一版本的输出。更早的网点处理另用 SciPy，部分排版和对照脚本引用 Windows 字体。各阶段环境见 [工具链记录](08_Tools_And_MCP/Toolchain_Integration_Guide.md)。

工具源码按当时工作树保存。Blender 2D Kits 独立目录基于 `9e76be29c0f5e3102c36ecaa2fd4ab30977adf55`，6F 实际导入的 Beta_Check/repo 基于 `ba0f62aba9d975455c54235c4b531170235db186`。本仓库的提交按归档模块组织，历史设计顺序以各阶段文件和版本目录为准。
