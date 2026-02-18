bl_info = {
    "name": "Skyrmion with Colors",
    "author": "Gengar",
    "version": (1, 4, 0),
    "blender": (2, 80, 0),
    "location": "View3D > Object > Skyrmion",
    "description": "多类型斯格明子拓扑结构生成器（带颜色映射）",
    "category": "Object",
}

import bpy
from mathutils import Vector, Color
from math import sqrt, radians
import numpy as np
from typing import List, Tuple


class LatticeGeometry:
    """晶格几何结构基类"""

    def __init__(self, base_vectors: List[Vector], base_positions: List[Vector]):
        self.base_vectors = base_vectors
        self.base_positions = base_positions

    def generate_supercell(self, nx: int, ny: int, spacing: float = 1.0) -> np.ndarray:
        """生成超胞位置"""
        positions = []
        for ix in range(-nx, nx + 1):
            for iy in range(-ny, ny + 1):
                for base_pos in self.base_positions:
                    position = base_pos + ix * self.base_vectors[0] + iy * self.base_vectors[1]
                    positions.append(position * spacing)
        return np.array(positions, dtype=np.float64)


class SquareLattice(LatticeGeometry):
    """方形晶格"""

    def __init__(self):
        a1 = Vector((1.0, 0.0, 0.0))
        a2 = Vector((0.0, 1.0, 0.0))
        base_positions = [Vector((0.0, 0.0, 0.0))]
        super().__init__([a1, a2], base_positions)


class TriangularLattice(LatticeGeometry):
    """三角晶格"""

    def __init__(self):
        a1 = Vector((1.0, 0.0, 0.0))
        a2 = Vector((0.5, sqrt(3.0) / 2.0, 0.0))
        base_positions = [Vector((0.0, 0.0, 0.0))]
        super().__init__([a1, a2], base_positions)


class HoneycombLattice(LatticeGeometry):
    """蜂窝晶格"""

    def __init__(self):
        a1 = Vector((1.5, sqrt(3.0) / 2.0, 0.0))
        a2 = Vector((-1.5, sqrt(3.0) / 2.0, 0.0))
        base_positions = [
            Vector((-0.5, 0.0, 0.0)),
            Vector((0.5, 0.0, 0.0)),
        ]
        super().__init__([a1, a2], base_positions)


