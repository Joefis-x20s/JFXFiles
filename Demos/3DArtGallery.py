from jfxwebsocket import *
import time, math


# -------------------- CONFIG --------------------
SCENE_RENDER = "Render"
FACES = ["Face1","Face2","Face3","Face4","Face5","Face6"]

# Gallery layout: faces on an arc around the origin, all facing inward
GALLERY_RADIUS = 300.0       # distance from center to each face center
GALLERY_SPREAD_DEG = 120.0   # how wide the arc is (centered on Z+)
FACE_ASPECT = 16/9          # width / height
FACE_WIDTH  = 180.0         # pick any base size you like
FACE_HEIGHT = FACE_WIDTH / FACE_ASPECT
FACE_Y_OFFSETS = [0, 150, 0, 150, 0, 150]  # per-face vertical offset if you want staggering

# Canvas aspect (used only for projection math)
CANVAS_ASPECT = 16/9         # 1920x1080
NEAR_PLANE = 0.1
FAR_PLANE  = 5000.0

# Layering: set True if you want nearer pieces on top (higher source index)
NEAR_ON_TOP = True

# Backside overlay control
BACK_OVERLAY_NAME = "Back"   # source inside each Face scene
# With TL->TR->BR->BL ordering and y-up, back faces have positive area:
BACK_IF_AREA_POSITIVE = True

# Hysteresis around edge-on to stop flicker
WIND_EPS_ON  = 0.03   # need >= 3% of bbox area to toggle ON
WIND_EPS_OFF = 0.015  # drop below 1.5% to toggle OFF


# ------------------------------------------------

obsport = 4455
obsconnect(obsport)

filteron("CameraRender", "Art reset")

def deg2rad(a): return a * math.pi / 180.0

def matmul3(a, b):
    """3x3 * 3x3"""
    return (
        (a[0][0]*b[0][0] + a[0][1]*b[1][0] + a[0][2]*b[2][0],
         a[0][0]*b[0][1] + a[0][1]*b[1][1] + a[0][2]*b[2][1],
         a[0][0]*b[0][2] + a[0][1]*b[1][2] + a[0][2]*b[2][2]),
        (a[1][0]*b[0][0] + a[1][1]*b[1][0] + a[1][2]*b[2][0],
         a[1][0]*b[0][1] + a[1][1]*b[1][1] + a[1][2]*b[2][1],
         a[1][0]*b[0][2] + a[1][1]*b[1][2] + a[1][2]*b[2][2]),
        (a[2][0]*b[0][0] + a[2][1]*b[1][0] + a[2][2]*b[2][0],
         a[2][0]*b[0][1] + a[2][1]*b[1][1] + a[2][2]*b[2][1],
         a[2][0]*b[0][2] + a[2][1]*b[1][2] + a[2][2]*b[2][2]),
    )

def matT(m):
    return ((m[0][0], m[1][0], m[2][0]),
            (m[0][1], m[1][1], m[2][1]),
            (m[0][2], m[1][2], m[2][2]))

