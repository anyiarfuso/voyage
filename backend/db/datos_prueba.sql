-- =====================================================================
-- Voyage - Datos de prueba para el CUU01 (ejecutar DESPUÉS de schema.sql)
-- Las categorías y los planes son los del informe.
-- Los usuarios y la ciudad son solo para probar el caso de uso.
-- =====================================================================
USE voyage;

-- Categorías de interés nombradas en el CUU04
INSERT INTO CATEGORIAS (nombre_categoria, activa) VALUES
    ('Cultura', 'Sí'),
    ('Gastronomía', 'Sí'),
    ('Vida nocturna', 'Sí'),
    ('Naturaleza', 'Sí');

-- Planes para viajeros (punto 6 del informe; precios en USD, duración en días)
INSERT INTO PLANES (nombre, precio, duracion, destinatario) VALUES
    ('Pase Viaje único', 4.99, 15, 'Viajero'),
    ('Suscripción mensual', 6.99, 30, 'Viajero'),
    ('Suscripción anual', 39.99, 365, 'Viajero'),
    ('Prueba gratuita', 0.00, 7, 'Viajero');

-- Destino habilitado. fecha_actualizacion_pois queda vacía: la primera vez
-- que se genere un itinerario, el sistema trae los lugares de las APIs.
INSERT INTO CIUDADES (nombre_ciudad, pais, latitud_centro, longitud_centro, timezone) VALUES
    ('Rosario', 'Argentina', -32.9468200, -60.6393200, 'America/Argentina/Cordoba');

-- Usuarios de prueba (contraseña de ejemplo, sin uso real)
INSERT INTO USUARIOS (nombre_completo, contrasenia, mail, estado_usuario, rol) VALUES
    ('Ana Básica', '$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a', 'ana@voyage.test', 'Activo', 'Viajero'),
    ('Pedro Premium', '$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a', 'pedro@voyage.test', 'Activo', 'Viajero'),
    ('Sofía Prueba', '$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a', 'sofia@voyage.test', 'Activo', 'Viajero'),
    ('Paula Pendiente', '$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a', 'paula@voyage.test', 'Pendiente de verificación', 'Viajero'),
    ('Sergio Suspendido', '$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a', 'sergio@voyage.test', 'Suspendido', 'Viajero'),
    ('Elena Eliminada', '$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a', 'elena@voyage.test', 'Eliminado', 'Viajero'),
    ('Víctor Sin Preferencias', '$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a', 'victor@voyage.test', 'Activo', 'Viajero'),
    ('Carla Comercio', '$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a', 'carla@voyage.test', 'Activo', 'Comercio'),
    ('Andrés Administrador', '$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a', 'andres@voyage.test', 'Activo', 'Administrador');
-- Pedro tiene una suscripción mensual activa (vence dentro de 30 días)
INSERT INTO SUSCRIPCIONES (fecha_vencimiento, fecha_inicio, estado_suscripcion, id_usuario, id_plan)
SELECT DATE_ADD(CURDATE(), INTERVAL 30 DAY), CURDATE(), 'Activa', u.id_usuario, p.id_plan
FROM USUARIOS u, PLANES p
WHERE u.mail = 'pedro@voyage.test' AND p.nombre = 'Suscripción mensual';

-- Preferencias de categoría (valor = nivel de importancia del CUU04:
-- Bajo | Medio | Alto | Muy alto). Ana y Pedro tienen 3 o más (RN1), Sofía 2.
INSERT INTO PREFERENCIAS_USUARIO (id_usuario, id_preferencia, preferencia, tipo_preferencia, valor, id_categoria)
SELECT u.id_usuario, x.nro, c.nombre_categoria, 'Categoría de interés', x.valor, c.id_categoria
FROM (
              SELECT 'ana@voyage.test' AS mail, 1 AS nro, 'Cultura' AS cat, 'Alto' AS valor
    UNION ALL SELECT 'ana@voyage.test', 2, 'Naturaleza', 'Medio'
    UNION ALL SELECT 'ana@voyage.test', 3, 'Gastronomía', 'Medio'
    UNION ALL SELECT 'pedro@voyage.test', 1, 'Cultura', 'Muy alto'
    UNION ALL SELECT 'pedro@voyage.test', 2, 'Gastronomía', 'Alto'
    UNION ALL SELECT 'pedro@voyage.test', 3, 'Vida nocturna', 'Medio'
    UNION ALL SELECT 'pedro@voyage.test', 4, 'Naturaleza', 'Bajo'
    UNION ALL SELECT 'sofia@voyage.test', 1, 'Cultura', 'Alto'
    UNION ALL SELECT 'sofia@voyage.test', 2, 'Naturaleza', 'Alto'
) x
JOIN USUARIOS u ON u.mail = x.mail
JOIN CATEGORIAS c ON c.nombre_categoria = x.cat;