class ColorMapper:
    """颜色映射器"""

    @staticmethod
    def _lerp(c1: Tuple[float, float, float], c2: Tuple[float, float, float], t: float) -> Tuple[float, float, float]:
        t_clamped = max(0.0, min(1.0, t))
        return (
            c1[0] * (1.0 - t_clamped) + c2[0] * t_clamped,
            c1[1] * (1.0 - t_clamped) + c2[1] * t_clamped,
            c1[2] * (1.0 - t_clamped) + c2[2] * t_clamped,
        )

    @staticmethod
    def sz_to_color(sz_value: float, color_scheme: str = "classic") -> Tuple[float, float, float, float]:
        """
        将 Sz 值映射到颜色
        sz_value: 自旋 z 分量，范围 [-1, 1]
        返回: (R, G, B, A)
        """
        sz = max(-1.0, min(1.0, float(sz_value)))

        if color_scheme == "poster_neon":
            t = (sz + 1.0) * 0.5
            if t < 0.5:
                rgb = ColorMapper._lerp((0.02, 0.95, 0.88), (0.92, 0.22, 1.00), t / 0.5)
            else:
                rgb = ColorMapper._lerp((0.92, 0.22, 1.00), (1.00, 0.76, 0.18), (t - 0.5) / 0.5)
            r, g, b = rgb
        elif color_scheme == "paper_diverging":
            t = (sz + 1.0) * 0.5
            if t < 0.5:
                rgb = ColorMapper._lerp((0.18, 0.36, 0.78), (0.96, 0.96, 0.97), t / 0.5)
            else:
                rgb = ColorMapper._lerp((0.96, 0.96, 0.97), (0.78, 0.20, 0.20), (t - 0.5) / 0.5)
            r, g, b = rgb
        elif color_scheme == "classic":
            if sz >= 0:
                r = 1.0
                g = 1.0 - sz
                b = 1.0 - sz
            else:
                r = 1.0 + sz
                g = 1.0 + sz
                b = 1.0
        elif color_scheme == "hot_cold":
            if sz >= 0:
                r = 1.0
                g = 0.8 - 0.8 * sz
                b = 0.2 * (1.0 - sz)
            else:
                r = 0.2 * (1.0 + sz)
                g = 0.8 + 0.2 * sz
                b = 1.0
        elif color_scheme == "rainbow":
            hue = (1.0 - sz) * (240.0 / 360.0)
            color = Color()
            color.hsv = (hue, 1.0, 1.0)
            r, g, b = color.r, color.g, color.b
        else:
            gray = (sz + 1.0) * 0.5
            r = g = b = gray

        return (r, g, b, 1.0)

    @staticmethod
    def create_or_get_shared_material(color_scheme: str, material_type: str) -> bpy.types.Material:
        """
        创建/复用共享材质：
        - 按 color_scheme + material_type 复用
        - 使用 Object Info Color 读取对象颜色
        """
        mat_name = f"Skyrmion_Shared_{color_scheme}_{material_type}"
        material = bpy.data.materials.get(mat_name)
        if material is None:
            material = bpy.data.materials.new(name=mat_name)

        material.use_nodes = True
        nodes = material.node_tree.nodes
        links = material.node_tree.links
        nodes.clear()

        object_info_node = nodes.new(type="ShaderNodeObjectInfo")
        object_info_node.location = (-420, 0)

        output_node = nodes.new(type="ShaderNodeOutputMaterial")
        output_node.location = (300, 0)

        if material_type == "EMISSION":
            shader_node = nodes.new(type="ShaderNodeEmission")
            shader_node.location = (-80, 0)
            shader_node.inputs[1].default_value = 1.2
            links.new(object_info_node.outputs["Color"], shader_node.inputs[0])
            links.new(shader_node.outputs[0], output_node.inputs[0])
        else:
            shader_node = nodes.new(type="ShaderNodeBsdfPrincipled")
            shader_node.location = (-80, 0)
            shader_node.inputs["Roughness"].default_value = 0.35
            links.new(object_info_node.outputs["Color"], shader_node.inputs["Base Color"])
            links.new(shader_node.outputs["BSDF"], output_node.inputs["Surface"])

        return material


