-- =====================================================================
-- Voyage - Script de creación de la base de datos (MySQL 8)
-- Basado en el DER actualizado (nov-2026):
--   - sin rating_google ni cantidad_resenias (se sacó Google Maps)
--   - con la tabla TIEMPOS_TRASLADO (caché de traslados, falta agregarla al DER)
-- Las entidades débiles (doble recuadro en el DER) tienen como clave la del
-- "dueño" + su clave parcial. Los tipos de datos no están en el DER y se
-- eligieron acá.
--
-- Cómo ejecutarlo: MySQL Workbench > File > Open SQL Script > este archivo >
-- ejecutar todo con el rayo (Execute).
-- =====================================================================

-- Para borrar todo y volver a crearlo desde cero, descomentá esta línea:
-- DROP DATABASE IF EXISTS voyage;

CREATE DATABASE IF NOT EXISTS voyage DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE voyage;


-- =====================================================================
-- USUARIOS Y PREFERENCIAS
-- =====================================================================

CREATE TABLE IF NOT EXISTS USUARIOS (
    id_usuario                 INT AUTO_INCREMENT PRIMARY KEY,
    nombre_completo            VARCHAR(100) NOT NULL,
    dni                        VARCHAR(15),
    contrasenia                VARCHAR(255) NOT NULL,
    edad                       INT,
    sexo                       VARCHAR(20),
    mail                       VARCHAR(100) NOT NULL UNIQUE,
    telefono                   VARCHAR(30),
    direccion                  VARCHAR(150),
    token_verificacion         VARCHAR(100),
    vencimiento_token          DATETIME,
    telefono_emergencia        VARCHAR(30),
    foto_perfil                VARCHAR(255),
    estado_usuario             VARCHAR(30) NOT NULL DEFAULT 'Pendiente de verificación',
    rol                        VARCHAR(20) NOT NULL,
    fecha_aceptacion_terminos  DATETIME,
    sesiones_desde             DATETIME,
    CHECK (estado_usuario IN ('Pendiente de verificación', 'Activo', 'Suspendido', 'Eliminado')),
    CHECK (rol IN ('Viajero', 'Comercio', 'Administrador'))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS CATEGORIAS (
    id_categoria        INT AUTO_INCREMENT PRIMARY KEY,
    nombre_categoria    VARCHAR(50) NOT NULL UNIQUE,
    activa              VARCHAR(2) NOT NULL DEFAULT 'Sí',
    CHECK (activa IN ('Sí', 'No'))
) ENGINE=InnoDB;

-- Entidad débil de USUARIOS (relación PREFERENCIA_USUARIO, con el atributo "valor").
-- PREF_CAT: id_categoria solo se completa en las preferencias de tipo "Categoría de interés".
CREATE TABLE IF NOT EXISTS PREFERENCIAS_USUARIO (
    id_usuario          INT NOT NULL,
    id_preferencia      INT NOT NULL,              -- clave parcial
    preferencia         VARCHAR(50) NOT NULL,
    tipo_preferencia    VARCHAR(30) NOT NULL,
    valor               VARCHAR(30),               -- nivel de importancia o valor elegido
    id_categoria        INT,
    PRIMARY KEY (id_usuario, id_preferencia),
    CHECK (tipo_preferencia IN ('Categoría de interés', 'Presupuesto', 'Ritmo de viaje')),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_categoria) REFERENCES CATEGORIAS (id_categoria)
) ENGINE=InnoDB;


-- =====================================================================
-- CIUDADES Y PUNTOS DE INTERÉS
-- =====================================================================

