# 初音重工 · Focus 03 第二版

打开 index.html 切换三版，点击图像查看原尺寸。Compare.png 是并排预览，Grip.png 为手部放大图。单张成稿均为 1440 × 1800 像素，沿用原稿比例。

| 稿件 | 字形 | 源文件 |
| --- | --- | --- |
| Focus_01.png | DotGothic16 | Focus_01.blend |
| Focus_04.png | Train One | Focus_04.blend |
| Focus_06.png | 参考 Dela Gothic One 粗黑字重重绘的四字标题 | Focus_06.blend |

Type 文件夹内是四字矢量路径，无需安装字体。06 保留「初」的斜笔，06B 的「初」全部改成直角。两个版本共用「音重工」。

每个 Blender 海报工程都有纸底与点阵、竖排标题、人物、球及边栏与取景框五层。标题在 Blender 内是图片层，需改笔画时编辑 SVG。Output 里是 Blender 2D Kits 渲染结果。layers 文件夹保留独立图层。

三维姿势另存于 ../../Poses/03_Focus_Ball_v2.blend。为了配合原手势按指间距缩放了球。海报独立合成蓝白网点，并用球面原贴图单独套印标志。球是美术道具，表面细节按画面表现处理。旧版螺母工程保留。

重建脚本保存在 ../../source 目录，依次运行 clean_grip.py（Blender）、focus_ball.py 和 alternate_initial.py（Python）、pack_focus.ps1（Blender 2D Kits）。grip_ball.py 在 Blender 中生成三维姿势，再用 fit_grip.py 贴合指垫。球素材位于项目根目录的 11_RM_42mm_Ball/Poster_v2。