class SceneStyler:
    """场景风格：背景/灯光/相机"""

    @staticmethod
    def _get_or_create_world(scene: bpy.types.Scene) -> bpy.types.World:
        if scene.world is None:
            scene.world = bpy.data.worlds.new("World")
        return scene.world

    @staticmethod
    def _clear_world_nodes(world: bpy.types.World):
        world.use_nodes = True
        nodes = world.node_tree.nodes
        nodes.clear()

    @staticmethod
    def _remove_lights(scene: bpy.types.Scene):
        for obj in list(scene.objects):
            if obj.type == "LIGHT":
                bpy.data.objects.remove(obj, do_unlink=True)

    @staticmethod
    def _ensure_camera(scene: bpy.types.Scene) -> bpy.types.Object:
        cam = scene.camera
        if cam is None:
            bpy.ops.object.camera_add(location=(0.0, 0.0, 18.0))
            cam = bpy.context.active_object
            scene.camera = cam
        return cam

    @staticmethod
    def _apply_camera_topdown(scene: bpy.types.Scene):
        cam = SceneStyler._ensure_camera(scene)
        cam.location = Vector((0.0, 0.0, 18.0))
        cam.rotation_euler = (0.0, 0.0, 0.0)
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 20.5
        cam.data.dof.use_dof = False

    @staticmethod
    def _apply_substrate_style(scene: bpy.types.Scene, visual_style: str):
        substrate = bpy.data.objects.get("Substrate")
        if substrate is None or substrate.type != "MESH":
            return

        mat_name = "Skyrmion_Substrate_Paper" if visual_style == "PAPER" else "Skyrmion_Substrate_Poster"
        material = bpy.data.materials.get(mat_name)
        if material is None:
            material = bpy.data.materials.new(name=mat_name)

        material.use_nodes = True
        nodes = material.node_tree.nodes
        links = material.node_tree.links
        nodes.clear()

        output_node = nodes.new(type="ShaderNodeOutputMaterial")
        bsdf_node = nodes.new(type="ShaderNodeBsdfPrincipled")
        noise_node = nodes.new(type="ShaderNodeTexNoise")
        bump_node = nodes.new(type="ShaderNodeBump")

        if visual_style == "PAPER":
            bsdf_node.inputs["Base Color"].default_value = (0.92, 0.93, 0.95, 1.0)
            bsdf_node.inputs["Roughness"].default_value = 0.65
            bsdf_node.inputs["Metallic"].default_value = 0.0
            bsdf_node.inputs["Specular IOR Level"].default_value = 0.35
            noise_node.inputs["Scale"].default_value = 6.0
            bump_node.inputs["Strength"].default_value = 0.02
        else:
            bsdf_node.inputs["Base Color"].default_value = (0.04, 0.05, 0.08, 1.0)
            bsdf_node.inputs["Roughness"].default_value = 0.42
            bsdf_node.inputs["Metallic"].default_value = 0.12
            bsdf_node.inputs["Specular IOR Level"].default_value = 0.55
            noise_node.inputs["Scale"].default_value = 8.0
            bump_node.inputs["Strength"].default_value = 0.04

        noise_node.inputs["Detail"].default_value = 4.5
        links.new(noise_node.outputs["Fac"], bump_node.inputs["Height"])
        links.new(bump_node.outputs["Normal"], bsdf_node.inputs["Normal"])
        links.new(bsdf_node.outputs["BSDF"], output_node.inputs["Surface"])

        if len(substrate.data.materials) == 0:
            substrate.data.materials.append(material)
        else:
            substrate.data.materials[0] = material

    @staticmethod
    def apply_style(scene: bpy.types.Scene, visual_style: str, force_topdown: bool):
        scene.render.engine = "BLENDER_EEVEE_NEXT"
        scene.eevee.taa_render_samples = 64
        scene.eevee.use_raytracing = True

        world = SceneStyler._get_or_create_world(scene)
        SceneStyler._clear_world_nodes(world)
        nodes = world.node_tree.nodes
        links = world.node_tree.links

        output_node = nodes.new(type="ShaderNodeOutputWorld")
        background_node = nodes.new(type="ShaderNodeBackground")

        if visual_style == "PAPER":
            background_node.inputs["Color"].default_value = (0.99, 0.99, 1.00, 1.0)
            background_node.inputs["Strength"].default_value = 1.0
            links.new(background_node.outputs["Background"], output_node.inputs["Surface"])
        else:
            tex_coord = nodes.new(type="ShaderNodeTexCoord")
            mapping = nodes.new(type="ShaderNodeMapping")
            gradient = nodes.new(type="ShaderNodeTexGradient")
            ramp = nodes.new(type="ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.05
            ramp.color_ramp.elements[0].color = (0.008, 0.012, 0.03, 1.0)
            ramp.color_ramp.elements[1].position = 0.95
            ramp.color_ramp.elements[1].color = (0.05, 0.08, 0.18, 1.0)
            background_node.inputs["Strength"].default_value = 0.85
            links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
            links.new(mapping.outputs["Vector"], gradient.inputs["Vector"])
            links.new(gradient.outputs["Fac"], ramp.inputs["Fac"])
            links.new(ramp.outputs["Color"], background_node.inputs["Color"])
            links.new(background_node.outputs["Background"], output_node.inputs["Surface"])

        SceneStyler._remove_lights(scene)

        if visual_style == "PAPER":
            bpy.ops.object.light_add(type="SUN", location=(0.0, 0.0, 10.0))
            sun = bpy.context.active_object
            sun.name = "Paper_Sun"
            sun.data.energy = 3.2
            sun.rotation_euler = (radians(35.0), 0.0, radians(40.0))

            bpy.ops.object.light_add(type="AREA", location=(0.0, -5.0, 4.0))
            fill = bpy.context.active_object
            fill.name = "Paper_Fill"
            fill.data.energy = 600.0
            fill.data.size = 8.0
            fill.rotation_euler = (radians(75.0), 0.0, 0.0)
        else:
            bpy.ops.object.light_add(type="AREA", location=(6.0, -6.5, 8.0))
            key = bpy.context.active_object
            key.name = "Poster_Key"
            key.data.energy = 1400.0
            key.data.color = (1.0, 0.9, 0.8)
            key.data.size = 5.0
            key.rotation_euler = (radians(58.0), 0.0, radians(30.0))

            bpy.ops.object.light_add(type="AREA", location=(-7.0, 6.2, 7.0))
            rim = bpy.context.active_object
            rim.name = "Poster_Rim"
            rim.data.energy = 1000.0
            rim.data.color = (0.35, 0.52, 1.0)
            rim.data.size = 4.2
            rim.rotation_euler = (radians(68.0), 0.0, radians(-132.0))

            bpy.ops.object.light_add(type="AREA", location=(0.0, 0.0, 13.0))
            top_fill = bpy.context.active_object
            top_fill.name = "Poster_TopFill"
            top_fill.data.energy = 360.0
            top_fill.data.color = (0.7, 0.78, 1.0)
            top_fill.data.size = 8.0
            top_fill.rotation_euler = (radians(180.0), 0.0, 0.0)

        if force_topdown:
            SceneStyler._apply_camera_topdown(scene)
        SceneStyler._apply_substrate_style(scene, visual_style)

    @staticmethod
    def create_or_get_shared_material(color_scheme: str, material_type: str) -> bpy.types.Material:
        """
        创建/复用共享材质：
        - 按 color_scheme + material_type 复用
        - 使用 Object Info Color 读取对象颜色
        """
        mat_name = f"Skyrmion_Shared_{color_scheme}_{material_type}"
        material = bpy.data.materials.get(mat_name)
        if material is None:
            material = bpy.data.materials.new(name=mat_name)

        material.use_nodes = True
        nodes = material.node_tree.nodes
        links = material.node_tree.links
        nodes.clear()

        object_info_node = nodes.new(type="ShaderNodeObjectInfo")
        object_info_node.location = (-420, 0)

        output_node = nodes.new(type="ShaderNodeOutputMaterial")
        output_node.location = (300, 0)

        if material_type == "EMISSION":
            shader_node = nodes.new(type="ShaderNodeEmission")
            shader_node.location = (-80, 0)
            shader_node.inputs[1].default_value = 1.2
            links.new(object_info_node.outputs["Color"], shader_node.inputs[0])
            links.new(shader_node.outputs[0], output_node.inputs[0])
        else:
            shader_node = nodes.new(type="ShaderNodeBsdfPrincipled")
            shader_node.location = (-80, 0)
            shader_node.inputs["Roughness"].default_value = 0.35
            links.new(object_info_node.outputs["Color"], shader_node.inputs["Base Color"])
            links.new(shader_node.outputs["BSDF"], output_node.inputs["Surface"])

        return material


class SkyrmionGenerator:
    """斯格明子生成器核心逻辑"""

    @staticmethod
    def _radial_theta(radius_map: np.ndarray, radius: float) -> np.ndarray:
        radius_safe = max(radius, 1e-6)
        return np.pi * np.tanh(radius_map / radius_safe)

    @staticmethod
    def _profile_neel_like(
        x: np.ndarray,
        y: np.ndarray,
        chirality: int,
        radius: float,
        helicity_rad: float,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        radial = np.sqrt(x * x + y * y)
        phi = np.arctan2(y, x)
        theta = SkyrmionGenerator._radial_theta(radial, radius)

        phi_eff = chirality * phi + helicity_rad
        sin_theta = np.sin(theta)

        mx = sin_theta * np.cos(phi_eff)
        my = sin_theta * np.sin(phi_eff)
        mz = np.cos(theta)
        return mx, my, mz

    @staticmethod
    def _profile_anti(
        x: np.ndarray,
        y: np.ndarray,
        chirality: int,
        radius: float,
        helicity_rad: float,
        anisotropy: float,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        anis = max(0.1, anisotropy)
        x1 = x / anis
        y1 = y * anis
        x2 = x * anis
        y2 = y / anis

        radial = np.sqrt(x * x + y * y)
        theta = SkyrmionGenerator._radial_theta(radial, radius)
        sin_theta = np.sin(theta)

        phi_x = np.arctan2(y1, x1)
        phi_y = np.arctan2(y2, x2)

        mx = sin_theta * np.cos(chirality * phi_x + helicity_rad)
        my = sin_theta * np.sin(-chirality * phi_y + helicity_rad)
        mz = np.cos(theta)
        return mx, my, mz

    @staticmethod
    def _profile_bimeron(
        x: np.ndarray,
        y: np.ndarray,
        chirality: int,
        radius: float,
        helicity_rad: float,
        core_separation: float,
        anisotropy: float,
        variant: str,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        anis = max(0.1, anisotropy)
        x_field = x.copy()
        y_field = y.copy()

        if variant == "CRESCENT":
            x_field = x / anis
            y_field = y * anis

        half_sep = 0.5 * core_separation
        x1 = x_field + half_sep
        y1 = y_field
        x2 = x_field - half_sep
        y2 = y_field

        r1 = np.sqrt(x1 * x1 + y1 * y1)
        r2 = np.sqrt(x2 * x2 + y2 * y2)
        sigma = max(radius * 0.85, 1e-6)

        w1 = np.exp(-np.square(r1 / sigma))
        w2 = np.exp(-np.square(r2 / sigma))
        phi1 = np.arctan2(y1, x1)
        phi2 = np.arctan2(y2, x2)

        if variant == "CRESCENT":
            w1 = w1 * (1.0 + 0.35 * np.sin(phi1))
            w2 = w2 * (1.0 - 0.35 * np.sin(phi2))

        v1x = -np.sin(chirality * phi1)
        v1y = np.cos(chirality * phi1)
        v2x = np.sin(chirality * phi2)
        v2y = -np.cos(chirality * phi2)

        vx = w1 * v1x + w2 * v2x
        vy = w1 * v1y + w2 * v2y

        if variant == "CRESCENT":
            x_scale = max(radius * 1.4, 1e-6)
            y_scale = max(radius * 0.95, 1e-6)
            crescent_mask = np.exp(
                -np.square((x_field + 0.25 * core_separation) / x_scale)
                -np.square((y_field - 0.55 * radius) / y_scale)
            )
            sign = 1.0 if chirality >= 0 else -1.0
            vx += 0.35 * crescent_mask
            vy += 0.25 * crescent_mask * sign

        mz = np.clip((w1 - w2) * 1.3, -1.0, 1.0)

        cos_h = np.cos(helicity_rad)
        sin_h = np.sin(helicity_rad)
        mx = cos_h * vx - sin_h * vy
        my = sin_h * vx + cos_h * vy

        in_plane_scale = np.clip(1.0 - np.abs(mz), 0.2, 1.0)
        mx *= in_plane_scale
        my *= in_plane_scale

        return mx, my, mz

    @staticmethod
    def _normalize_vectors(vectors: np.ndarray) -> np.ndarray:
        norm = np.linalg.norm(vectors, axis=1, keepdims=True)
        invalid_mask = norm[:, 0] < 1e-8
        vectors[invalid_mask] = np.array([0.0, 0.0, 1.0], dtype=np.float64)
        norm[invalid_mask] = 1.0
        return vectors / norm

    @staticmethod
    def calculate_skyrmion_directions(
        positions: np.ndarray,
        spin_type: str,
        chirality: int,
        radius: float,
        helicity_deg: float,
        core_separation: float,
        anisotropy: float,
        bimeron_variant: str,
    ) -> Tuple[List[Vector], np.ndarray, np.ndarray]:
        """按类型分发计算方向向量与 Sz 值"""
        coords = np.asarray(positions, dtype=np.float64)
        modified_positions = coords.copy()
        x = coords[:, 0]
        y = coords[:, 1]
        helicity_rad = np.deg2rad(helicity_deg)

        if spin_type == "ANTI":
            mx, my, mz = SkyrmionGenerator._profile_anti(
                x, y, chirality, radius, helicity_rad, anisotropy
            )
        elif spin_type == "BIMERON":
            mx, my, mz = SkyrmionGenerator._profile_bimeron(
                x,
                y,
                chirality,
                radius,
                helicity_rad,
                core_separation,
                anisotropy,
                bimeron_variant,
            )
        else:
            mx, my, mz = SkyrmionGenerator._profile_neel_like(
                x, y, chirality, radius, helicity_rad
            )

        vectors = np.column_stack((mx, my, mz))
        vectors = SkyrmionGenerator._normalize_vectors(vectors)
        sz_values = vectors[:, 2]
        directions = [Vector((v[0], v[1], v[2])) for v in vectors]

        return directions, sz_values, modified_positions


class ObjectDuplicator:
    """对象复制和变换工具"""

    @staticmethod
    def direction_to_euler_angles(direction: Vector):
        """将方向向量转换为欧拉角（使对象局部 Z 轴对齐方向）"""
        return direction.to_track_quat("Z", "Y").to_euler()

    @staticmethod
    def duplicate_and_transform_object(
        original_obj: bpy.types.Object,
        positions: np.ndarray,
        directions: List[Vector],
        sz_values: np.ndarray,
        color_scheme: str,
        material_type: str,
    ) -> List[bpy.types.Object]:
        """复制对象并应用变换与对象颜色（共享材质/共享网格数据）"""
        duplicates = []
        shared_material = ColorMapper.create_or_get_shared_material(color_scheme, material_type)
        shared_data = None

        if original_obj.data is not None:
            shared_data = original_obj.data.copy()
            if hasattr(shared_data, "materials"):
                shared_data.materials.clear()
                shared_data.materials.append(shared_material)

        for position, direction, sz_value in zip(positions, directions, sz_values):
            new_obj = original_obj.copy()
            if shared_data is not None:
                new_obj.data = shared_data
            new_obj.animation_data_clear()

            new_obj.location = Vector((float(position[0]), float(position[1]), float(position[2])))
            new_obj.rotation_euler = ObjectDuplicator.direction_to_euler_angles(direction)
            new_obj.color = ColorMapper.sz_to_color(float(sz_value), color_scheme)

            duplicates.append(new_obj)

        return duplicates

    @staticmethod
    def link_objects_to_scene(objects: List[bpy.types.Object], scene: bpy.types.Scene):
        """将对象链接到场景"""
        for obj in objects:
            scene.collection.objects.link(obj)

    @staticmethod
    def set_parent(objects: List[bpy.types.Object], parent: bpy.types.Object):
        """设置父子关系"""
        for obj in objects:
            obj.parent = parent


def update_spin_type(self, context):
    """根据类型自动预置 helicity（可手动覆盖）"""
    if self.spin_type == "BLOCH":
        sign = -1.0 if self.chirality < 0 else 1.0
        self.helicity_deg = 90.0 * sign
    elif self.spin_type in {"NEEL", "ANTI", "BIMERON"}:
        self.helicity_deg = 0.0


class SkyrmionPanel(bpy.types.Panel):
    """Skyrmion 设置面板"""

    bl_label = "Skyrmion Generator"
    bl_idname = "OBJECT_PT_skyrmion"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Skyrmion"

    def draw(self, context):
        layout = self.layout
        props = context.scene.skyrmion_props

        header_box = layout.box()
        header_box.label(text="纹理与晶格")
        header_box.prop(props, "spin_type")
        header_box.prop(props, "lattice_type")

        common_box = layout.box()
        common_box.label(text="通用参数")
        common_box.prop(props, "width")
        common_box.prop(props, "radius")
        common_box.prop(props, "spacing")
        common_box.prop(props, "chirality")
        common_box.prop(props, "helicity_deg")
        common_box.prop(props, "is_circular")
        common_box.prop(props, "elevation")

        if props.spin_type == "BIMERON":
            bimeron_box = layout.box()
            bimeron_box.label(text="Bimeron 参数")
            bimeron_box.prop(props, "bimeron_variant")
            bimeron_box.prop(props, "core_separation")
            if props.bimeron_variant == "CRESCENT":
                bimeron_box.prop(props, "anisotropy")
        elif props.spin_type == "ANTI":
            anti_box = layout.box()
            anti_box.label(text="Anti-skyrmion 参数")
            anti_box.prop(props, "anisotropy")

        color_box = layout.box()
        color_box.label(text="颜色与材质")
        color_box.prop(props, "color_scheme")
        color_box.prop(props, "material_type")

        style_box = layout.box()
        style_box.label(text="场景风格（防遗忘）")
        style_box.prop(props, "visual_style")
        style_box.prop(props, "auto_apply_scene_style")
        style_box.prop(props, "force_camera_topdown")
        style_box.prop(props, "auto_style_color_scheme")

        layout.separator()
        layout.operator("object.generate_skyrmion")


class SkyrmionProperties(bpy.types.PropertyGroup):
    """Skyrmion 属性组"""

    lattice_items = [
        ("SQUARE", "Square", "方形晶格"),
        ("TRIANGULAR", "Triangular", "三角晶格"),
        ("HONEYCOMB", "Honeycomb", "蜂窝晶格"),
    ]

    spin_type_items = [
        ("NEEL", "Neel", "Néel skyrmion"),
        ("BLOCH", "Bloch", "Bloch skyrmion"),
        ("ANTI", "Anti-skyrmion", "Anti-skyrmion（视觉近似）"),
        ("BIMERON", "Bimeron", "Bimeron（双核 / 月牙）"),
    ]

    bimeron_variant_items = [
        ("DUAL_CORE", "Dual Core", "双核 bimeron"),
        ("CRESCENT", "Crescent", "椭圆月牙 bimeron"),
    ]

    color_scheme_items = [
        ("poster_neon", "Poster Neon", "海报风格霓虹渐变"),
        ("paper_diverging", "Paper Diverging", "白底论文风格蓝白红"),
        ("classic", "Classic", "经典红蓝色"),
        ("hot_cold", "Hot/Cold", "热冷色"),
        ("rainbow", "Rainbow", "彩虹色"),
    ]

    material_type_items = [
        ("PRINCIPLED", "Principled", "原理化 BSDF"),
        ("EMISSION", "Emission", "自发光"),
    ]
    visual_style_items = [
        ("POSTER", "Poster Dark", "海报深色风格（渐变背景 + 三点冷暖光）"),
        ("PAPER", "Paper White", "白底论文风格（干净背景 + 柔和补光）"),
    ]

    spin_type: bpy.props.EnumProperty(
        name="Spin Type",
        items=spin_type_items,
        description="选择斯格明子类型",
        default="NEEL",
        update=update_spin_type,
    )

    lattice_type: bpy.props.EnumProperty(
        name="Lattice Type",
        items=lattice_items,
        description="选择晶格类型",
        default="SQUARE",
    )

    chirality: bpy.props.IntProperty(
        name="Chirality",
        default=1,
        min=-4,
        max=4,
        description="手性（0 会自动回退到 1）",
    )

    helicity_deg: bpy.props.FloatProperty(
        name="Helicity (deg)",
        default=0.0,
        min=-180.0,
        max=180.0,
        description="helicity 角（度）",
    )

    width: bpy.props.IntProperty(
        name="Width",
        default=4,
        min=1,
        max=120,
        description="阵列宽度",
    )

    radius: bpy.props.FloatProperty(
        name="Radius",
        default=10.0,
        min=0.001,
        max=200.0,
        description="特征半径",
    )

    spacing: bpy.props.FloatProperty(
        name="Spacing",
        default=4.0,
        min=0.01,
        max=40.0,
        description="点间距",
    )

    is_circular: bpy.props.BoolProperty(
        name="Circular",
        default=False,
        description="生成圆形阵列",
    )

    elevation: bpy.props.FloatProperty(
        name="Elevation",
        default=0.0,
        min=-20.0,
        max=20.0,
        description="高程调整",
    )

    core_separation: bpy.props.FloatProperty(
        name="Core Separation",
        default=8.0,
        min=0.001,
        max=200.0,
        description="Bimeron 双核间距（默认约为 2×Spacing）",
    )

    bimeron_variant: bpy.props.EnumProperty(
        name="Bimeron Variant",
        items=bimeron_variant_items,
        description="Bimeron 形态变体",
        default="DUAL_CORE",
    )

    anisotropy: bpy.props.FloatProperty(
        name="Anisotropy",
        default=1.3,
        min=0.1,
        max=5.0,
        description="各向异性形变强度",
    )

    color_scheme: bpy.props.EnumProperty(
        name="Color Scheme",
        items=color_scheme_items,
        description="颜色映射方案（按 mz）",
        default="poster_neon",
    )

    material_type: bpy.props.EnumProperty(
        name="Material Type",
        items=material_type_items,
        description="材质类型",
        default="PRINCIPLED",
    )

    visual_style: bpy.props.EnumProperty(
        name="Visual Style",
        items=visual_style_items,
        description="固定化场景风格预设",
        default="POSTER",
    )

    auto_apply_scene_style: bpy.props.BoolProperty(
        name="Apply Lighting/Background",
        default=True,
        description="生成时自动应用背景与打光预设",
    )

    force_camera_topdown: bpy.props.BoolProperty(
        name="Camera Top-Down",
        default=True,
        description="生成时强制相机朝向中心并向下",
    )

    auto_style_color_scheme: bpy.props.BoolProperty(
        name="Lock Style Colors",
        default=True,
        description="按风格自动设置配色：Poster=poster_neon，Paper=paper_diverging",
    )


class OBJECT_OT_GenerateSkyrmion(bpy.types.Operator):
    """生成斯格明子阵列"""

    bl_idname = "object.generate_skyrmion"
    bl_label = "Generate Skyrmion"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return context.active_object is not None

    def execute(self, context):
        try:
            props = context.scene.skyrmion_props

            color_scheme = props.color_scheme
            if props.auto_style_color_scheme:
                color_scheme = "paper_diverging" if props.visual_style == "PAPER" else "poster_neon"

            if props.auto_apply_scene_style:
                SceneStyler.apply_style(
                    scene=context.scene,
                    visual_style=props.visual_style,
                    force_topdown=props.force_camera_topdown,
                )
            elif props.force_camera_topdown:
                SceneStyler._apply_camera_topdown(context.scene)

            if props.radius <= 0.0:
                self.report({"ERROR"}, "Radius 必须大于 0")
                return {"CANCELLED"}

            chirality = props.chirality
            if chirality == 0:
                chirality = 1
                self.report({"WARNING"}, "Chirality=0 已自动回退到 1")

            core_separation = props.core_separation
            if props.spin_type == "BIMERON":
                min_sep = max(0.1 * props.spacing, 1e-3)
                if core_separation < min_sep:
                    core_separation = min_sep
                    self.report({"WARNING"}, f"Core Separation 过小，已钳制到 {core_separation:.4f}")

            lattice_map = {
                "SQUARE": SquareLattice,
                "TRIANGULAR": TriangularLattice,
                "HONEYCOMB": HoneycombLattice,
            }

            lattice_class = lattice_map.get(props.lattice_type, SquareLattice)
            lattice = lattice_class()
            positions = lattice.generate_supercell(props.width, props.width, props.spacing)

            if props.is_circular:
                radius_sq = (props.width * props.spacing) ** 2
                xy_sq = np.square(positions[:, 0]) + np.square(positions[:, 1])
                positions = positions[xy_sq <= radius_sq]

            if positions.size == 0:
                self.report({"ERROR"}, "当前参数下没有可生成的位置点")
                return {"CANCELLED"}

            directions, sz_values, modified_positions = SkyrmionGenerator.calculate_skyrmion_directions(
                positions=positions,
                spin_type=props.spin_type,
                chirality=chirality,
                radius=props.radius,
                helicity_deg=props.helicity_deg,
                core_separation=core_separation,
                anisotropy=props.anisotropy,
                bimeron_variant=props.bimeron_variant,
            )

            if props.elevation != 0.0:
                modified_positions[:, 2] += sz_values * props.elevation

            original_obj = context.active_object
            duplicates = ObjectDuplicator.duplicate_and_transform_object(
                original_obj=original_obj,
                positions=modified_positions,
                directions=directions,
                sz_values=sz_values,
                color_scheme=color_scheme,
                material_type=props.material_type,
            )

            ObjectDuplicator.link_objects_to_scene(duplicates, context.scene)
            ObjectDuplicator.set_parent(duplicates, original_obj)

            bpy.ops.object.select_all(action="DESELECT")
            original_obj.select_set(True)
            context.view_layer.objects.active = original_obj

            self.report(
                {"INFO"},
                f"成功生成 {len(duplicates)} 个 {props.spin_type} 对象 | Style={props.visual_style} | Colors={color_scheme}",
            )
            return {"FINISHED"}

        except Exception as exc:
            self.report({"ERROR"}, f"生成失败: {exc}")
            return {"CANCELLED"}


def menu_func(self, context):
    self.layout.operator(OBJECT_OT_GenerateSkyrmion.bl_idname)


classes = (
    SkyrmionProperties,
    OBJECT_OT_GenerateSkyrmion,
    SkyrmionPanel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.skyrmion_props = bpy.props.PointerProperty(type=SkyrmionProperties)
    bpy.types.VIEW3D_MT_object.append(menu_func)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    del bpy.types.Scene.skyrmion_props
    bpy.types.VIEW3D_MT_object.remove(menu_func)


if __name__ == "__main__":
    register()
