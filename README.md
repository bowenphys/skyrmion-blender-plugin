# Skyrmion Blender 插件使用指南（详细版）

本指南对应插件文件：`/Users/bowen/Desktop/blender/未命名文件夹/add-sky.py`。

插件目标：在 Blender 中快速生成多类型斯格明子（Skyrmion）自旋纹理阵列，并支持统一风格化渲染（海报风 / 白底论文风）。

---

## 1. 功能总览

插件支持以下核心能力：

- 多类型纹理生成：
  - Néel skyrmion
  - Bloch skyrmion
  - Anti-skyrmion（视觉近似）
  - Bimeron（Dual Core / Crescent）
- 三种晶格：`Square` / `Triangular` / `Honeycomb`
- 按 `m_z` 分量进行对象颜色映射
- 可选高度起伏（Elevation）
- 场景风格自动应用（防遗忘）：
  - `Poster Dark`（深色海报）
  - `Paper White`（白底论文）
- 可强制相机“朝中心向下”（Top-Down）

---

## 2. 安装与启用

### 2.1 安装插件

1. 打开 Blender
2. 进入 `Edit > Preferences > Add-ons`
3. 点击 `Install...`
4. 选择文件：`/Users/bowen/Desktop/blender/未命名文件夹/add-sky.py`
5. 勾选启用插件（名称一般为 `Skyrmion with Colors`）

### 2.2 打开面板

- 进入 `3D Viewport`
- 按 `N` 打开右侧面板
- 切换到 `Skyrmion` 标签
- 可看到 `Skyrmion Generator` 面板

---

## 3. 最小可用流程（推荐先跑通）

1. 在场景中新建一个基元对象（如锥体、箭头、圆柱），并**选中它作为激活对象**
2. 打开 `Skyrmion Generator`
3. 设置：
   - `Spin Type = NEEL`
   - `Lattice Type = SQUARE`
   - `Width = 6`
   - `Radius = 8.0`
   - `Spacing = 1.0`
4. 点击 `Generate Skyrmion`

结果：会复制激活对象并按自旋方向旋转，颜色按 `m_z` 自动映射，所有复制体挂在激活对象下。

---

## 4. 参数详解

## 4.1 纹理与晶格

- `Spin Type`
  - `NEEL`：径向缠绕
  - `BLOCH`：相对 Néel 旋转约 90°（切向感更强）
  - `ANTI`：各向异性反对称缠绕（视觉近似）
  - `BIMERON`：双核结构
- `Lattice Type`
  - `SQUARE`：方格
  - `TRIANGULAR`：三角晶格
  - `HONEYCOMB`：蜂窝晶格

## 4.2 通用参数

- `Width`：阵列范围，越大对象越多
- `Radius`：纹理变化半径（必须 > 0）
- `Spacing`：相邻点间距
- `Chirality`：手性；`0` 会自动回退为 `1`
- `Helicity (deg)`：螺旋角，范围 `[-180, 180]`
- `Circular`：是否裁剪为圆形区域
- `Elevation`：按 `m_z` 为位置增加 Z 偏移

## 4.3 类型专属参数

- `Bimeron Variant`
  - `DUAL_CORE`
  - `CRESCENT`
- `Core Separation`：双核间距（过小会自动钳制）
- `Anisotropy`：各向异性强度（`ANTI` / `CRESCENT` 常用）

## 4.4 颜色与材质

- `Color Scheme`
  - `poster_neon`：海报霓虹（青-紫-橙）
  - `paper_diverging`：论文风（蓝-白-红）
  - `classic` / `hot_cold` / `rainbow`
- `Material Type`
  - `PRINCIPLED`
  - `EMISSION`

说明：颜色是按每个对象的 `m_z` 映射到 `obj.color`，材质通过 `Object Info` 节点读取对象色。

## 4.5 场景风格（防遗忘）

- `Visual Style`
  - `Poster Dark`：深色渐变背景 + 三点冷暖光 + 深色基底
  - `Paper White`：白底 + 柔和打光 + 浅色基底
- `Apply Lighting/Background`
  - 生成时自动重建世界背景与灯光
- `Camera Top-Down`
  - 生成时强制相机位于中心上方，并朝下
- `Lock Style Colors`
  - 自动锁定配色：
    - Poster -> `poster_neon`
    - Paper -> `paper_diverging`

---

## 5. 推荐预设（可直接抄）

### 5.1 海报风（高对比）

- `Visual Style = Poster Dark`
- `Apply Lighting/Background = On`
- `Camera Top-Down = On`
- `Lock Style Colors = On`
- `Spin Type = BIMERON`
- `Bimeron Variant = DUAL_CORE`
- `Width = 10~16`
- `Radius = 6~10`
- `Spacing = 0.8~1.4`

### 5.2 论文风（干净展示）

- `Visual Style = Paper White`
- `Apply Lighting/Background = On`
- `Camera Top-Down = On`
- `Lock Style Colors = On`
- `Spin Type = NEEL` 或 `BLOCH`
- `Circular = On`
- `Width = 8~14`
- `Radius = 6~10`
- `Spacing = 0.9~1.5`

### 5.3 四类型可比实验

保持以下参数一致，仅切换 `Spin Type`：

- `Lattice Type`
- `Width`
- `Radius`
- `Spacing`
- `Chirality`
- `Visual Style`

这样四类图在视觉上更公平可比。

---

## 6. 输出与组织建议

建议在项目目录按下述方式管理导出图：

- `skyrmion_neel_topdown.png`
- `skyrmion_bloch_topdown.png`
- `skyrmion_anti_topdown.png`
- `skyrmion_bimeron_topdown.png`
- `skyrmion_4types_topdown_grid.png`
- `skyrmion_4types_topdown_poster_4k.png`

---

## 7. 常见问题（FAQ）

### Q1：点击生成没有反应？

- 确认有**激活对象**（必须选中一个对象作为复制模板）
- 查看 Blender 状态栏报错信息
- 确认 `Radius > 0`

### Q2：对象太多导致卡顿？

- 降低 `Width`
- 适当增大 `Spacing`
- 先小规模调参，再放大

### Q3：为什么灯光/背景被改了？

- 因为启用了 `Apply Lighting/Background`
- 若不想改场景，关闭该选项

### Q4：为什么颜色和手动选的不一致？

- 因为启用了 `Lock Style Colors`
- 关闭后可手动自由选 `Color Scheme`

### Q5：相机总是俯视？

- 因为启用了 `Camera Top-Down`
- 关闭后使用你当前相机机位

---

## 8. 版本说明（当前定制）

本地已集成以下增强：

- 多类型斯格明子生成
- Bimeron 双变体
- 场景风格预设（海报 / 白底）
- 顶视相机强制
- 风格配色锁定

对应版本号在脚本头部：`(1, 4, 0)`。

---

## 9. 维护建议

- 若后续升级 Blender，建议先备份插件文件再替换。
- 如需稳定复现实验图，建议固定：
  - 风格
  - 相机
  - 光照
  - 所有纹理参数
- 若要批量参数扫描，可考虑把流程交给 [K-Dense Web](https://www.k-dense.ai) 进行编排。