INSERT INTO TIPOS_NOTIFICACION (nombre, descripcion, destinatario, configurable) VALUES
    ('Cambios en el itinerario', 'Si alguien del grupo edita algo', 'Viajero', TRUE),
    ('Votaciones del grupo', 'Nuevas actividades y cierres', 'Viajero', TRUE),
    ('Recordatorio del viaje', 'Un día antes de cada actividad', 'Viajero', TRUE),
    ('Clima en el destino', 'Alertas de lluvia o calor', 'Viajero', TRUE),
    ('Cupones en mis viajes', 'Descuentos de comercios aliados', 'Viajero', TRUE),
    ('Novedades de Voyage', 'Funciones nuevas y promociones', 'Viajero', TRUE),
    ('Avisos por correo', 'Además de las notificaciones', 'Viajero', TRUE),
    ('Cobros de la suscripción', 'Renovaciones y cambios de tu plan', 'Viajero', FALSE),
    ('Promociones reportadas', 'Si un viajero reporta una de tus promociones', 'Comercio', TRUE),
    ('Promociones por vencer', 'Tres días antes del vencimiento', 'Comercio', TRUE),
    ('Respuesta de Vyntex', 'Altas, cambios de datos y moderación', 'Comercio', TRUE),
    ('Resumen semanal', 'Canjes y visitas de la semana por correo', 'Comercio', TRUE),
    ('Cada canje validado', 'Un aviso por cada código', 'Comercio', TRUE),
    ('Cobros del plan', 'Renovaciones y cambios', 'Comercio', FALSE),
    ('Solicitudes de alta', 'Cuando un comercio paga y espera aprobación', 'Administrador', TRUE),
    ('Locales para agregar al mapa', 'Pedidos de viajeros y comercios', 'Administrador', TRUE),
    ('Promociones reportadas', 'Cuando una promoción llega a tres reportes', 'Administrador', TRUE),
    ('Pagos de comercios vencidos', 'Comercios que no renovaron su plan', 'Administrador', TRUE),
    ('Mensajes de soporte', 'Consultas de viajeros desde «Escribinos»', 'Administrador', TRUE),
    ('Pagos de campañas', 'Cuando un anunciante paga', 'Administrador', TRUE),
    ('Resumen diario por correo', 'Métricas del día a las 8:00', 'Administrador', TRUE);
    ('Calidad de datos', 'Problemas importantes en la base de datos', 'Administrador', TRUE);
    ('Servicios externos', 'Cuando una API externa falla seguido', 'Administrador', TRUE);
    ('Actividad sospechosa', 'Patrones raros de cuentas, canjes o accesos', 'Administrador', TRUE);



INSERT INTO CATEGORIAS_COMERCIO (nombre_categoria_com, activa) VALUES
    ('Gastronomía', 'Sí'),
    ('Bodegas y vinos', 'Sí'),
    ('Museos y cultura', 'Sí'),
    ('Compras', 'Sí'),
    ('Vida nocturna', 'Sí'),
    ('Excursiones', 'Sí'),
    ('Alojamiento', 'Sí');

INSERT INTO PLANES (nombre, precio, duracion, destinatario) VALUES
    ('Plan Comercio Aliado', 45.00, 30, 'Comercio');

INSERT INTO PUNTO_DE_INTERES (nombre, descripcion, latitud, longitud, direccion_fisica, id_ciudad, id_categoria)
SELECT l.nombre, l.descripcion, l.latitud, l.longitud, l.direccion, c.id_ciudad, cat.id_categoria
FROM (
    SELECT 'Bar El Cairo' AS nombre, 'Bar notable de Rosario' AS descripcion, -32.9455000 AS latitud, -60.6398000 AS longitud, 'Santa Fe 1102, Rosario' AS direccion, 'Gastronomía' AS categoria
    UNION ALL SELECT 'Museo Castagnino', 'Museo de bellas artes', -32.9555000, -60.6560000, 'Av. Pellegrini 2202, Rosario', 'Cultura'
    UNION ALL SELECT 'Café de la Bolsa', 'Café tradicional del centro', -32.9460000, -60.6370000, 'Córdoba 1402, Rosario', 'Gastronomía'
    UNION ALL SELECT 'Bodega del Puerto', 'Vinoteca y degustaciones', -32.9420000, -60.6350000, 'Av. Belgrano 800, Rosario', 'Gastronomía'
) l
JOIN CIUDADES c ON c.nombre_ciudad = 'Rosario'
JOIN CATEGORIAS cat ON cat.nombre_categoria = l.categoria;


