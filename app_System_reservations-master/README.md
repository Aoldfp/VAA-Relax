# Exportar Frames de Figma (Python)

Este proyecto incluye un script (`figma_export.py`) que exporta frames/nodos de un archivo de Figma por **nombre** o **ID** y guarda las imágenes localmente.

## Requisitos

- Python 3.8+
- Un token personal de Figma (Personal Access Token)
- La clave del archivo (File Key) de Figma

## 1) Obtener tu token de Figma

1. Ve a https://www.figma.com y abre tu cuenta.
2. Perfil (icono arriba derecha) → Settings → sección "Personal access tokens".
3. Crea un token y cópialo.

Guárdalo como variable de entorno o en un archivo `.env`.

## 2) Configurar el token

Opción A — PowerShell (temporal para la sesión):

```powershell
$env:FIGMA_TOKEN = "TU_TOKEN_AQUI"
```

Opción B — Archivo `.env` en la raíz del proyecto:

1. Copia `.env.example` a `.env`.
2. Rellena `FIGMA_TOKEN=...` con tu token.

## 3) Obtener el File Key

Abre tu archivo en Figma y mira la URL. Ejemplo:

```
https://www.figma.com/file/ABCD1234EFGH5678/Nombre-del-proyecto
```

El `File Key` es `ABCD1234EFGH5678` (lo que aparece después de `/file/` y antes del siguiente `/`).

## 4) Ejecutar el exportador

Desde la terminal en la carpeta del proyecto:

Por nombres (ejemplo):

```powershell
python figma_export.py --file-key ABCD1234EFGH5678 --names "Home,Login" --format png --scale 2
```

Por IDs (si ya conoces los IDs):

```powershell
python figma_export.py --file-key ABCD1234EFGH5678 --ids "1:2,15:34" --format svg
```

Notas:

- Formatos: `png`, `jpg`, `svg`, `pdf`.
- `--scale` solo aplica a `png`/`jpg` (raster). Valor típico: 1–4.
- Carpeta de salida por defecto: `./exports` (personaliza con `--out`).
- Si prefieres: `py -3 figma_export.py ...` en Windows.

## 5) Ver resultados

Las imágenes se guardarán en la carpeta `exports`. El nombre de cada archivo incluye el nombre del nodo (si se exportó por nombre) y el ID.

## UI en Python (Flet)

Se incluye una app base en `app/` con rutas y pantallas (Login, SignUp, Home) para que programes la lógica.

Instalar dependencias:

```powershell
pip install -r requirements.txt
```

Ejecutar la app:

```powershell
python -m app.main
```

Notas:

- La app usa imágenes exportadas desde Figma (carpeta `exports`) como fondo/previews.
- Edita las pantallas en `app/pages/*.py` y agrega nuevas rutas en `app/router.py`.

## Base de datos (SQLite sin dependencias)

Se incluye `app/db.py` con un wrapper SQLite (archivo en `data/app.db`).

Inicializar tablas:

```powershell
python -m app.db
```

Uso básico en código:

```python
from app.db import db

db.init_schema()
user_id = db.create_user("user@mail.com", "secret", name="Alexis")
user = db.verify_user("user@mail.com", "secret")
db.create_reservation(user_id, "Reserva demo", "2025-10-22 10:00")
reservas = db.list_reservations(user_id)
```

Variable opcional `APP_DB_PATH` para cambiar la ruta del .db.

## Conexión a MySQL (phpMyAdmin)

phpMyAdmin es solo la interfaz; necesitas los datos del servidor MySQL:

- Host (`DB_HOST`), puerto (`DB_PORT` normalmente 3306)
- Base (`DB_NAME`)
- Usuario (`DB_USER`) y contraseña (`DB_PASSWORD`)

1) Configura `.env` con tus valores (ver `.env.example`).
2) Instala dependencias: `pip install -r requirements.txt` (incluye PyMySQL)
3) Prueba conexión:

```powershell
python -m app.mysql_db
```

Uso en código:

```python
from app.mysql_db import mysql

user = mysql.get_user_by_email("user@mail.com")
reservas = mysql.list_reservations(user_id=1)
mysql.create_reservation(1, "Reserva playa", "2025-10-22 10:00", "2025-10-22 12:00")
```

Notas:

- Si tu hosting solo permite acceso vía phpMyAdmin, quizá no acepte conexiones remotas. Necesitarás:
  - Habilitar “Remote MySQL” (lista blanca de tu IP) o
  - Crear un túnel SSH/VPN hacia el servidor.
- Asegúrate de que tu usuario tenga privilegios de `SELECT/INSERT/UPDATE/DELETE` en `DB_NAME`.

## Errores comunes

- `Missing FIGMA token`: no se detectó `FIGMA_TOKEN` ni `--token`.
- `No nodes found matching given names`: los nombres no coinciden exactamente con ningún frame/nodo.
- Sin URL para un nodo: algunos tipos de nodos no son renderizables en cierto formato.

## Ayuda rápida

Ver opciones disponibles:

```powershell
python figma_export.py -h
```

## Esquema de usuarios para Login/SignUp

El código está mapeado a una tabla `usuario` con columnas:

- `ID_Usuario` (INT, PK)
- `Correo` (VARCHAR)
- `Nombre` (VARCHAR)
- `Tipo_usuario` (VARCHAR)
- `Contraseña` (VARCHAR) — si tu base usa `Contrasena` sin tilde también funciona.

Login valida `Correo + Contraseña` usando `mysql.verify_usuario()`.
Registro inserta con `mysql.create_usuario()` (rol `cliente`).
Si después usas contraseñas con hash, ajusta `verify_usuario` en `app/mysql_db.py`.
