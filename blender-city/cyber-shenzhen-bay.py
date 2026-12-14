# 赛博深圳 · 海湾版 — 按真实深圳湾天际线构图
# 用法：脚本区打开本文件 → 点播放按钮运行 → F12 出图 / 渲染→渲染动画 出视频
# 构图：海面前景倒影 + 岸线高楼群 + 左春笋 + 右平安金融中心 + 飞车光轨 + 低雾

import bpy
import random
import math
import mathutils

random.seed(88)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def 入口(节点, 英文名, 中文名):
    for 名 in (英文名, 中文名):
        if 名 in 节点.inputs:
            return 节点.inputs[名]
    raise KeyError(英文名)

def 材质(名, 色, 粗糙=0.5, 金属=0.0, 发光=None, 发光强=0.0):
    m = bpy.data.materials.new(名)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    入口(b, "Base Color", "基础色").default_value = (*色, 1)
    入口(b, "Roughness", "粗糙度").default_value = 粗糙
    入口(b, "Metallic", "金属度").default_value = 金属
    if 发光:
        入口(b, "Emission Color", "自发光颜色").default_value = (*发光, 1)
        入口(b, "Emission Strength", "自发光强度").default_value = 发光强
    return m

def 楼材(名, 窗色):
    """深色玻璃幕墙 + 密集暖窗"""
    m = bpy.data.materials.new(名)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    入口(b, "Base Color", "基础色").default_value = (0.012, 0.02, 0.035, 1)
    入口(b, "Roughness", "粗糙度").default_value = 0.22
    入口(b, "Metallic", "金属度").default_value = 0.7
    坐标 = nt.nodes.new("ShaderNodeTexCoord")
    映射 = nt.nodes.new("ShaderNodeMapping")
    入口(映射, "Scale", "缩放").default_value = (5, 13, 1)
    砖 = nt.nodes.new("ShaderNodeTexBrick")
    入口(砖, "Mortar Size", "灰浆大小").default_value = 0.045
    入口(砖, "Brick Width", "砖宽").default_value = 0.5
    入口(砖, "Row Height", "行高").default_value = 0.25
    入口(砖, "Color1", "颜色1").default_value = (*窗色, 1)
    入口(砖, "Color2", "颜色2").default_value = (0.008, 0.012, 0.02, 1)
    入口(砖, "Mortar", "灰浆").default_value = (0, 0, 0, 1)
    nt.links.new(坐标.outputs["UV"], 映射.inputs["Vector"])
    nt.links.new(映射.outputs["Vector"], 砖.inputs["Vector"])
    nt.links.new(砖.outputs["Color"], 入口(b, "Emission Color", "自发光颜色"))
    入口(b, "Emission Strength", "自发光强度").default_value = 2.6
    return m

青 = 材质("霓虹青", (0, .08, .1), 发光=(0, .95, 1), 发光强=7)
品红 = 材质("霓虹品红", (.1, 0, .07), 发光=(1, .12, .75), 发光强=7)
紫 = 材质("霓虹紫", (.05, 0, .1), 发光=(.55, .25, 1), 发光强=6)
橙 = 材质("霓虹橙", (.1, .04, 0), 发光=(1, .5, .08), 发光强=6)
霓虹 = [青, 品红, 紫, 橙]
楼材组 = [楼材("楼暖窗", (1, .72, .38)), 楼材("楼冷窗", (.55, .85, 1)),
          楼材("楼青窗", (.25, 1, .92)), 楼材("楼白窗", (.9, .93, 1))]

def 盒(名, 位置, 尺寸, 材):
    bpy.ops.mesh.primitive_cube_add(location=位置)
    o = bpy.context.active_object
    o.name = 名
    o.dimensions = 尺寸
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if 材:
        o.data.materials.append(材)
    return o