def vdot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def vadd(a,b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def vsub(a,b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def vscale(a,s): return (a[0]*s, a[1]*s, a[2]*s)
def vlen(a): return math.sqrt(vdot(a,a))
def vnorm(a):
    l = vlen(a)
    return (a[0]/l, a[1]/l, a[2]/l) if l > 1e-8 else (0.0,0.0,0.0)
def vcross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def rot_matrix_xyz(rx_deg, ry_deg, rz_deg):
    rx, ry, rz = deg2rad(rx_deg), deg2rad(ry_deg), deg2rad(rz_deg)
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = ((1,0,0),(0,cx,-sx),(0,sx,cx))
    Ry = ((cy,0,sy),(0,1,0),(-sy,0,cy))
    Rz = ((cz,-sz,0),(sz,cz,0),(0,0,1))
    # Z * Y * X (roll, yaw, pitch)
    return matmul3(matmul3(Rz, Ry), Rx)

def signed_area_2d(poly4):
    # poly4 = [ (x,y), ... ] in TL, TR, BR, BL order
    area = 0.0
    for i in range(4):
        x1, y1 = poly4[i]
        x2, y2 = poly4[(i+1) % 4]
        area += x1*y2 - x2*y1
    return 0.5 * area

def bbox_area(poly4):
    xs = [p[0] for p in poly4]; ys = [p[1] for p in poly4]
    w = max(xs) - min(xs); h = max(ys) - min(ys)
    return max(w*h, 1e-6)  # avoid div-by-zero

# Persistent per-face back-state to apply hysteresis
_back_state = {f: False for f in FACES}


def world_to_camera(p, cam_pos, Rcam):
    # Camera view transform: p_cam = R^T * (p - cam_pos)
    return (
        Rcam[0][0]*(p[0]-cam_pos[0]) + Rcam[1][0]*(p[1]-cam_pos[1]) + Rcam[2][0]*(p[2]-cam_pos[2]),
        Rcam[0][1]*(p[0]-cam_pos[0]) + Rcam[1][1]*(p[1]-cam_pos[1]) + Rcam[2][1]*(p[2]-cam_pos[2]),
        Rcam[0][2]*(p[0]-cam_pos[0]) + Rcam[1][2]*(p[1]-cam_pos[1]) + Rcam[2][2]*(p[2]-cam_pos[2]),
    )

def project_perspective(p_cam, fov_deg, aspect, scale_x=100.0, scale_y=100.0):
    # Camera looks along -Z; points in front have z_cam < 0
    x, y, z = p_cam
    if z >= -NEAR_PLANE:  # behind or too close
        return None
    f = 1.0 / math.tan(deg2rad(fov_deg) * 0.5)  # focal length
    x_ndc = (x / -z) * (f / aspect)
    y_ndc = (y / -z) * f
    # Map to your filter space (you used *100 before; reuse camera scale_x/y if provided)
    return (x_ndc * scale_x, y_ndc * scale_y)

def make_gallery_layout():
    """Return per-face (center, u, v, n) in world space for the arc layout."""
    items = {}
    if len(FACES) == 1:
        angles = [0.0]
    else:
        # even spacing across [-spread/2, +spread/2]
        step = GALLERY_SPREAD_DEG / (len(FACES)-1)
        angles = [(-GALLERY_SPREAD_DEG/2.0) + i*step for i in range(len(FACES))]
    up = (0.0, 1.0, 0.0)

    for i, face in enumerate(FACES):
        theta = deg2rad(angles[i])
        cx = GALLERY_RADIUS * math.sin(theta)
        cz = GALLERY_RADIUS * math.cos(theta)
        cy = FACE_Y_OFFSETS[i] if i < len(FACE_Y_OFFSETS) else 0.0
        center = (cx, cy, cz)

        # Inward-facing normal (pointing toward origin)
        n = vnorm(vscale(center, -1.0))

        # Build a right-handed basis (u: right, v: up)
        u = vnorm(vcross(up, n))
        # If n is parallel to up, pick a fallback u
        if vlen(u) < 1e-6:
            u = (1.0, 0.0, 0.0)
        v = vnorm(vcross(n, u))

        # Corners in world space (Top-Left, Top-Right, Bottom-Left, Bottom-Right)
        half_w, half_h = FACE_WIDTH * 0.5, FACE_HEIGHT * 0.5
        tl = vadd(center, vadd(vscale(u, -half_w), vscale(v, +half_h)))
        tr = vadd(center, vadd(vscale(u, +half_w), vscale(v, +half_h)))
        bl = vadd(center, vadd(vscale(u, -half_w), vscale(v, -half_h)))
        br = vadd(center, vadd(vscale(u, +half_w), vscale(v, -half_h)))

        items[face] = {
            "center": center,
            "normal": n,
            "corners_world": (tl, tr, bl, br),
        }
    return items

gallery = make_gallery_layout()

def update_gallery(camera_data):
    fov   = camera_data.get('fov', 45.0)
    pos   = (camera_data.get('pos_x',0.0), camera_data.get('pos_y',0.0), camera_data.get('pos_z',400.0))
    rot_x = camera_data.get('rot_x', 0.0)
    rot_y = camera_data.get('rot_y', 0.0)
    rot_z = camera_data.get('rot_z', 0.0)
    scale_x = camera_data.get('scale_x', 100.0)
    scale_y = camera_data.get('scale_y', 100.0)

    R_cam  = rot_matrix_xyz(rot_x, rot_y, rot_z)
    R_view = matT(R_cam)

    face_depths = {}
    visible_faces = []

    for face, geo in gallery.items():
        tl_w, tr_w, bl_w, br_w = geo["corners_world"]

        tl_c = world_to_camera(tl_w, pos, R_view)
        tr_c = world_to_camera(tr_w, pos, R_view)
        bl_c = world_to_camera(bl_w, pos, R_view)
        br_c = world_to_camera(br_w, pos, R_view)

        # Project — you said culling is disabled; we still guard near-plane
        tl_p = project_perspective(tl_c, fov, CANVAS_ASPECT, scale_x, scale_y)
        tr_p = project_perspective(tr_c, fov, CANVAS_ASPECT, scale_x, scale_y)
        bl_p = project_perspective(bl_c, fov, CANVAS_ASPECT, scale_x, scale_y)
        br_p = project_perspective(br_c, fov, CANVAS_ASPECT, scale_x, scale_y)

        if None in (tl_p, tr_p, bl_p, br_p):
            setvis(SCENE_RENDER, face, False)
            try: setvis(face, BACK_OVERLAY_NAME, False)
            except: pass
            continue

        # ----- Screen-based “is_back” using winding -----
        # Use TL, TR, BR, BL for polygon; front => negative area, back => positive
        poly2d = [tl_p, tr_p, br_p, bl_p]
        A = signed_area_2d(poly2d)
        normA = A / bbox_area(poly2d)  # scale-invariant measure

        want_back = (normA > 0.0) if BACK_IF_AREA_POSITIVE else (normA < 0.0)

        # Hysteresis: only change state when area magnitude is strong enough
        prev = _back_state.get(face, False)
        if prev:
            # currently showing back; keep it until strength drops below OFF
            is_back = want_back and (abs(normA) >= WIND_EPS_OFF)
        else:
            # currently front; require stronger signal to flip ON
            is_back = want_back and (abs(normA) >= WIND_EPS_ON)

        _back_state[face] = is_back

        is_back = not is_back

        # Toggle the overlay in the Face scene
        try:
            setvis(face, BACK_OVERLAY_NAME, is_back)
        except Exception:
            pass
        # -----------------------------------------------

        # Update corner pin in Render
        face_coords = {
            'Top_Left_X':     br_p[0], 'Top_Left_Y':     br_p[1],
            'Top_Right_X':    bl_p[0], 'Top_Right_Y':    bl_p[1],
            'Bottom_Left_X':  tr_p[0], 'Bottom_Left_Y':  tr_p[1],
            'Bottom_Right_X': tl_p[0], 'Bottom_Right_Y': tl_p[1],
        }
        setfd(face, "cornerpin", face_coords)
        setvis(SCENE_RENDER, face, True)

        # Depth sort
        avg_z = (tl_c[2] + tr_c[2] + bl_c[2] + br_c[2]) * 0.25
        depth = -avg_z
        face_depths[face] = depth
        visible_faces.append(face)

    # Source ordering by depth
    if visible_faces:
        ordered = sorted(visible_faces, key=lambda f: face_depths[f], reverse=NEAR_ON_TOP)
        for i, f in enumerate(ordered):
            setsourceindex(SCENE_RENDER, f, i)
        hidden = [f for f in FACES if f not in ordered]
        base = len(ordered)
        for j, f in enumerate(hidden):
            setsourceindex(SCENE_RENDER, f, base + j)



# -------- Main Loop --------
while True:
    cam = getfd("CameraRender", "CameraSettings")
    # Example camera for "3 sides" look (you can set these live in your filter UI)
    # {'fov': 42.52, 'pos_x': 0.0, 'pos_y': 0.0, 'pos_z': 400.0, 'rot_x': -43.32, 'rot_y': 39.66, 'rot_z': 0.0, 'scale_x': 100.0, 'scale_y': 100.0}
    update_gallery(cam)
    time.sleep(1/60.0)
