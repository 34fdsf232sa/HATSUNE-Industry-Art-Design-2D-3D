# HATSUNE Industry-Art Design/2D/3D

**初音重工** · 赛车初音历年色彩与服装研究、RoboMaster 周边、角色造型与海报制作档案。

[设计过程](PROCESS.md) · [角色迭代图鉴](MASCOT.md) · [脚本索引](archive/SCRIPTS.md) · [大文件下载](archive/PACKAGES.md) · [原始素材库说明](SOURCE_README.md)

<a href="10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F/Focus_06B.png"><img src="10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F/Preview.png" width="480" alt="初音重工 Focus 6F 定稿"></a>

### Focus 海报 · 定稿 6F

[完整 PNG](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F/Focus_06B.png) · [打包的 Blender 工程](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F/Focus_06B.blend) · [八张图层](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F/layers) · [标题 SVG](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F/Title_06B.svg) · [标题对照](10_Team_Mascot/Mechanical_13_Rig/Focus_RealScale/Focus_6B_Cradle/Final_6F/Title_comparison.png)

定稿以文件夹名 `Final_6F` 为准。内部沿用 `Focus_06B`，便于历史脚本继续找到图像和工程。

### 素材导航

| 目录 | 内容 |
| --- | --- |
| [00](00_Raw_Source_Rmiku2025) · [01](01_Video_16Years_ThemeColors) · [02](02_Recent4Years_ColorArchive) | 2025 原始立绘、2010–2025 主题色、2022–2025 关键帧与色卡 |
| [03](03_PS_Layered_Costumes) · [04](04_GSR_Official_Racing_Suits) | 高清原画、服装蒙版、分层 PSD、车队制服和资料来源 |
| [05](05_2016_2018_2020_ColorArchive) · [06](06_Pinterest_Element_References) | 三届补充色彩档案与造型参考 |
| [07](07_Merch_Design_Prep) · [08](08_Tools_And_MCP) | 设计色票、印刷模板、刀模、工具源码和测试 |
| [09](09_Merch_Deliverables) | RM2027 字云、贴纸、鼠标垫、亚克力砖与打样稿 |
| [10](10_Team_Mascot) | 脸模、机械造型、服装、角色绑定、姿态与海报迭代 |
| [11](11_RM_42mm_Ball) | 球体参考、标识贴图、模型、渲染和海报 |

### 完整还原

共 4,235 个归档文件，约 5.52 GB。Git 保存 4,004 个文件，另有 231 个文件放在 [archive-v1](https://github.com/34fdsf232sa/HATSUNE-Industry-Art-Design-2D-3D/releases/tag/archive-v1) 的 33 个 ZIP 内，包括原始影片、较大的 PSD、Blender 工程及高清素材。直接下载 GitHub 源码 ZIP 只会获得 Git 部分。

安装 Git、Python 3.10+ 和 GitHub CLI，用有权访问此私有仓库的账号登录 `gh` 后执行以下命令。

```powershell
gh repo clone 34fdsf232sa/HATSUNE-Industry-Art-Design-2D-3D
cd HATSUNE-Industry-Art-Design-2D-3D
git checkout archive-v1
python archive/restore.py
```

脚本按包下载，跳过内容一致的文件，保留本地修改，最后逐项校验 SHA-256。中断后可重跑。使用 `--section 10` 只还原角色目录，使用 `--from-dir "E:/ZIP"` 读取已有分包，使用 `--verify-only` 只校验。若要手动下载，查阅[分包目录](archive/PACKAGES.md)。校验依据为[逐文件清单](archive/files.csv)和[分包哈希](archive/packages.json)。

### 归档范围与使用

归档保留原目录结构。原根说明改名为 `SOURCE_README.md`。额外收录周年影片、字体研究脚本直接引用的两份手册，以及 [Photoshop MCP](08_Tools_And_MCP/servers/photoshop-mcp) 和 [Merch Tools MCP](08_Tools_And_MCP/servers/merch-tools-mcp) 的源码、说明和测试。未收录 Blender 安装程序及便携运行目录、虚拟环境、Python 字节码、嵌套 Git 历史和本机账户凭据。部分旧说明中的本机路径需随环境调整。

原画、字体、商标、参考照片、模型、影片和第三方工具各自保留其来源与权利归属。归档用于内部设计研究和版本追溯，公开发布或商用前应逐项确认授权。