# ---------- 海面（前景，反射霓虹）----------
海材 = bpy.data.materials.new("海面")
海材.use_nodes = True
nt = 海材.node_tree
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
入口(b, "Base Color", "基础色").default_value = (0.004, 0.01, 0.025, 1)
入口(b, "Roughness", "粗糙度").default_value = 0.06
入口(b, "Metallic", "金属度").default_value = 0.9
噪声 = nt.nodes.new("ShaderNodeTexNoise")
入口(噪声, "Scale", "缩放").default_value = 2.2
入口(噪声, "Detail", "细节").default_value = 5
凹凸 = nt.nodes.new("ShaderNodeBump")
入口(凹凸, "Strength", "强度").default_value = 0.35
nt.links.new(噪声.outputs["Fac"], 入口(凹凸, "Height", "高度"))
nt.links.new(凹凸.outputs["Normal"], 入口(b, "Normal", "法向"))
盒("海面", (0, -95, -0.6), (520, 190, 1.2), 海材)
盒("岸线地面", (0, 55, -0.5), (520, 130, 1), 材质("地面", (.01, .014, .025), 粗糙=.18, 金属=.5))
盒("海堤光带", (0, -1.5, 0.25), (520, 0.5, 0.5), 青)

# ---------- 岸线高楼群（前排低、后排高）----------
for 排, (y, 高基) in enumerate([(16, 38), (58, 62), (104, 88), (154, 112)]):
    x = -305
    while x < 305:
        宽 = random.uniform(13, 24)
        深 = random.uniform(12, 20)
        高 = 高基 * random.uniform(0.55, 1.25)
        if abs(x + 118) < 26 or abs(x - 118) < 30:  # 给春笋/平安留位
            x += 宽 + random.uniform(16, 30)
            continue
        楼心x, 楼心y = x + 宽 / 2, y + random.uniform(-4, 4)
        材 = random.choice(楼材组)
        # 分段收分：下段宽、上段窄，不再是一根方柱子
        段数 = random.choice([2, 2, 3])
        已高, 当前宽, 当前深 = 0, 宽, 深
        for 段 in range(段数):
            段高 = 高 / 段数 * random.uniform(0.85, 1.15) if 段 < 段数 - 1 else 高 - 已高
            盒("高楼段", (楼心x, 楼心y, 已高 + 段高 / 2), (当前宽, 当前深, 段高), 材)
            已高 += 段高
            当前宽 *= random.uniform(0.78, 0.92)
            当前深 *= random.uniform(0.82, 0.95)
        楼 = 盒("高楼裙楼", (楼心x, 楼心y, 3), (宽 * 1.25, 深 * 1.3, 6), 材)
        楼.location.x, 楼.location.y = 楼心x, 楼心y
        # 塔冠 / 尖顶 / 天线
        冠型 = random.random()
        if 冠型 < 0.35:
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=当前宽 * 0.72, radius2=0.3,
                                            depth=random.uniform(7, 14),
                                            location=(楼心x, 楼心y, 高 + 5))
            冠 = bpy.context.active_object
            冠.name = "塔冠"
            冠.rotation_euler.z = math.radians(45)
            冠.data.materials.append(材)
        elif 冠型 < 0.6:
            bpy.ops.mesh.primitive_cylinder_add(radius=0.35, depth=random.uniform(10, 22),
                                                location=(楼心x, 楼心y, 高 + 8))
            针 = bpy.context.active_object
            针.name = "天线"
            针.data.materials.append(random.choice(霓虹))
        # 正面竖向鳍片（幕墙肌理）
        for i in range(1, 4):
            盒("幕墙鳍", (楼心x - 宽 / 2 + 宽 * i / 4, 楼心y - 深 / 2 - 0.35, 高 * 0.42),
               (0.45, 0.7, 高 * 0.84), 材)
        边 = random.choice(霓虹)
        # 竖向霓虹边（正面两角）
        for dx in (-宽 / 2, 宽 / 2):
            盒("竖光边", (楼.location.x + dx, 楼.location.y - 深 / 2 - 0.15, 高 / 2),
               (0.32, 0.32, 高), 边)
        # 楼顶细边
        盒("顶光边", (楼.location.x, 楼.location.y - 深 / 2 - 0.15, 高),
           (宽, 0.32, 0.32), 边)
        # 横向光带
        if random.random() < 0.5:
            盒("横光带", (楼.location.x, 楼.location.y - 深 / 2 - 0.15,
                          高 * random.uniform(0.3, 0.8)), (宽, 0.3, 0.3), random.choice(霓虹))
        # 屋顶招牌
        if random.random() < 0.4:
            盒("招牌", (楼.location.x, 楼.location.y - 深 / 2 - 0.4, 高 - 2.5),
               (宽 * 0.55, 0.4, 2.2), random.choice(霓虹))
        x += 宽 + random.uniform(16, 30)

