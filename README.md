# Voyage

Sistema de planificación de viajes con inteligencia artificial. Proyecto Final de Ingeniería en Sistemas de Información (UTN FRRo), desarrollado por **Vyntex**.

Voyage genera itinerarios a partir del destino, las fechas, el presupuesto y las preferencias del viajero. También permite organizar viajes grupales con votaciones y gastos compartidos, y canjear promociones de comercios aliados.

## Usuarios del sistema

| Rol | Plataforma | Qué puede hacer |
|---|---|---|
| Viajero | App mobile | Generar y modificar itinerarios, viajes grupales, votaciones, gastos, cupones, notificaciones |
| Comercio aliado | Web de escritorio | Cargar promociones, cambiar su visibilidad, validar canjes, ver reportes |
| Administrador | Web de escritorio | Revisar altas de comercios, moderar, recibir consultas de soporte |

## Tecnologías

- **App:** React Native con Expo (también se ejecuta en el navegador)
- **Backend:** Python con FastAPI
- **Base de datos:** MySQL 8
- **IA:** Gemini
- **Lugares y popularidad:** OpenTripMap + Wikidata / Wikimedia
- **Traslados:** Geoapify
- **Tests:** pytest

## Estructura

```
voyage/
├── app/                  App (Expo / React Native)
│   ├── App.js
│   └── src/
│       ├── api.js
│       ├── componentes/
│       └── pantallas/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── rutas/
│   │   ├── controladores/
│   │   ├── persistencia/
│   │   ├── esquemas/
│   │   ├── dominio/
│   │   ├── servicios_externos/
│   │   └── tareas_diarias.py
│   ├── db/
│   │   ├── schema.sql
│   │   └── datos_prueba.sql
│   └── tests/
└── requirements.txt
```

## Cómo ejecutarlo

### Requisitos

- Python 3.11 o superior
- Node.js 20 o superior
- MySQL 8 (y MySQL Workbench)

### 1. Base de datos

En MySQL Workbench ejecutá, en este orden:

1. `backend/db/schema.sql`
2. `backend/db/datos_prueba.sql`

### 2. Archivo `.env`

Creá el archivo `backend/.env` con este contenido y completá los valores:

```
DB_HOST=localhost
DB_PUERTO=3306
DB_USUARIO=root
DB_CONTRASENIA=
DB_NOMBRE=voyage

SESION_CLAVE=
SESION_HORAS=24

GEMINI_API_KEY=
OPENTRIPMAP_KEY=
GEOAPIFY_KEY=

SMTP_SERVIDOR=smtp.gmail.com
SMTP_PUERTO=587
SMTP_USUARIO=
SMTP_CONTRASENIA=

APP_URL=http://localhost:8081
```

- `SESION_CLAVE` tiene que tener **al menos 32 caracteres**; si no, el backend no arranca.
- Si `SMTP_USUARIO` queda vacío, no se envían mails.
- **El `.env` nunca se sube al repositorio.**

### 3. Backend

Desde la raíz del proyecto:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cd backend
uvicorn app.main:app --reload
```

Queda en `http://localhost:8000`. La documentación de la API está en `http://localhost:8000/docs`.

### 4. App

En otra terminal:

```
cd app
npm install
npx expo start --web
```

Queda en `http://localhost:8081`. Para probar en un celular, cambiá `API_URL` en `app/src/api.js` por la IP de la computadora (ese cambio no se sube).

## Usuarios de prueba

Todos tienen la contraseña **`Prueba123`**.

| Mail | Rol | Estado |
|---|---|---|
| ana@voyage.test | Viajero | Activo (plan básico) |
| pedro@voyage.test | Viajero | Activo (Premium) |
| sofia@voyage.test | Viajero | Activo |
| victor@voyage.test | Viajero | Activo, sin preferencias |
| paula@voyage.test | Viajero | Pendiente de verificación |
| sergio@voyage.test | Viajero | Suspendido |
| elena@voyage.test | Viajero | Eliminado |
| carla@voyage.test | Comercio | Activo |
| andres@voyage.test | Administrador | Activo |

## Tests

Desde la carpeta `backend`, con el entorno virtual activado:

```
pytest
```

Los tests usan una base aparte, `voyage_test`, que se crea sola a partir de `schema.sql` cada vez que se ejecutan. No tocan la base `voyage`.

## Seguridad

- Contraseñas guardadas con bcrypt
- Sesiones con JWT y vencimiento; al cambiar la contraseña se cierran las demás sesiones
- Tokens de verificación y recuperación guardados con hash
- Bloqueo por intentos fallidos de inicio de sesión y registro de accesos
- Cabeceras de seguridad en todas las respuestas
- Validación de datos en el backend y consultas parametrizadas
- No se borran datos: se usan estados (por ejemplo, Eliminado o Anulado)

## Casos de uso implementados

| CU | Nombre |
|---|---|
| CUU01 | Generar Itinerario Inteligente |
| CUU03 | Canjear Promoción de Comercio Aliado |
| CUU04 | Registrar Preferencias de Usuario |
| CUU06 | Modificar Itinerario Manualmente |
| CUU07 | Crear Viaje Grupal |
| CUU08 | Solicitar Alta de Comercio Aliado |
| CUU09 | Iniciar Sesión |
| CUU10 | Registrar Usuario |
| CUU11 | Registrar Gasto Grupal |
| CUU12 | Saldar Deuda |
| CUU14 | Enviar Consulta a Soporte |
| CUU15 | Reportar Promoción |
| CUU17 | Revisar Alta de Comercio Aliado |
| CUU18 | Cargar Promoción |
| CUU20 | Configurar Notificaciones |
| CUU21 | Unirse a Viaje Grupal |
| CUU30 | Cambiar Visibilidad de Promoción |
| CUU33 | Recuperar Contraseña |
| CUU34 | Cambiar Contraseña |
| CUU35 | Modificar Datos Personales |
| CUU38 | Eliminar Cuenta |
| CUU39 | Proponer Actividad Grupal |

También están hechos:
- Bandeja de notificaciones con acceso directo a la pantalla correspondiente
- Mis cupones
- Anular gasto grupal
- Panel del comercio con detalle, buscador, canjes y paginado
- Tareas automáticas diarias (activar y finalizar promociones, vencer códigos)
- Vistas de comercio y administrador adaptadas a celular y tablet

## Integrantes

- María de los Ángeles Arfuso
- Delfina Mansilla
- Francesca Maurutto
