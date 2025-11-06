import sys
from pathlib import Path

import cv2
import numpy as np

# ================================
# 1. RUTAS DE TUS IMAGENES
# ================================
BASE_DIR = Path(__file__).resolve().parents[2]
IMAGES = [
    ("Imagen 1", C:\Users\jaurx\OneDrive\Escritorio\app_System_reservations-master\"imagen1.jpg"),
    ("Imagen 2", BASE_DIR / "imagen2.jpg"),
    ("Imagen 3", BASE_DIR / "imagen3.jpg"),
]


def cargar_imagen(nombre: str, ruta: Path):
    """Carga una imagen y muestra mensajes claros cuando falla."""
    if not ruta.exists():
        print(f"[WARN] La ruta {ruta} no existe para {nombre}.")
        return None

    imagen = cv2.imread(str(ruta))
    if imagen is None:
        print(f"[WARN] OpenCV no pudo leer {ruta}. Revisa permisos o formato.")
    return imagen


imagenes = {}
for nombre, ruta in IMAGES:
    imagenes[nombre] = cargar_imagen(nombre, ruta)

if any(img is None for img in imagenes.values()):
    print("[ERROR] No se pudieron cargar una o mas imagenes. Verifica las rutas.")
    sys.exit(1)

imagen1 = imagenes["Imagen 1"]
imagen2 = imagenes["Imagen 2"]
imagen3 = imagenes["Imagen 3"]

for nombre, imagen in imagenes.items():
    cv2.imshow(nombre, imagen)

# ================================
# 3. SIMULACION DE REALIDAD AUMENTADA (SUPERPOSICION ESTATICA)
# ================================
orb = cv2.ORB_create()

# Detectar puntos clave
keypoints1, descriptors1 = orb.detectAndCompute(imagen1, None)
keypoints2, descriptors2 = orb.detectAndCompute(imagen2, None)

# Emparejar
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
matches = bf.match(descriptors1, descriptors2)
matches = sorted(matches, key=lambda x: x.distance)

# Mostrar coincidencias
resultado = cv2.drawMatches(imagen1, keypoints1, imagen2, keypoints2, matches[:30], None, flags=2)
cv2.imshow("Coincidencias (Simulacion AR)", resultado)

# Superposicion simple
imagen2_resized = cv2.resize(imagen2, (imagen1.shape[1], imagen1.shape[0]))
superpuesta = cv2.addWeighted(imagen1, 0.6, imagen2_resized, 0.4, 0)
cv2.imshow("Superposicion Estatica", superpuesta)

# ================================
# 4. REALIDAD AUMENTADA EN TIEMPO REAL CON MARCADOR ARUCO
# ================================
print("\n[INFO] Iniciando camara... apunta al marcador ArUco (ID 0). Presiona ESC para salir.\n")

# Cargar la imagen que se superpondra sobre el marcador (usamos imagen2)
overlay = imagen2

# Iniciar la camara
cap = cv2.VideoCapture(0)

# Cargar el diccionario de marcadores ArUco
aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
parameters = cv2.aruco.DetectorParameters()
detector = cv2.aruco.ArucoDetector(aruco_dict, parameters)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Detectar marcadores
    corners, ids, rejected = detector.detectMarkers(frame)

    if ids is not None:
        for corner in corners:
            pts_dst = np.array(corner[0], dtype="float32")

            h, w, _ = overlay.shape
            pts_src = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype="float32")

            M, _ = cv2.findHomography(pts_src, pts_dst)

            warped = cv2.warpPerspective(overlay, M, (frame.shape[1], frame.shape[0]))

            mask = np.zeros((frame.shape[0], frame.shape[1]), dtype=np.uint8)
            cv2.fillConvexPoly(mask, np.int32(pts_dst), 255)

            mask_inv = cv2.bitwise_not(mask)
            frame_bg = cv2.bitwise_and(frame, frame, mask=mask_inv)
            overlay_fg = cv2.bitwise_and(warped, warped, mask=mask)

            frame = cv2.add(frame_bg, overlay_fg)

    cv2.imshow("Realidad Aumentada con ArUco", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()