# ---------- 春笋（左）：旋转成型竹笋轮廓 ----------
轮廓 = [(16.5, 0), (16.8, 18), (16.2, 45), (14.6, 80), (12.2, 115),
        (9.2, 145), (5.8, 168), (2.6, 184), (0.4, 194)]
点 = [(r, 0, z) for r, z in 轮廓]
网格 = bpy.data.meshes.new("春笋网格")
网格.from_pydata(点, [(i, i + 1) for i in range(len(点) - 1)], [])
春笋 = bpy.data.objects.new("春笋", 网格)
bpy.context.collection.objects.link(春笋)
春笋.location = (-118, 30, 0)
螺旋 = 春笋.modifiers.new("旋转", 'SCREW')
螺旋.angle = math.tau
螺旋.steps = 48
螺旋.use_smooth_shade = True
春笋.data.materials.append(楼材("春笋幕墙", (1, .8, .45)))
for i in range(28):  # 竖肋
    a = i / 28 * math.tau
    肋 = 盒("春笋肋", (-118 + math.cos(a) * 13.6, 30 + math.sin(a) * 13.6, 82),
            (0.4, 0.4, 168), 材质("金肋", (.12, .08, .02), 发光=(1, .78, .38), 发光强=4.5))
    肋.rotation_euler = (math.sin(a) * 0.082, -math.cos(a) * 0.082, 0)
for z, r in [(38, 16.9), (105, 13.2)]:  # 横向光环
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.32,
                                     location=(-118, 30, z))
    环 = bpy.context.active_object
    环.name = "春笋光环"
    环.data.materials.append(青)

# ---------- 平安金融中心（右）：方柱 + 收分裙楼 + 天线 ----------
盒("平安裙楼", (118, 26, 7), (58, 34, 14), 楼材("裙楼", (1, .8, .5)))
盒("平安裙楼光带", (118, 8.6, 14.2), (58, 0.4, 0.4), 青)
平安 = 盒("平安金融中心", (118, 34, 105), (30, 30, 210), 楼材("平安幕墙", (.65, .88, 1)))
for dx in (-15.2, 15.2):
    for dy in (-15.2, 15.2):
        盒("平安竖边", (118 + dx, 34 + dy, 105), (0.5, 0.5, 212), 青)
for z in (55, 115, 175, 209):
    盒("平安横带", (118, 18.6, z), (30.6, 0.4, 0.4), 品红 if z % 2 else 青)
盒("平安中线", (118, 18.6, 105), (0.45, 0.45, 210), 品红)
bpy.ops.mesh.primitive_cylinder_add(radius=0.55, depth=36, location=(118, 34, 228))
天线 = bpy.context.active_object
天线.name = "平安天线"
天线.data.materials.append(品红)

# ---------- 岸边低层商业 + 路灯 ----------
for x in range(-220, 221, 22):
    if random.random() < 0.25:
        continue
    高 = random.uniform(4, 8)
    盒("岸边商业", (x, 4, 高 / 2), (18, 9, 高), random.choice(楼材组))
    盒("商业光带", (x, -0.7, 高), (18, 0.35, 0.35), random.choice(霓虹))
for x in range(-240, 241, 16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(x, -4, 4.5))
    灯 = bpy.context.active_object
    灯.name = "岸边路灯"
    灯.data.materials.append(橙)

# ---------- 飞车光轨（曲线）----------
def 光轨(起点, 控制, 终点, 材, 粗=0.32):
    曲线 = bpy.data.curves.new("光轨", 'CURVE')
    曲线.dimensions = '3D'
    曲线.bevel_depth = 粗
    样条 = 曲线.splines.new('BEZIER')
    样条.bezier_points.add(2)
    for 点, 坐标 in zip(样条.bezier_points, [起点, 控制, 终点]):
        点.co = 坐标
        点.handle_left_type = 点.handle_right_type = 'AUTO'
    物 = bpy.data.objects.new("飞车光轨", 曲线)
    bpy.context.collection.objects.link(物)
    物.data.materials.append(材)
    return 物

