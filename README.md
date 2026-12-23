# API de productos con Django REST Framework y MySQL

Este proyecto permite consultar y administrar productos mediante una API REST. Los datos se guardan en MySQL; puedes usar el servidor MySQL incluido con XAMPP.

## Conceptos básicos

- **API:** una forma de que un programa solicite o envíe datos a otro programa.
- **REST:** una manera habitual de organizar esas solicitudes usando direcciones (URLs) y verbos HTTP.
- **JSON:** formato de texto para intercambiar datos. Por ejemplo: `{"nombre": "Teclado", "precio": "25.90", "stock": 10}`.
- **Endpoint:** una dirección de la API. Por ejemplo, `http://127.0.0.1:8000/Productos/`.
- **Django REST Framework (DRF):** una extensión de Django que facilita recibir y responder solicitudes de API.

## Requisitos

- Python 3.10 o posterior.
- XAMPP con el servicio **MySQL** iniciado.
- Una base de datos vacía llamada `productos_api`.

Para crear la base de datos, abre **phpMyAdmin** desde XAMPP, selecciona **Nueva**, escribe `productos_api` y créala. No hace falta crear las tablas manualmente: Django las crea con las migraciones.

## Instalación y ejecución

Abre PowerShell en la carpeta que contiene `manage.py` y prepara el entorno:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Genera una clave una sola vez y guarda el resultado en un lugar privado:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Pega esa misma clave en `DJANGO_SECRET_KEY` cada vez que abras una nueva ventana de PowerShell. No la publiques ni la agregues a GitHub. Después define la variable y ejecuta Django:

```powershell
$env:DJANGO_SECRET_KEY = "pega-aqui-tu-clave-generada"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

En una instalación habitual de XAMPP, MySQL usa el puerto `3306`, el usuario `root` y una contraseña vacía. La aplicación usa esos valores de forma predeterminada. Si tu configuración es distinta, define estas variables antes de iniciar Django:

```powershell
$env:MYSQL_DATABASE = "productos_api"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "tu_contraseña"
$env:MYSQL_HOST = "127.0.0.1"
$env:MYSQL_PORT = "3306"
```

Las variables definidas de esta forma solo permanecen en esa ventana de PowerShell. Mantén MySQL iniciado mientras usas la aplicación.

Al ejecutar `runserver`, la pantalla de inicio de sesión está en `http://127.0.0.1:8000/`. Inicia sesión con el usuario creado con `createsuperuser`; después entrarás a la interfaz de productos en `http://127.0.0.1:8000/productos/`. Si ya iniciaste sesión, abrir la raíz te llevará directamente a esa interfaz. Puedes usar la misma cuenta en el panel administrativo de `http://127.0.0.1:8000/admin/`.

La interfaz permite agregar productos, ver el listado, editar y eliminar. También muestra la respuesta JSON de `GET /Productos/`, tal como la entrega el `ProductoSerializer`, y ofrece un enlace para abrir el endpoint directamente. Así puedes comparar los datos JSON con la tabla visual. Usa Bootstrap desde una CDN, por lo que necesitas conexión a internet para que se apliquen sus estilos.

## Productos: endpoints

La interfaz usa estos endpoints. Las rutas de la API conservan la mayúscula inicial `Productos`.

| Verbo | Dirección | Función |
|---|---|---|
| GET | `/Productos/` | Devuelve todos los productos. |
| POST | `/Productos/` | Crea un producto. El nombre debe ser único. |
| GET | `/Productos/4` | Devuelve el producto con ID `4`. |
| PUT | `/Productos/4` | Reemplaza los datos del producto con ID `4`. |
| DELETE | `/Productos/4` | Elimina el producto con ID `4`. |

El producto tiene estos campos:

- `nombre`: texto obligatorio y único.
- `precio`: número con hasta dos decimales.
- `stock`: cantidad entera igual o mayor que cero; si se omite al crear, vale `0`.
- `id`: identificador asignado automáticamente por la base de datos.

### Ejemplos de JSON

Para crear un producto, envía este cuerpo a `POST /Productos/`:

```json
{
  "nombre": "Teclado",
  "precio": "25.90",
  "stock": 10
}
```

Para actualizarlo con `PUT /Productos/4`, envía todos los campos editables:

```json
{
  "nombre": "Teclado mecánico",
  "precio": "49.99",
  "stock": 5
}
```

Las respuestas de productos son JSON. Por ejemplo, si el ID no existe, la API responde con código HTTP `404` y un cuerpo como:

```json
{
  "error": "Producto no encontrado.",
  "id": 4
}
```

Los errores de validación (por ejemplo, un nombre repetido o un precio inválido) se responden con código `400` y los detalles en JSON. La creación correcta responde `201`; las consultas, actualizaciones y eliminaciones correctas responden `200`.

## Inicio de sesión y seguridad

La página de productos y todos los endpoints de la API requieren iniciar sesión. La autenticación usa las sesiones de Django, así que las solicitudes de escritura desde la interfaz también envían la protección CSRF de Django.

Para usar la API desde una herramienta como Postman, inicia sesión y conserva la cookie de sesión; para `POST`, `PUT` y `DELETE`, envía también el token CSRF. Las solicitudes sin sesión reciben un error de autenticación.

## Prompts resumidos y acciones realizadas con IA

Estos cuatro prompts resumen las instrucciones principales del proyecto y las solicitudes posteriores de limpieza y mejora de la interfaz:

1. **Validar los datos y responder correctamente:** «Valida que el nombre del producto sea único y devuelve respuestas JSON con códigos HTTP adecuados cuando una operación funciona o falla».  
   **Acción realizada:** se agregó la validación del nombre repetido, respuestas JSON para errores y éxitos, y pruebas para el CRUD, validaciones y productos inexistentes.

2. **Conectar MySQL con XAMPP y administrar los productos:** «Configura Django para usar MySQL de XAMPP y permite mantener los productos desde el administrador».  
   **Acción realizada:** se configuró la conexión mediante variables de entorno con valores predeterminados para XAMPP, se declararon las dependencias y aplicaciones necesarias, y se registró `Producto` en el panel de administración.

3. **Facilitar el uso y mantenimiento del proyecto:** «Explica el proyecto para una persona principiante y agrega una interfaz web sencilla protegida por inicio de sesión».  
   **Acción realizada:** se documentaron los conceptos y pasos de instalación, se agregó una interfaz Bootstrap para operar el CRUD y se protegieron la interfaz y la API con sesiones de Django y CSRF. También se retiró la funcionalidad antigua de estudiantes.

## Administración

En `/admin/` puedes crear, editar, buscar y eliminar productos desde una interfaz web. El modelo también se puede cambiar desde `api_app/models.py`; después de cambiarlo, genera y aplica una migración:

```powershell
python manage.py makemigrations
python manage.py migrate
```
