from jfxwebsocket import *
import time
import math

obsport = 4455
obsconnect(obsport)

# 6 Face scenes needed (Face1, Face2, Face3, Face4, Face5, Face6)
# Add cornerpin shader to each face scene
# Perspective Camera on CameraRender source
# Make a Render scene with all 6 faces added as sources


# Retrieve filter data for each face
faces = ["Face1", "Face2", "Face3", "Face4", "Face5", "Face6"]
face_data = {face: getfd(face, "cornerpin") for face in faces}

# Retrieve camera settings
camera = getfd("CameraRender", "CameraSettings")

setvis("Face1", "Back", False)
setvis("Face2", "Back", False)
setvis("Face3", "Back", False)
setvis("Face4", "Back", False)
setvis("Face5", "Back", False)
setvis("Face6", "Back", False)

filteron("CameraRender", "Cube reset")

def update_cube(camera_data):
    fov = camera_data['fov']
    rot_x = camera_data['rot_x']
    rot_y = camera_data['rot_y']
    rot_z = camera_data['rot_z']
    pos_x = camera_data['pos_x']
    pos_y = camera_data['pos_y']
    pos_z = camera_data['pos_z']

    # Convert angles from degrees to radians
    rot_x_rad = math.radians(rot_x)
    rot_y_rad = math.radians(rot_y)
    rot_z_rad = math.radians(rot_z)

    # Cube size (assuming a unit cube centered at the origin)
    size = 50

    # Helper function to apply rotation and translation
    def transform(x, y, z):
        # Rotation around Z axis
        xz = x * math.cos(rot_z_rad) - y * math.sin(rot_z_rad)
        yz = x * math.sin(rot_z_rad) + y * math.cos(rot_z_rad)
        # Rotation around X axis
        xy = yz * math.cos(rot_x_rad) - z * math.sin(rot_x_rad)
        zy = yz * math.sin(rot_x_rad) + z * math.cos(rot_x_rad)
        # Rotation around Y axis
        yx = xz * math.cos(rot_y_rad) + zy * math.sin(rot_y_rad)
        zx = -xz * math.sin(rot_y_rad) + zy * math.cos(rot_y_rad)
        return yx + pos_x, xy + pos_y, zx + pos_z

    # Perspective projection
    def perspective_projection(x, y, z, fov, aspect_ratio=1.0, near=0.1, far=1000.0):
        scale = math.tan(math.radians(fov) / 2)
        x_proj = x / (scale * aspect_ratio * z)
        y_proj = y / (scale * z)
        return x_proj * 100, y_proj * 100  # Scale for better visibility

    # Define the corners of each face of the cube
    corners = {
        "Face1": [(-size, -size, size), (size, -size, size), (-size, size, size), (size, size, size)],  # Front
        "Face2": [(size, -size, size), (size, -size, -size), (size, size, size), (size, size, -size)],  # Right
        "Face3": [(-size, -size, -size), (size, -size, -size), (-size, size, -size), (size, size, -size)],  # Back
        "Face4": [(-size, -size, size), (-size, -size, -size), (-size, size, size), (-size, size, -size)],  # Left
        "Face5": [(-size, -size, -size), (size, -size, -size), (-size, -size, size), (size, -size, size)],  # Bottom
        "Face6": [(-size, size, -size), (size, size, -size), (-size, size, size), (size, size, size)]   # Top
    }

    # Calculate transformed and projected coordinates for each face
    transformed_corners = {face: [transform(*corner) for corner in corners[face]] for face in faces}
    projected_corners = {face: [perspective_projection(*corner, fov) for corner in transformed_corners[face]] for face in faces}

    # Update the corner pin filter settings for each face
    for face, coords in projected_corners.items():
        top_left, top_right, bottom_left, bottom_right = coords
        face_coords = {
            'Top_Left_X': top_left[0], 'Top_Left_Y': top_left[1],
            'Top_Right_X': top_right[0], 'Top_Right_Y': top_right[1],
            'Bottom_Left_X': bottom_left[0], 'Bottom_Left_Y': bottom_left[1],
            'Bottom_Right_X': bottom_right[0], 'Bottom_Right_Y': bottom_right[1]
        }
        setfd(face, "cornerpin", face_coords)

    # Determine the rendering order based on the camera's position and rotation
    face_order = sorted(faces, key=lambda f: sum(coord[2] for coord in transformed_corners[f]), reverse=True)

    # Set the rendering order using setsourceindex
    for i, face in enumerate(face_order):
        setsourceindex("Render", face, i)

# Main loop
while True:
    camera_data = getfd("CameraRender", "CameraSettings")
    update_cube(camera_data)
    time.sleep(0.016667)  # Adjust the delay as needed