光轨((-260, -30, 95), (-60, -55, 150), (190, -20, 128), 青)
光轨((-260, -42, 88), (-60, -66, 142), (190, -32, 120), 品红)
光轨((260, -10, 70), (40, -48, 105), (-230, 0, 82), 青, 0.28)
光轨((-40, -70, 165), (70, -40, 195), (260, -60, 150), 紫, 0.3)

# 飞车（沿直线穿行）
for i in range(14):
    高 = random.uniform(45, 140)
    起 = random.uniform(-250, 250)
    材 = random.choice(霓虹)
    车 = 盒("飞车", (起, random.uniform(-55, -8), 高),
            (random.uniform(7, 15), 0.55, 0.55), 材)
    车.keyframe_insert("location", frame=1)
    车.location.x = 起 + random.choice([-1, 1]) * random.uniform(180, 380)
    车.keyframe_insert("location", frame=240)

# ---------- 夜空 + 低雾 ----------
世界 = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
bpy.context.scene.world = 世界
世界.use_nodes = True
背景 = next(n for n in 世界.node_tree.nodes if n.type == "BACKGROUND")
入口(背景, "Color", "颜色").default_value = (0.006, 0.01, 0.028, 1)
入口(背景, "Strength", "强度").default_value = 1.0

雾材 = bpy.data.materials.new("雾")
雾材.use_nodes = True
nt = 雾材.node_tree
nt.nodes.clear()
出 = nt.nodes.new("ShaderNodeOutputMaterial")
体积 = nt.nodes.new("ShaderNodeVolumePrincipled")
入口(体积, "Density", "密度").default_value = 0.0022
入口(体积, "Color", "颜色").default_value = (0.3, 0.5, 0.85, 1)
nt.links.new(体积.outputs["Volume"], 出.inputs["Volume"])
雾体 = 盒("雾体", (0, 10, 42), (560, 320, 90), 雾材)
雾体.hide_viewport = True

# ---------- 灯光 / 相机 / 渲染 ----------
bpy.ops.object.light_add(type='SUN', location=(120, -80, 200))
太阳 = bpy.context.active_object
太阳.data.energy = 0.5
太阳.data.color = (0.55, 0.72, 1.0)
太阳.rotation_euler = (math.radians(55), 0, math.radians(30))

bpy.ops.object.camera_add(location=(-30, -215, 30))
相机 = bpy.context.active_object
方向 = mathutils.Vector((0, 20, 62)) - mathutils.Vector(相机.location)
相机.rotation_euler = 方向.to_track_quat('-Z', 'Y').to_euler()
相机.data.lens = 30
bpy.context.scene.camera = 相机

场景 = bpy.context.scene
场景.render.engine = 'CYCLES'
场景.cycles.samples = 256
场景.cycles.use_denoising = True
场景.cycles.max_bounces = 12
场景.cycles.transmission_bounces = 6
try:
    场景.cycles.device = 'GPU'
except Exception:
    pass
场景.render.resolution_x = 1920
场景.render.resolution_y = 1080
场景.view_settings.view_transform = 'Filmic'
场景.frame_start, 场景.frame_end, 场景.render.fps = 1, 240, 24
try:
    场景.render.image_settings.media_type = 'VIDEO'
except Exception:
    pass
try:
    场景.render.image_settings.file_format = 'FFMPEG'
except Exception:
    pass
场景.render.ffmpeg.format = 'MPEG4'
场景.render.ffmpeg.codec = 'H264'
场景.render.filepath = "//赛博深圳海湾版.mp4"

# 相机缓推 + 横移（10 秒）
for 帧, 位置 in [(1, (-70, -330, 42)), (240, (55, -292, 58))]:
    相机.location = 位置
    方向 = mathutils.Vector((0, 20, 62)) - mathutils.Vector(位置)
    相机.rotation_euler = 方向.to_track_quat('-Z', 'Y').to_euler()
    相机.keyframe_insert("location", frame=帧)
    相机.keyframe_insert("rotation_euler", frame=帧)
场景.frame_set(1)
print("赛博深圳海湾版生成完成：F12 出图，渲染→渲染动画 出视频")

