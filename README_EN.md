# Skyrmion Blender Add-on User Guide (Detailed)

This guide documents the plugin file:
`/Users/bowen/Desktop/blender/add-sky.py`

Purpose: generate multiple skyrmion spin textures in Blender (Néel / Bloch / Anti-skyrmion / Bimeron), with reproducible visual presets (Poster Dark / Paper White).

---

## 1) Feature Overview

- Multi-texture generation:
  - Néel skyrmion
  - Bloch skyrmion
  - Anti-skyrmion (visual approximation)
  - Bimeron (Dual Core / Crescent)
- Lattice types: `Square`, `Triangular`, `Honeycomb`
- Per-instance coloring mapped from `m_z`
- Optional height modulation (`Elevation`)
- Built-in scene styling presets (anti-forget):
  - `Poster Dark`
  - `Paper White`
- Optional forced top-down camera centered on the texture

---

## 2) Installation

1. Open Blender
2. Go to `Edit > Preferences > Add-ons`
3. Click `Install...`
4. Select `add-sky.py`
5. Enable the add-on (`Skyrmion with Colors`)

Open the panel:
- In `3D Viewport`, press `N`
- Open the `Skyrmion` tab
- Use `Skyrmion Generator`

---

## 3) Quick Start (Recommended)

1. Create a base object (cone/arrow/cylinder), and keep it as the **active object**
2. Set:
   - `Spin Type = NEEL`
   - `Lattice Type = SQUARE`
   - `Width = 6`
   - `Radius = 8.0`
   - `Spacing = 1.0`
3. Click `Generate Skyrmion`

Result:
- Instances are duplicated from the active object
- Each instance is rotated by local spin direction
- Color is assigned from `m_z`
- Instances are parented to the source object

---

## 4) Parameters

### 4.1 Texture & Lattice

- `Spin Type`
  - `NEEL`: radial winding
  - `BLOCH`: tangential-like winding (about 90° vs Néel)
  - `ANTI`: anisotropic counter-winding approximation
  - `BIMERON`: two-core structure
- `Lattice Type`: `SQUARE` / `TRIANGULAR` / `HONEYCOMB`

### 4.2 Common Controls

- `Width`: array span (larger = more objects)
- `Radius`: texture characteristic radius (**must be > 0**)
- `Spacing`: site spacing
- `Chirality`: handedness (`0` auto-falls back to `1`)
- `Helicity (deg)`: helicity angle in `[-180, 180]`
- `Circular`: crop to circular area
- `Elevation`: add Z-offset by `m_z`

### 4.3 Type-specific Controls

- `Bimeron Variant`: `DUAL_CORE` / `CRESCENT`
- `Core Separation`: two-core distance (auto-clamped if too small)
- `Anisotropy`: anisotropic deformation strength

### 4.4 Color & Material

- `Color Scheme`:
  - `poster_neon` (cyan-magenta-amber)
  - `paper_diverging` (blue-white-red)
  - `classic`, `hot_cold`, `rainbow`
- `Material Type`: `PRINCIPLED` / `EMISSION`

Notes:
- Per-instance color is written to `obj.color`
- Shared material reads color via `Object Info -> Color`

### 4.5 Scene Style (Anti-forget)

- `Visual Style`
  - `Poster Dark`: dark gradient + 3-point cool/warm lights + dark substrate
  - `Paper White`: clean white background + soft fill lights + light substrate
- `Apply Lighting/Background`
  - Rebuild world background and lights automatically on generation
- `Camera Top-Down`
  - Force camera to centered top-down view
- `Lock Style Colors`
  - Auto color mapping by style:
    - Poster -> `poster_neon`
    - Paper -> `paper_diverging`

---

## 5) Recommended Presets

### Poster-style

- `Visual Style = Poster Dark`
- `Apply Lighting/Background = On`
- `Camera Top-Down = On`
- `Lock Style Colors = On`
- `Spin Type = BIMERON`
- `Width = 10~16`, `Radius = 6~10`, `Spacing = 0.8~1.4`

### Paper-style

- `Visual Style = Paper White`
- `Apply Lighting/Background = On`
- `Camera Top-Down = On`
- `Lock Style Colors = On`
- `Spin Type = NEEL` or `BLOCH`
- `Circular = On`

### Fair comparison across 4 types

Keep these constant and only change `Spin Type`:
- `Lattice Type`, `Width`, `Radius`, `Spacing`, `Chirality`, `Visual Style`

---

## 6) FAQ

**Q: Generate does nothing?**
- Ensure an active object exists.
- Ensure `Radius > 0`.
- Check Blender status bar for errors.

**Q: Scene becomes heavy/slow?**
- Lower `Width`.
- Increase `Spacing`.
- Tune small first, then scale up.

**Q: Why did my world lighting/background change?**
- `Apply Lighting/Background` is enabled.
- Disable it if you want to keep your custom scene.

**Q: Why color scheme changed automatically?**
- `Lock Style Colors` is enabled.
- Disable it to manually control `Color Scheme`.

**Q: Why camera is always top-down?**
- `Camera Top-Down` is enabled.
- Disable it to keep your own camera framing.

---

## 7) Version

Current customized plugin version in script header:
- `(1, 4, 0)`

