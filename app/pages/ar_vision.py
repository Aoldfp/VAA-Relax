import cv2
import numpy as np

# Cargar la imagen que quieres mostrar encima del marcador
overlay = cv2.imread(r"C:\Users\jaurx\OneDrive\Escritorio\app_System_reservations-master\imagen2.jpg")

if overlay is None:
    print("❌ No se encontró la imagen de superposición.")
    exit()

# Iniciar la cámara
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
            # Obtener las esquinas del marcador
            pts_dst = np.array(corner[0], dtype="float32")

            # Redimensionar la imagen overlay al tamaño del marcador
            h, w, _ = overlay.shape
            pts_src = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype="float32")

            # Calcular la transformación perspectiva
            M, _ = cv2.findHomography(pts_src, pts_dst)

            # Transformar la imagen overlay
            warped = cv2.warpPerspective(overlay, M, (frame.shape[1], frame.shape[0]))

            # Crear máscara para fusionar
            mask = np.zeros((frame.shape[0], frame.shape[1]), dtype=np.uint8)
            cv2.fillConvexPoly(mask, np.int32(pts_dst), 255)

            mask_inv = cv2.bitwise_not(mask)
            frame_bg = cv2.bitwise_and(frame, frame, mask=mask_inv)
            overlay_fg = cv2.bitwise_and(warped, warped, mask=mask)

            frame = cv2.add(frame_bg, overlay_fg)

    cv2.imshow("Realidad Aumentada con ArUco", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC para salir
        break

cap.release()
cv2.destroyAllWindows()