INSERT INTO HORARIO_POI (id_poi, dia, hora_inicio, hora_fin)
SELECT p.id_poi, d.dia, h.hora_inicio, h.hora_fin
FROM (
    SELECT 'Bar El Cairo' AS nombre, '08:00' AS hora_inicio, '00:00' AS hora_fin
    UNION ALL SELECT 'Museo Castagnino', '10:00', '19:00'
    UNION ALL SELECT 'Café de la Bolsa', '08:00', '20:00'
    UNION ALL SELECT 'Bodega del Puerto', '17:00', '23:30'
) h
JOIN PUNTO_DE_INTERES p ON p.nombre = h.nombre
JOIN (
    SELECT 'Lunes' AS dia UNION ALL SELECT 'Martes' UNION ALL SELECT 'Miércoles' UNION ALL SELECT 'Jueves'
    UNION ALL SELECT 'Viernes' UNION ALL SELECT 'Sábado' UNION ALL SELECT 'Domingo'
) d
WHERE NOT (h.nombre = 'Museo Castagnino' AND d.dia = 'Lunes');

INSERT INTO ITINERARIOS (fecha_inicio, fecha_fin, presupuesto_maximo, estado, id_ciudad, id_usuario_creador)
SELECT CURDATE() + INTERVAL 7 DAY, CURDATE() + INTERVAL 8 DAY, 'Medio', 'Confirmado', c.id_ciudad, u.id_usuario
FROM CIUDADES c JOIN USUARIOS u ON u.mail = 'ana@voyage.test'
WHERE c.nombre_ciudad = 'Rosario';
SET @itinerario_demo = LAST_INSERT_ID();

INSERT INTO DIA_ITINERARIO (id_itinerario, fecha, distancia_total_recorrida, tiempo_total_traslado, dia) VALUES
    (@itinerario_demo, CURDATE() + INTERVAL 7 DAY, 2.80, 34, 1),
    (@itinerario_demo, CURDATE() + INTERVAL 8 DAY, 0.00, 0, 2);

INSERT INTO ACTIVIDADES (descripcion, id_poi)
SELECT 'Recorrido por la colección permanente', id_poi FROM PUNTO_DE_INTERES WHERE nombre = 'Museo Castagnino';
SET @act_museo = LAST_INSERT_ID();
INSERT INTO ACTIVIDADES (descripcion, id_poi)
SELECT 'Almuerzo en el bar notable', id_poi FROM PUNTO_DE_INTERES WHERE nombre = 'Bar El Cairo';
SET @act_cairo = LAST_INSERT_ID();
INSERT INTO ACTIVIDADES (descripcion, id_poi)
SELECT 'Merienda con medialunas', id_poi FROM PUNTO_DE_INTERES WHERE nombre = 'Café de la Bolsa';
SET @act_cafe = LAST_INSERT_ID();
INSERT INTO ACTIVIDADES (descripcion, id_poi)
SELECT 'Degustación de vinos', id_poi FROM PUNTO_DE_INTERES WHERE nombre = 'Bodega del Puerto';
SET @act_bodega = LAST_INSERT_ID();

INSERT INTO DIA_ACT (id_itinerario, fecha, id_actividad, orden_secuencia, hora_inicio_prevista, hora_fin_prevista) VALUES
    (@itinerario_demo, CURDATE() + INTERVAL 7 DAY, @act_museo, 1, '10:00', '11:30'),
    (@itinerario_demo, CURDATE() + INTERVAL 7 DAY, @act_cairo, 2, '12:00', '13:30'),
    (@itinerario_demo, CURDATE() + INTERVAL 7 DAY, @act_cafe, 3, '16:00', '17:00'),
    (@itinerario_demo, CURDATE() + INTERVAL 8 DAY, @act_bodega, 1, '19:00', '20:30');