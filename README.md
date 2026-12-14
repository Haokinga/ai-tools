# ai-tools

用代码生成真实城市夜景的 Blender 工具集。单文件脚本，数据和贴图都嵌在文件里，打开 Blender 跑一下就行，不用拼路径。

![香港维港夜景](images/hongkong.jpg)

## 工具

### 1. 香港维港真实数据生成器

`blender-city/hongkong-victoria-harbour.py`

- 7,356 栋建筑，真实轮廓和高度，数据来自 OpenStreetMap
- 中环 + 尖沙咀两岸，IFC、中银大厦、环球贸易广场都在真实位置
- 夜景灯光、窗户贴图全部代码生成，无外部素材
- Blender 5.3 测试通过

![八个角度环绕渲染](images/hongkong-orbit.jpg)

用法：Blender → 脚本工作区 → 打开脚本 → 运行。整座城按 1% 比例缩放，视口里能直接看全。

### 2. 赛博深圳海湾版

`blender-city/cyber-shenzhen-bay.py`

- 按深圳湾真实夜景布局：海面倒影、春笋、平安金融中心、春茧、LED 幕墙楼群
- 四排楼群，排距 40 多米，楼距 16–30 米，不挤
- 纯代码生成，改参数就能换布局

## 为什么做这个

手动建一座城太慢，下载的模型要么是灰模要么不能商用。这个仓库的思路是：真实地理数据 + 代码生成材质和灯光，一键出能渲染的城市夜景，适合做视频背景、封面图和 3D 场景底座。

## 许可证

代码 MIT。建筑轮廓数据 © OpenStreetMap contributors，ODbL 许可证。