CREATE TABLE IF NOT EXISTS CIUDADES (
    id_ciudad                  INT AUTO_INCREMENT PRIMARY KEY,
    nombre_ciudad              VARCHAR(100) NOT NULL,
    pais                       VARCHAR(60) NOT NULL,
    latitud_centro             DECIMAL(10,7) NOT NULL,
    longitud_centro            DECIMAL(10,7) NOT NULL,
    timezone                   VARCHAR(50) NOT NULL,
    fecha_actualizacion_pois   DATETIME                -- RN7: cuándo se trajeron los lugares
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS PUNTO_DE_INTERES (
    id_poi                INT AUTO_INCREMENT PRIMARY KEY,
    nombre                VARCHAR(200) NOT NULL,
    descripcion           TEXT,
    latitud               DECIMAL(10,7) NOT NULL,
    longitud              DECIMAL(10,7) NOT NULL,
    direccion_fisica      VARCHAR(200),
    precio_estimado       DECIMAL(10,2),
    popularidad_score     DECIMAL(12,2),              -- visitas en Wikipedia del último año
    tiempo_prom_estimado  INT,                        -- en minutos
    id_externo            VARCHAR(50),                -- id del lugar en OpenTripMap
    id_ciudad             INT NOT NULL,               -- POI_CIUDAD
    id_categoria          INT NOT NULL,               -- POI_CAT
    UNIQUE (id_ciudad, id_externo),
    FOREIGN KEY (id_ciudad) REFERENCES CIUDADES (id_ciudad),
    FOREIGN KEY (id_categoria) REFERENCES CATEGORIAS (id_categoria)
) ENGINE=InnoDB;

-- Entidad débil de PUNTO_DE_INTERES (POI_HORARIO)
CREATE TABLE IF NOT EXISTS HORARIO_POI (
    id_poi          INT NOT NULL,
    dia             VARCHAR(10) NOT NULL,             -- clave parcial
    hora_inicio     TIME NOT NULL,
    hora_fin        TIME NOT NULL,
    PRIMARY KEY (id_poi, dia),
    CHECK (dia IN ('Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo')),
    FOREIGN KEY (id_poi) REFERENCES PUNTO_DE_INTERES (id_poi)
) ENGINE=InnoDB;

-- NUEVA (falta agregarla al DER): caché de tiempos de traslado entre lugares.
-- La usa el CUU01: se reutiliza durante 7 días (RN7) y, si falla la API de
-- mapas, el flujo alternativo 2.a toma los tiempos de acá.
CREATE TABLE IF NOT EXISTS TIEMPOS_TRASLADO (
    id_poi_origen    INT NOT NULL,
    id_poi_destino   INT NOT NULL,
    distancia        INT NOT NULL,                    -- en metros
    tiempo           INT NOT NULL,                    -- en segundos, caminando
    fecha_consulta   DATETIME NOT NULL,
    PRIMARY KEY (id_poi_origen, id_poi_destino),
    FOREIGN KEY (id_poi_origen) REFERENCES PUNTO_DE_INTERES (id_poi),
    FOREIGN KEY (id_poi_destino) REFERENCES PUNTO_DE_INTERES (id_poi)
) ENGINE=InnoDB;


-- =====================================================================
-- PLANES, SUSCRIPCIONES Y PAGOS
-- =====================================================================

CREATE TABLE IF NOT EXISTS PLANES (
    id_plan         INT AUTO_INCREMENT PRIMARY KEY,
    nombre          VARCHAR(50) NOT NULL,
    precio          DECIMAL(10,2) NOT NULL,
    duracion        INT NOT NULL,                     -- en días
    destinatario    VARCHAR(10) NOT NULL,
    CHECK (destinatario IN ('Viajero', 'Comercio'))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS SUSCRIPCIONES (
    id_suscripcion      INT AUTO_INCREMENT PRIMARY KEY,
    fecha_vencimiento   DATE NOT NULL,
    fecha_inicio        DATE NOT NULL,
    id_suscripcion_mp   VARCHAR(100),
    estado_suscripcion  VARCHAR(10) NOT NULL DEFAULT 'Activa',
    id_usuario          INT NOT NULL,                 -- SUSCRIPCION_US
    id_plan             INT NOT NULL,                 -- SUSCRIPCION_PLAN
    CHECK (estado_suscripcion IN ('Activa', 'Cancelada', 'Vencida')),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_plan) REFERENCES PLANES (id_plan)
) ENGINE=InnoDB;

-- Entidad débil de SUSCRIPCIONES (SUSCRIPCION_PAGO)
CREATE TABLE IF NOT EXISTS PAGO_SUSCRIPCION (
    id_suscripcion      INT NOT NULL,
    nro_pago            INT NOT NULL,                 -- clave parcial
    fecha_pago          DATETIME NOT NULL,
    precio              DECIMAL(10,2) NOT NULL,
    id_transaccion_mp   VARCHAR(100),
    estado_pago         VARCHAR(25) NOT NULL,
    PRIMARY KEY (id_suscripcion, nro_pago),
    CHECK (estado_pago IN ('Aprobado', 'Rechazado', 'Pendiente', 'Reintegrado', 'Reintegro pendiente')),
    FOREIGN KEY (id_suscripcion) REFERENCES SUSCRIPCIONES (id_suscripcion)
) ENGINE=InnoDB;


-- =====================================================================
-- COMERCIOS ALIADOS, PROMOCIONES Y CANJES
-- =====================================================================

CREATE TABLE IF NOT EXISTS CATEGORIAS_COMERCIO (
    id_categoria_com       INT AUTO_INCREMENT PRIMARY KEY,
    nombre_categoria_com   VARCHAR(50) NOT NULL UNIQUE,
    activa                 VARCHAR(2) NOT NULL DEFAULT 'Sí',
    CHECK (activa IN ('Sí', 'No'))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS COMERCIOS_ALIADOS (
    cuit                        VARCHAR(13) PRIMARY KEY,
    razon_social                VARCHAR(150) NOT NULL,
    telefono                    VARCHAR(30),
    foto                        VARCHAR(255),
    mail_facturacion            VARCHAR(100),
    condicion_iva               VARCHAR(40),
    domicilio_fiscal            VARCHAR(200),
    estado_solicitud            VARCHAR(25) NOT NULL DEFAULT 'Pendiente de revisión',
    fecha_aceptacion_contrato   DATETIME,
    id_poi                      INT NOT NULL,         -- POI_COMERCIOS
    id_categoria_com            INT NOT NULL,         -- CAT_COM
    id_usuario_responsable      INT NOT NULL UNIQUE,  -- COMERCIO_RESPONSABLE (un usuario, un comercio)
    id_admin_revisor            INT,                  -- REVISA_ALTA y sus atributos:
    fecha_revision              DATETIME,
    resultado                   VARCHAR(10),
    motivo_rechazo              TEXT,
    CHECK (estado_solicitud IN ('Pendiente de revisión', 'Aprobada', 'Rechazada')),
    CHECK (resultado IS NULL OR resultado IN ('Aprobada', 'Rechazada')),
    FOREIGN KEY (id_poi) REFERENCES PUNTO_DE_INTERES (id_poi),
    FOREIGN KEY (id_categoria_com) REFERENCES CATEGORIAS_COMERCIO (id_categoria_com),
    FOREIGN KEY (id_usuario_responsable) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_admin_revisor) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS SUSCRIPCION_COMERCIO (
    id_suscripcion_comercio   INT AUTO_INCREMENT PRIMARY KEY,
    fecha_inicio              DATE,
    fecha_vencimiento         DATE,
    estado                    VARCHAR(20) NOT NULL,
    id_suscripcion_mp         VARCHAR(100),
    cuit                      VARCHAR(13) NOT NULL,   -- COMER_SUSCRIPCION
    id_plan                   INT NOT NULL,           -- SUSCRIPCION_COM_PLAN
    FOREIGN KEY (cuit) REFERENCES COMERCIOS_ALIADOS (cuit),
    FOREIGN KEY (id_plan) REFERENCES PLANES (id_plan)
) ENGINE=InnoDB;

-- Entidad débil de SUSCRIPCION_COMERCIO (SUSC_COM_PAGO)
CREATE TABLE IF NOT EXISTS PAGO_COMERCIO (
    id_suscripcion_comercio   INT NOT NULL,
    nro_pago                  INT NOT NULL,           -- clave parcial
    fecha_pago                DATETIME NOT NULL,
    importe                   DECIMAL(10,2) NOT NULL,
    id_transaccion_mp         VARCHAR(100),
    estado_pago               VARCHAR(25) NOT NULL,
    nro_factura               VARCHAR(30),
    PRIMARY KEY (id_suscripcion_comercio, nro_pago),
    FOREIGN KEY (id_suscripcion_comercio) REFERENCES SUSCRIPCION_COMERCIO (id_suscripcion_comercio)
) ENGINE=InnoDB;

-- Entidad débil de COMERCIOS_ALIADOS (PROMO_COMERCIO)
CREATE TABLE IF NOT EXISTS PROMOCIONES (
    cuit                   VARCHAR(13) NOT NULL,
    id_promocion           INT NOT NULL,              -- clave parcial
    titulo_promo           VARCHAR(100) NOT NULL,
    descripcion            TEXT,
    tipo_beneficio         VARCHAR(15) NOT NULL,
    porcentaje_descuento   DECIMAL(5,2),
    monto_descuento        DECIMAL(10,2),
    compra_minima          DECIMAL(10,2),
    dias_validos           VARCHAR(100),
    fecha_inicio           DATE NOT NULL,
    fecha_fin              DATE NOT NULL,
    cantidad_max_canjes    INT,
    estado                 VARCHAR(15) NOT NULL,
    visible                BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (cuit, id_promocion),
    CHECK (tipo_beneficio IN ('Porcentaje', '2x1', 'Monto fijo')),
    CHECK (estado IN ('Programada', 'Activa', 'Pausada', 'Finalizada', 'Dada de baja')),
    FOREIGN KEY (cuit) REFERENCES COMERCIOS_ALIADOS (cuit)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS CANJES (
    id_canje           INT AUTO_INCREMENT PRIMARY KEY,
    codigo_temporal    VARCHAR(30) NOT NULL,
    estado_canje       VARCHAR(10) NOT NULL DEFAULT 'Pendiente',
    fecha              DATETIME NOT NULL,
    cuit               VARCHAR(13) NOT NULL,          -- CANJE_PROMO
    id_promocion       INT NOT NULL,
    id_usuario         INT NOT NULL,                  -- USUARIO_CANJE
    CHECK (estado_canje IN ('Pendiente', 'Utilizado', 'Expirado')),
    FOREIGN KEY (cuit, id_promocion) REFERENCES PROMOCIONES (cuit, id_promocion),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS REPORTES_PROMOCION (
    id_reporte      INT AUTO_INCREMENT PRIMARY KEY,
    fecha           DATETIME NOT NULL,
    estado          VARCHAR(10) NOT NULL DEFAULT 'Pendiente',
    comentario      TEXT,
    motivo          VARCHAR(100) NOT NULL,
    cuit            VARCHAR(13) NOT NULL,             -- REPORTE_PROMO
    id_promocion    INT NOT NULL,
    id_usuario      INT NOT NULL,                     -- REPORTE_US
    CHECK (estado IN ('Pendiente', 'Revisado')),
    FOREIGN KEY (cuit, id_promocion) REFERENCES PROMOCIONES (cuit, id_promocion),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS SOLICITUDES_LOCAL (
    id_solicitud       INT AUTO_INCREMENT PRIMARY KEY,
    nombre_local       VARCHAR(150) NOT NULL,
    direccion          VARCHAR(200) NOT NULL,
    estado             VARCHAR(10) NOT NULL DEFAULT 'Pendiente',
    comentario         TEXT,
    fecha              DATETIME NOT NULL,
    id_usuario         INT NOT NULL,                  -- SOLICITA_LOCAL
    id_ciudad          INT NOT NULL,                  -- SOLICITUD_CIUDAD
    id_categoria_com   INT NOT NULL,                  -- SOLICITUD_CATEGORIA
    CHECK (estado IN ('Pendiente', 'Aprobada', 'Rechazada')),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_ciudad) REFERENCES CIUDADES (id_ciudad),
    FOREIGN KEY (id_categoria_com) REFERENCES CATEGORIAS_COMERCIO (id_categoria_com)
) ENGINE=InnoDB;


-- =====================================================================
-- ITINERARIOS Y ACTIVIDADES (CUU01)
-- =====================================================================

CREATE TABLE IF NOT EXISTS ITINERARIOS (
    id_itinerario        INT AUTO_INCREMENT PRIMARY KEY,
    fecha_inicio         DATE NOT NULL,
    fecha_fin            DATE NOT NULL,
    presupuesto_maximo   VARCHAR(5),                  -- vacío en los viajes grupales recién creados (CUU07)
    estado               VARCHAR(10) NOT NULL DEFAULT 'Pendiente',
    enlace               VARCHAR(255),                -- se completa al compartir (CUU22)
    id_ciudad            INT NOT NULL,                -- ITINERARIO_CIUDAD
    id_usuario_creador   INT NOT NULL,                -- ITINERARIO_IND
    CHECK (presupuesto_maximo IS NULL OR presupuesto_maximo IN ('Bajo', 'Medio', 'Alto')),
    CHECK (estado IN ('Pendiente', 'Confirmado', 'Cancelado')),
    FOREIGN KEY (id_ciudad) REFERENCES CIUDADES (id_ciudad),
    FOREIGN KEY (id_usuario_creador) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;

-- Entidad débil de ITINERARIOS (ITINERARIO_DIA)
CREATE TABLE IF NOT EXISTS DIA_ITINERARIO (
    id_itinerario               INT NOT NULL,
    fecha                       DATE NOT NULL,        -- clave parcial
    distancia_total_recorrida   DECIMAL(8,2) NOT NULL, -- en km
    tiempo_total_traslado       INT NOT NULL,          -- en minutos
    dia                         INT NOT NULL,          -- número de día del viaje (1, 2, 3...)
    PRIMARY KEY (id_itinerario, fecha),
    FOREIGN KEY (id_itinerario) REFERENCES ITINERARIOS (id_itinerario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ACTIVIDADES (
    id_actividad   INT AUTO_INCREMENT PRIMARY KEY,
    descripcion    TEXT NOT NULL,
    id_poi         INT NOT NULL,                      -- ACT_POI
    FOREIGN KEY (id_poi) REFERENCES PUNTO_DE_INTERES (id_poi)
) ENGINE=InnoDB;

-- Relación DIA_ACT con sus atributos
CREATE TABLE IF NOT EXISTS DIA_ACT (
    id_itinerario           INT NOT NULL,
    fecha                   DATE NOT NULL,
    id_actividad            INT NOT NULL,
    orden_secuencia         INT NOT NULL,
    hora_inicio_prevista    TIME NOT NULL,
    hora_fin_prevista       TIME NOT NULL,
    estado                  VARCHAR(12),              -- solo en viajes grupales (votación)
    fecha_cierre_votacion   DATETIME,
    PRIMARY KEY (id_itinerario, fecha, id_actividad),
    CHECK (estado IS NULL OR estado IN ('En votación', 'Aprobada', 'Rechazada')),
    FOREIGN KEY (id_itinerario, fecha) REFERENCES DIA_ITINERARIO (id_itinerario, fecha),
    FOREIGN KEY (id_actividad) REFERENCES ACTIVIDADES (id_actividad)
) ENGINE=InnoDB;

-- Entidad débil de ACTIVIDADES (VOTO_ACT)
CREATE TABLE IF NOT EXISTS VOTO_ACTIVIDAD (
    id_actividad   INT NOT NULL,
    id_voto        INT NOT NULL,                      -- clave parcial
    valor_voto     VARCHAR(10) NOT NULL,
    comentario     TEXT,
    fecha_voto     DATETIME NOT NULL,
    id_usuario     INT NOT NULL,                      -- VOTO_US
    PRIMARY KEY (id_actividad, id_voto),
    CHECK (valor_voto IN ('A favor', 'En contra')),
    FOREIGN KEY (id_actividad) REFERENCES ACTIVIDADES (id_actividad),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ENCUESTAS (
    id_encuesta      INT AUTO_INCREMENT PRIMARY KEY,
    estrellas        TINYINT NOT NULL,
    tiempos          VARCHAR(10),
    recomendacion    VARCHAR(50),
    aspectos         VARCHAR(255),
    comentario       TEXT,
    fecha            DATETIME NOT NULL,
    id_usuario       INT NOT NULL,                    -- ENCUESTA_US
    id_itinerario    INT NOT NULL,                    -- ENCUESTA_ITIN
    CHECK (tiempos IS NULL OR tiempos IN ('Cortos', 'Justos', 'Largos')),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_itinerario) REFERENCES ITINERARIOS (id_itinerario)
) ENGINE=InnoDB;


-- =====================================================================
-- VIAJES GRUPALES, GASTOS Y LIQUIDACIONES
-- =====================================================================

CREATE TABLE IF NOT EXISTS GRUPO_VIAJE (
    id_grupo            INT AUTO_INCREMENT PRIMARY KEY,
    nombre_grupo        VARCHAR(100) NOT NULL,
    codigo_invitacion   VARCHAR(20) NOT NULL UNIQUE,
    descripcion         TEXT,
    presupuesto_medio   DECIMAL(10,2),
    id_itinerario       INT NOT NULL UNIQUE,          -- ITINERARIO_GRUPO (1 a 1)
    FOREIGN KEY (id_itinerario) REFERENCES ITINERARIOS (id_itinerario)
) ENGINE=InnoDB;

-- Relación GRUPOS_USUARIO con el atributo id_usuario_creador
CREATE TABLE IF NOT EXISTS GRUPOS_USUARIO (
    id_grupo             INT NOT NULL,
    id_usuario           INT NOT NULL,
    id_usuario_creador   INT NOT NULL,
    PRIMARY KEY (id_grupo, id_usuario),
    FOREIGN KEY (id_grupo) REFERENCES GRUPO_VIAJE (id_grupo),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_usuario_creador) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS GASTOS (
    id_gasto             INT AUTO_INCREMENT PRIMARY KEY,
    descripcion          VARCHAR(200) NOT NULL,
    monto                DECIMAL(10,2) NOT NULL,
    categoria_gasto      VARCHAR(12) NOT NULL,
    fecha                DATE NOT NULL,
    id_grupo             INT NOT NULL,                -- GASTO_GRUPO
    id_usuario_pagador   INT NOT NULL,                -- GASTO_PAGADOR
    estado               VARCHAR(10) NOT NULL DEFAULT 'Activo',
    id_usuario_anulacion INT,
    CHECK (categoria_gasto IN ('Comida', 'Alojamiento', 'Transporte', 'Otro')),
    CHECK (estado IN ('Activo', 'Anulado')),
    FOREIGN KEY (id_usuario_anulacion) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_grupo) REFERENCES GRUPO_VIAJE (id_grupo),
    FOREIGN KEY (id_usuario_pagador) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;

-- Relación GASTO_PARTICIPANTE con el atributo monto_asignado
CREATE TABLE IF NOT EXISTS GASTO_PARTICIPANTE (
    id_gasto          INT NOT NULL,
    id_usuario        INT NOT NULL,
    monto_asignado    DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (id_gasto, id_usuario),
    FOREIGN KEY (id_gasto) REFERENCES GASTOS (id_gasto),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS LIQUIDACIONES (
    id_liquidacion        INT AUTO_INCREMENT PRIMARY KEY,
    monto                 DECIMAL(10,2) NOT NULL,
    fecha_pago            DATETIME,
    estado                VARCHAR(10) NOT NULL DEFAULT 'Pendiente',
    id_grupo              INT NOT NULL,               -- PAGO_GRUPO
    id_usuario_deudor     INT NOT NULL,               -- DEUDOR
    id_usuario_acreedor   INT NOT NULL,               -- ACREEDOR
    CHECK (estado IN ('Pendiente', 'Pagado')),
    FOREIGN KEY (id_grupo) REFERENCES GRUPO_VIAJE (id_grupo),
    FOREIGN KEY (id_usuario_deudor) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_usuario_acreedor) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;


-- =====================================================================
-- NOTIFICACIONES Y SOPORTE
-- =====================================================================

CREATE TABLE IF NOT EXISTS TIPOS_NOTIFICACION (
    id_tipo         INT AUTO_INCREMENT PRIMARY KEY,
    nombre          VARCHAR(50) NOT NULL,
    descripcion     VARCHAR(200),
    destinatario    VARCHAR(15) NOT NULL,
    configurable    BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (destinatario IN ('Viajero', 'Comercio', 'Administrador'))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS NOTIFICACIONES (
    id_notificacion   INT AUTO_INCREMENT PRIMARY KEY,
    titulo            VARCHAR(100) NOT NULL,
    mensaje           TEXT NOT NULL,
    fecha_hora        DATETIME NOT NULL,
    leida             BOOLEAN NOT NULL DEFAULT FALSE,
    id_usuario        INT NOT NULL,                   -- NOTIF_US
    id_tipo           INT NOT NULL,                   -- NOTIF_TIPO
    destino           VARCHAR(60),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_tipo) REFERENCES TIPOS_NOTIFICACION (id_tipo)
) ENGINE=InnoDB;

-- Relación CONFIG_NOTIF con el atributo activa
CREATE TABLE IF NOT EXISTS CONFIG_NOTIF (
    id_usuario   INT NOT NULL,
    id_tipo      INT NOT NULL,
    activa       BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (id_usuario, id_tipo),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario),
    FOREIGN KEY (id_tipo) REFERENCES TIPOS_NOTIFICACION (id_tipo)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS CONSULTAS_SOPORTE (
    id_consulta   INT AUTO_INCREMENT PRIMARY KEY,
    motivo        VARCHAR(100) NOT NULL,
    mensaje       TEXT NOT NULL,
    adjunto       VARCHAR(255),
    fecha         DATETIME NOT NULL,
    estado        VARCHAR(12) NOT NULL DEFAULT 'Pendiente',
    id_usuario    INT NOT NULL,                       -- CONSULTA_US
    CHECK (estado IN ('Pendiente', 'Respondida')),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;


-- =====================================================================
-- PUBLICIDAD (CUU19)
-- =====================================================================

CREATE TABLE IF NOT EXISTS ANUNCIANTES (
    id_anunciante   INT AUTO_INCREMENT PRIMARY KEY,
    cuit            VARCHAR(13) NOT NULL UNIQUE,
    razon_social    VARCHAR(150) NOT NULL,
    rubro           VARCHAR(100),
    mail_contacto   VARCHAR(100) NOT NULL,
    telefono        VARCHAR(30),
    condicion_iva   VARCHAR(40),
    estado          VARCHAR(20)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS CAMPANIAS_PUBLICITARIAS (
    id_campania               INT AUTO_INCREMENT PRIMARY KEY,
    nombre                    VARCHAR(100) NOT NULL,
    fecha_inicio              DATE NOT NULL,
    fecha_fin                 DATE NOT NULL,
    modalidad_cobro           VARCHAR(20) NOT NULL,
    tarifa                    DECIMAL(10,2) NOT NULL,
    impresiones_contratadas   INT,
    estado                    VARCHAR(20) NOT NULL DEFAULT 'Pendiente de pago',
    id_anunciante             INT NOT NULL,           -- ANUNCIANTE_CAMP
    CHECK (modalidad_cobro IN ('Por impresiones', 'Por período')),
    CHECK (estado IN ('Pendiente de pago', 'Programada', 'Activa', 'Finalizada')),
    FOREIGN KEY (id_anunciante) REFERENCES ANUNCIANTES (id_anunciante)
) ENGINE=InnoDB;

-- Relación CAMP_CATEGORIA (muchos a muchos)
CREATE TABLE IF NOT EXISTS CAMP_CATEGORIA (
    id_campania    INT NOT NULL,
    id_categoria   INT NOT NULL,
    PRIMARY KEY (id_campania, id_categoria),
    FOREIGN KEY (id_campania) REFERENCES CAMPANIAS_PUBLICITARIAS (id_campania),
    FOREIGN KEY (id_categoria) REFERENCES CATEGORIAS (id_categoria)
) ENGINE=InnoDB;

-- Relación CAMP_CIUDAD (muchos a muchos)
CREATE TABLE IF NOT EXISTS CAMP_CIUDAD (
    id_campania   INT NOT NULL,
    id_ciudad     INT NOT NULL,
    PRIMARY KEY (id_campania, id_ciudad),
    FOREIGN KEY (id_campania) REFERENCES CAMPANIAS_PUBLICITARIAS (id_campania),
    FOREIGN KEY (id_ciudad) REFERENCES CIUDADES (id_ciudad)
) ENGINE=InnoDB;

-- Entidad débil de CAMPANIAS_PUBLICITARIAS (CAMP_PAGO)
CREATE TABLE IF NOT EXISTS PAGO_PUBLICIDAD (
    id_campania         INT NOT NULL,
    nro_pago            INT NOT NULL,                 -- clave parcial
    fecha_pago          DATETIME NOT NULL,
    importe             DECIMAL(10,2) NOT NULL,
    id_transaccion_mp   VARCHAR(100),
    estado_pago         VARCHAR(25) NOT NULL,
    nro_factura         VARCHAR(30),
    PRIMARY KEY (id_campania, nro_pago),
    CHECK (estado_pago IN ('Aprobado', 'Rechazado', 'Pendiente')),
    FOREIGN KEY (id_campania) REFERENCES CAMPANIAS_PUBLICITARIAS (id_campania)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ANUNCIOS (
    id_anuncio        INT AUTO_INCREMENT PRIMARY KEY,
    titulo            VARCHAR(100) NOT NULL,
    formato           VARCHAR(10) NOT NULL,
    duracion_seg      TINYINT,                        -- solo videos: 5, 10 o 15 (RN8)
    url_archivo       VARCHAR(255) NOT NULL,
    url_destino       VARCHAR(255),
    estado_revision   VARCHAR(20),
    id_campania       INT NOT NULL,                   -- CAMP_ANUNCIO
    CHECK (formato IN ('Banner', 'Video')),
    CHECK (duracion_seg IS NULL OR duracion_seg IN (5, 10, 15)),
    FOREIGN KEY (id_campania) REFERENCES CAMPANIAS_PUBLICITARIAS (id_campania)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS IMPRESIONES_ANUNCIO (
    id_impresion      INT AUTO_INCREMENT PRIMARY KEY,
    fecha_hora        DATETIME NOT NULL,
    segundos_vistos   INT,
    completada        VARCHAR(2),
    clic              VARCHAR(2),
    id_anuncio        INT NOT NULL,                   -- ANUNCIO_IMPRESION
    id_usuario        INT NOT NULL,                   -- USUARIO_IMPRESION
    CHECK (completada IS NULL OR completada IN ('Sí', 'No')),
    CHECK (clic IS NULL OR clic IN ('Sí', 'No')),
    FOREIGN KEY (id_anuncio) REFERENCES ANUNCIOS (id_anuncio),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS DISPOSITIVOS_CONOCIDOS (
    id_dispositivo      INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario          INT NOT NULL,
    huella              CHAR(64) NOT NULL,
    descripcion         VARCHAR(60) NOT NULL,
    ip                  VARCHAR(45),
    primera_vez         DATETIME NOT NULL,
    ultima_vez          DATETIME NOT NULL,
    estado              VARCHAR(12) NOT NULL DEFAULT 'Confiable',
    token_alerta        CHAR(64),
    vencimiento_alerta  DATETIME,
    UNIQUE (id_usuario, huella),
    CHECK (estado IN ('Confiable', 'Bloqueado')),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS (id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS LLAMADAS_SERVICIOS (
    id_llamada    INT AUTO_INCREMENT PRIMARY KEY,
    servicio      VARCHAR(30) NOT NULL,
    fecha_hora    DATETIME NOT NULL,
    duracion_ms   INT NOT NULL,
    exitosa       BOOLEAN NOT NULL,
    detalle       VARCHAR(60),
    INDEX (servicio, fecha_hora),
    INDEX (fecha_hora)
) ENGINE=InnoDB;

INSERT INTO TIPOS_NOTIFICACION (nombre, descripcion, destinatario, configurable)
SELECT 'Servicios externos', 'Cuando una API externa falla seguido', 'Administrador', TRUE
WHERE NOT EXISTS (SELECT 1 FROM TIPOS_NOTIFICACION WHERE nombre = 'Servicios externos' AND destinatario = 'Administrador');
CREATE TABLE IF NOT EXISTS SESIONES_ABIERTAS (
    id_sesion    INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario   INT NOT NULL,
    clave        CHAR(64) NOT NULL UNIQUE,
    descripcion  VARCHAR(60) NOT NULL,
    ip           VARCHAR(45),
    inicio       DATETIME NOT NULL,
    ultimo_uso   DATETIME NOT NULL,
    vence        DATETIME NOT NULL,
    cerrada      DATETIME NULL,
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS(id_usuario),
    INDEX idx_sesiones_usuario (id_usuario, cerrada)
);
CREATE TABLE IF NOT EXISTS AUDITORIA_ADMIN (
    id_registro  INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario   INT NOT NULL,
    fecha_hora   DATETIME NOT NULL,
    categoria    VARCHAR(20) NOT NULL,
    detalle      VARCHAR(200) NOT NULL,
    ip           VARCHAR(45),
    huella       CHAR(64) NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS(id_usuario),
    INDEX idx_auditoria_fecha (fecha_hora),
    INDEX idx_auditoria_categoria (categoria, fecha_hora)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS AVISOS_MANTENIMIENTO (
    id_aviso        INT AUTO_INCREMENT PRIMARY KEY,
    mensaje         VARCHAR(200) NOT NULL,
    hasta           DATETIME NOT NULL,
    id_admin        INT NOT NULL,
    creado          DATETIME NOT NULL,
    quitado         DATETIME NULL,
    id_admin_quita  INT NULL,
    FOREIGN KEY (id_admin) REFERENCES USUARIOS(id_usuario),
    FOREIGN KEY (id_admin_quita) REFERENCES USUARIOS(id_usuario),
    INDEX idx_avisos_vigentes (quitado, hasta)
) ENGINE=InnoDB;