# ---------- 按真实深圳湾照片补的细节 ----------
金 = 材质("春笋金肋", (.12, .08, .02), 发光=(1, .78, .38), 发光强=5.5)
# 春笋塔尖亮点
bpy.ops.mesh.primitive_uv_sphere_add(radius=2.2, location=(-118, 30, 196))
尖 = bpy.context.active_object
尖.name = "春笋塔尖光"
尖.data.materials.append(材质("塔尖白光", (.2, .2, .2), 发光=(1, .95, .85), 发光强=14))
# 春笋底部菱形网格裙
for i in range(18):
    a = i / 18 * math.tau
    斜 = 盒("春笋底斜撑", (-118 + math.cos(a) * 16.6, 30 + math.sin(a) * 16.6, 9),
            (0.45, 0.45, 20), 金)
    斜.rotation_euler = (math.sin(a) * 0.5, -math.cos(a) * 0.5, 0.6)
# 星光桥：横跨海面的蓝色步行桥（人才公园标志）
桥蓝 = 材质("星光桥蓝", (0, .03, .12), 发光=(.1, .45, 1), 发光强=6)
盒("星光桥面", (0, -62, 6), (520, 7, 1.2), 桥蓝)
盒("星光桥光带", (0, -65.8, 5.2), (520, 0.5, 2.2), 桥蓝)
for x in range(-240, 241, 48):
    盒("桥墩", (x, -62, 2.5), (2.2, 5, 5), 桥蓝)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(x, -65, 8.2))
    桥灯 = bpy.context.active_object
    桥灯.name = "桥灯"
    桥灯.data.materials.append(橙)
# 春茧（深圳湾体育中心）：低矮网壳
bpy.ops.mesh.primitive_uv_sphere_add(radius=30, location=(205, 34, 0))
春茧 = bpy.context.active_object
春茧.name = "春茧"
春茧.scale = (1.5, 0.85, 0.34)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
春茧.data.materials.append(楼材("春茧网壳", (.75, .85, 1)))
线框 = 春茧.modifiers.new("网壳线", 'WIREFRAME')
线框.thickness = 0.35
# 楼体 LED 幕墙（紫/粉整面发光，灯光秀同款）
for i in range(16):
    x = random.uniform(-230, 230)
    if abs(x + 118) < 30 or abs(x - 118) < 34:
        continue
    高 = random.uniform(38, 95)
    盒("LED幕墙楼", (x, random.uniform(52, 92), 高 / 2),
       (random.uniform(12, 19), 14, 高),
       材质(f"LED{i}", (.03, 0, .05),
            发光=random.choice([(.62, .3, 1), (1, .35, .8), (.3, .6, 1), (1, .55, .25)]),
            发光强=1.15))
场景.frame_set(1)
print("真实细节已补：星光桥、春茧、春笋金肋塔尖、LED幕墙楼")

# ---------- 真实灯光：月光 + 霓虹补光 + 辉光后期 ----------
太阳.data.energy = 1.6
for 位置, 颜色, 能量 in [((-160, -60, 90), (0.1, 0.8, 1.0), 90000),
                         ((170, -50, 110), (1.0, 0.25, 0.75), 80000),
                         ((0, -120, 40), (0.35, 0.5, 1.0), 50000)]:
    bpy.ops.object.light_add(type='POINT', location=位置)
    补光 = bpy.context.active_object
    补光.name = "霓虹补光"
    补光.data.energy = 能量
    补光.data.color = 颜色
    补光.data.shadow_soft_size = 18
try:
    场景.use_nodes = True
    合成 = 场景.node_tree
    合成.nodes.clear()
    渲染层 = 合成.nodes.new("CompositorNodeRLayers")
    辉光 = 合成.nodes.new("CompositorNodeGlare")
    try:
        辉光.glare_type = 'FOG_GLOW'
    except Exception:
        pass
    辉光.quality = 'HIGH'
    try:
        辉光.threshold = 0.55
        辉光.size = 8
    except Exception:
        pass
    输出 = 合成.nodes.new("CompositorNodeComposite")
    合成.links.new(渲染层.outputs["Image"], 辉光.inputs["Image"])
    合成.links.new(辉光.outputs["Image"], 输出.inputs["Image"])
except Exception as 错:
    print("辉光后期没加上，不影响渲染：", 错)
场景.frame_set(1)
print("真实灯光已开：Cycles 256 采样 + 降噪 + 辉光，一帧几分钟")
