import { Platform } from "react-native";
export const API_URL = "http://localhost:8000";

async function pedir(url, opciones) {
  try {
    return await fetch(url, opciones);
  } catch {
    throw {
      codigo: "conexion",
      mensaje: "No se pudo conectar con el servidor. Revisá la IP de API_URL en src/api.js",
      opciones: null,
    };
  }
}

// GET /ciudades/buscar?texto=...  ->  ciudades de cualquier lugar del mundo
export async function buscarCiudades(texto) {
  const respuesta = await pedir(`${API_URL}/ciudades/buscar?texto=${encodeURIComponent(texto)}`);
  if (!respuesta.ok) {
    throw { codigo: "busqueda", mensaje: "No se pudo buscar la ciudad", opciones: null };
  }
  return respuesta.json();
}

// POST /ciudades  ->  la guarda si es nueva y devuelve su id_ciudad
export async function seleccionarCiudad(ciudad) {
  const respuesta = await pedir(`${API_URL}/ciudades`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(ciudad),
  });
  if (!respuesta.ok) {
    throw { codigo: "ciudad", mensaje: "No se pudo elegir la ciudad", opciones: null };
  }
  return respuesta.json();
}

// POST /itinerarios/propuesta  ->  propuesta-itinerario (o un error del caso de uso)
export async function generarPropuesta(solicitud, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/propuesta`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(solicitud),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

// POST /itinerarios/propuesta/{id}/confirmar  ->  {id_itinerario, estado, mensaje}
export async function confirmarPropuesta(idPropuesta, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/propuesta/${idPropuesta}/confirmar`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function iniciarSesion(mail, contrasenia) {
  const respuesta = await pedir(`${API_URL}/sesion`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mail, contrasenia }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function registrarUsuario(datos, esComercio) {
  const ruta = esComercio ? "/registro/comercio" : "/registro";
  const respuesta = await pedir(`${API_URL}${ruta}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
  const datosRespuesta = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datosRespuesta);
  }
  return datosRespuesta;
}

export async function verificarCuenta(token) {
  const respuesta = await pedir(`${API_URL}/registro/verificar`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function noFuiYo(token) {
  const respuesta = await pedir(`${API_URL}/sesion/no-fui-yo`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function obtenerPreferencias(token) {
  const respuesta = await pedir(`${API_URL}/preferencias`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function registrarPreferencias(preferencias, token) {
  const respuesta = await pedir(`${API_URL}/preferencias`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(preferencias),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function solicitarRecuperacion(mail) {
  const respuesta = await pedir(`${API_URL}/recuperacion`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mail }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function verificarRecuperacion(token) {
  const respuesta = await pedir(`${API_URL}/recuperacion/verificar`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function crearContrasenia(token, contrasenia, repeticion) {
  const respuesta = await pedir(`${API_URL}/recuperacion/nueva`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token, contrasenia, repeticion_contrasenia: repeticion }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function obtenerDatosPersonales(token) {
  const respuesta = await pedir(`${API_URL}/cuenta/datos-personales`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function modificarDatosPersonales(cambios, token) {
  const respuesta = await pedir(`${API_URL}/cuenta/datos-personales`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(cambios),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function cambiarContrasenia(cambio, token) {
  const respuesta = await pedir(`${API_URL}/cuenta/contrasenia`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(cambio),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export function urlFoto(ruta) {
  return ruta ? `${API_URL}/${ruta}` : null;
}

export async function subirFoto(foto, token) {
  const formulario = new FormData();
  if (Platform.OS === "web") {
    const archivo = await (await fetch(foto.uri)).blob();
    formulario.append("foto", archivo, foto.fileName || "foto.jpg");
  } else {
    formulario.append("foto", { uri: foto.uri, name: foto.fileName || "foto.jpg", type: foto.mimeType || "image/jpeg" });
  }
  const respuesta = await pedir(`${API_URL}/cuenta/foto`, {
    method: "PUT",
    headers: { Authorization: `Bearer ${token}` },
    body: formulario,
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function eliminarFoto(token) {
  const respuesta = await pedir(`${API_URL}/cuenta/foto`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function verificarEliminacion(token) {
  const respuesta = await pedir(`${API_URL}/cuenta/eliminacion`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function eliminarCuenta(contrasenia, token) {
  const respuesta = await pedir(`${API_URL}/cuenta/eliminacion`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ contrasenia }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function obtenerNotificaciones(token) {
  const respuesta = await pedir(`${API_URL}/notificaciones/configuracion`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function cambiarNotificacion(idTipo, activa, token) {
  const respuesta = await pedir(`${API_URL}/notificaciones/configuracion/${idTipo}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ activa }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function obtenerFormularioSoporte(token) {
  const respuesta = await pedir(`${API_URL}/soporte/formulario`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function enviarConsulta({ motivo, mensaje, adjunto }, token) {
  const formulario = new FormData();
  formulario.append("motivo", motivo);
  formulario.append("mensaje", mensaje);
  if (adjunto) {
    if (Platform.OS === "web") {
      const archivo = await (await fetch(adjunto.uri)).blob();
      formulario.append("adjunto", archivo, adjunto.fileName || "captura.jpg");
    } else {
      formulario.append("adjunto", { uri: adjunto.uri, name: adjunto.fileName || "captura.jpg", type: adjunto.mimeType || "image/jpeg" });
    }
  }
  const respuesta = await pedir(`${API_URL}/soporte/consultas`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: formulario,
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function buscarLocales(texto, token) {
  const respuesta = await pedir(`${API_URL}/comercios/locales?texto=${encodeURIComponent(texto)}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function seleccionarLocal(idPoi, token) {
  const respuesta = await pedir(`${API_URL}/comercios/locales/${idPoi}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function solicitarAltaComercial(solicitud, token) {
  const respuesta = await pedir(`${API_URL}/comercios/alta`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(solicitud),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function listarSolicitudesAlta(estado, texto, token) {
  const parametros = new URLSearchParams({ estado, texto });
  const respuesta = await pedir(`${API_URL}/admin/solicitudes?${parametros}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function verSolicitudAlta(cuit, token) {
  const respuesta = await pedir(`${API_URL}/admin/solicitudes/${encodeURIComponent(cuit)}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function aprobarSolicitudAlta(cuit, token) {
  const respuesta = await pedir(`${API_URL}/admin/solicitudes/${encodeURIComponent(cuit)}/aprobar`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function rechazarSolicitudAlta(cuit, motivo, token) {
  const respuesta = await pedir(`${API_URL}/admin/solicitudes/${encodeURIComponent(cuit)}/rechazar`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ motivo }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function puedeCrearViajeGrupal(token) {
  const respuesta = await pedir(`${API_URL}/viajes-grupales/disponible`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function crearViajeGrupal(viaje, token) {
  const respuesta = await pedir(`${API_URL}/viajes-grupales`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(viaje),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function obtenerFormularioPromocion(token) {
  const respuesta = await pedir(`${API_URL}/comercios/promociones/formulario`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function publicarPromocion(promocion, token) {
  const respuesta = await pedir(`${API_URL}/comercios/promociones`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(promocion),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function verItinerario(idItinerario, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function moverActividad(idItinerario, idActividad, horaInicio, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/actividades/${idActividad}/mover`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ hora_inicio: horaInicio }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function eliminarActividad(idItinerario, idActividad, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/actividades/${idActividad}/eliminar`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function lugaresParaAgregar(idItinerario, fecha, texto, token) {
  const parametros = new URLSearchParams({ texto });
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/dias/${fecha}/lugares?${parametros}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function agregarActividad(idItinerario, fecha, idPoi, horaInicio, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/dias/${fecha}/actividades`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ id_poi: idPoi, hora_inicio: horaInicio }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function misViajes(token) {
  const respuesta = await pedir(`${API_URL}/viajes`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function unirseAViaje(codigo, token) {
  const respuesta = await pedir(`${API_URL}/viajes/unirse`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ codigo }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function verViajeGrupal(idGrupo, token) {
  const respuesta = await pedir(`${API_URL}/viajes-grupales/${idGrupo}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function promocionesDelItinerario(idItinerario, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/promociones`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function detallePromocion(cuit, idPromocion, token) {
  const respuesta = await pedir(`${API_URL}/promociones/${cuit}/${idPromocion}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function emitirCodigoCanje(cuit, idPromocion, token) {
  const respuesta = await pedir(`${API_URL}/promociones/${cuit}/${idPromocion}/codigo`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function validarCodigoCanje(codigo, token) {
  const respuesta = await pedir(`${API_URL}/comercios/canjes/validar`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ codigo }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function ultimosCanjes(token) {
  const respuesta = await pedir(`${API_URL}/comercios/canjes`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function formularioReporte(cuit, idPromocion, token) {
  const respuesta = await pedir(`${API_URL}/promociones/${cuit}/${idPromocion}/reporte`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function enviarReporte(cuit, idPromocion, reporte, token) {
  const respuesta = await pedir(`${API_URL}/promociones/${cuit}/${idPromocion}/reporte`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(reporte),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function resumenGastos(idGrupo, filtro, token) {
  const respuesta = await pedir(`${API_URL}/grupos/${idGrupo}/gastos?filtro=${encodeURIComponent(filtro)}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function formularioGasto(idGrupo, token) {
  const respuesta = await pedir(`${API_URL}/grupos/${idGrupo}/gastos/formulario`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function registrarGasto(idGrupo, gasto, token) {
  const respuesta = await pedir(`${API_URL}/grupos/${idGrupo}/gastos`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(gasto),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function cuentasDelViaje(idGrupo, token) {
  const respuesta = await pedir(`${API_URL}/grupos/${idGrupo}/cuentas`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function marcarPago(idGrupo, idLiquidacion, token) {
  const respuesta = await pedir(`${API_URL}/grupos/${idGrupo}/cuentas/${idLiquidacion}/pagado`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
export async function lugaresParaProponer(idItinerario, fecha, texto, token) {
  const parametros = new URLSearchParams({ fecha, texto });
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/propuestas/lugares?${parametros}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function proponerActividad(idItinerario, propuesta, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/propuestas`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(propuesta),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function promocionesDelComercio(filtro, pagina, token) {
  const respuesta = await pedir(`${API_URL}/comercios/promociones?filtro=${encodeURIComponent(filtro)}&pagina=${pagina}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function cambiarVisibilidad(idPromocion, visible, token) {
  const respuesta = await pedir(`${API_URL}/comercios/promociones/${idPromocion}/visibilidad`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ visible }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function detallePromocionComercio(idPromocion, token) {
  const respuesta = await pedir(`${API_URL}/comercios/promociones/${idPromocion}/detalle`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function buscarEnComercio(texto, token) {
  const respuesta = await pedir(`${API_URL}/comercios/buscar?texto=${encodeURIComponent(texto)}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function resumenCanjes(periodo, estado, pagina, token) {
  const parametros = new URLSearchParams({ periodo, estado, pagina: String(pagina) });
  const respuesta = await pedir(`${API_URL}/comercios/canjes/resumen?${parametros}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function bandejaNotificaciones(pagina, token) {
  const respuesta = await pedir(`${API_URL}/notificaciones?pagina=${pagina}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function notificacionesNoLeidas(token) {
  const respuesta = await pedir(`${API_URL}/notificaciones/no-leidas`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function marcarNotificacionLeida(idNotificacion, token) {
  const respuesta = await pedir(`${API_URL}/notificaciones/${idNotificacion}/leida`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function marcarTodasLeidas(token) {
  const respuesta = await pedir(`${API_URL}/notificaciones/leidas`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function detalleGasto(idGrupo, idGasto, token) {
  const respuesta = await pedir(`${API_URL}/grupos/${idGrupo}/gastos/${idGasto}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function anularGasto(idGrupo, idGasto, token) {
  const respuesta = await pedir(`${API_URL}/grupos/${idGrupo}/gastos/${idGasto}/anular`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function misCupones(pagina, token) {
  const respuesta = await pedir(`${API_URL}/cupones?pagina=${pagina}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

// Si FastAPI rechaza los datos antes de llegar al controlador, viene una lista.

function errorDelBackend(datos) {
  if (datos.detail && !Array.isArray(datos.detail)) {
    return datos.detail;
  }
  return { codigo: "datos", mensaje: "Revisá los datos ingresados", opciones: null };
}


export async function votacionesDelItinerario(idItinerario, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/votaciones`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function panelVotacion(idItinerario, idActividad, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/votaciones/${idActividad}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function registrarVoto(idItinerario, idActividad, valorVoto, comentario, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/votaciones/${idActividad}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ valor_voto: valorVoto, comentario }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function generarPropuestaGrupal(idGrupo, presupuesto, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/propuesta-grupal/${idGrupo}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ presupuesto_maximo: presupuesto }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}


export async function compartirItinerario(idItinerario, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/compartir`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function verItinerarioCompartido(codigo, costos, promociones) {
  const parametros = new URLSearchParams({ costos: costos ? "true" : "false", promociones: promociones ? "true" : "false" });
  const respuesta = await pedir(`${API_URL}/compartido/${encodeURIComponent(codigo)}?${parametros}`);
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function exportarPdf(idItinerario, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/pdf`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!respuesta.ok) {
    throw errorDelBackend(await respuesta.json());
  }
  return await respuesta.blob();
}

export async function climaDelViaje(idItinerario, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/clima`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}
function consultaPanel(filtro) {
  const partes = [`periodo=${encodeURIComponent(filtro.periodo)}`];
  if (filtro.periodo === "rango") {
    partes.push(`desde=${encodeURIComponent(filtro.desde)}`, `hasta=${encodeURIComponent(filtro.hasta)}`);
  }
  return partes.join("&");
}

export async function panelAdmin(filtro, token) {
  const respuesta = await pedir(`${API_URL}/admin/panel?${consultaPanel(filtro)}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function informeAdmin(filtro, token) {
  const respuesta = await pedir(`${API_URL}/admin/panel/informe?${consultaPanel(filtro)}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!respuesta.ok) {
    throw errorDelBackend(await respuesta.json());
  }
  return await respuesta.blob();
}

export async function prepararCancelacion(idItinerario, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/cancelar`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function cancelarViaje(idItinerario, token) {
  const respuesta = await pedir(`${API_URL}/itinerarios/${idItinerario}/cancelar`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}


function consultaMetricas(filtro) {
  const partes = [`periodo=${encodeURIComponent(filtro.periodo)}`];
  if (filtro.periodo === "rango") {
    partes.push(`desde=${encodeURIComponent(filtro.desde)}`, `hasta=${encodeURIComponent(filtro.hasta)}`);
  }
  return partes.join("&");
}

export async function metricasComercio(filtro, token) {
  const respuesta = await pedir(`${API_URL}/comercios/metricas?${consultaMetricas(filtro)}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function informeComercio(filtro, token) {
  const respuesta = await pedir(`${API_URL}/comercios/metricas/informe?${consultaMetricas(filtro)}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!respuesta.ok) {
    throw errorDelBackend(await respuesta.json());
  }
  return await respuesta.blob();
}

export async function mapaAdmin(filtro, token) {
  const consulta = new URLSearchParams({ periodo: filtro.periodo });
  if (filtro.ciudad) consulta.set("ciudad", filtro.ciudad);
  const respuesta = await pedir(`${API_URL}/admin/mapa?${consulta}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function riesgoSuscriptores(token) {
  const respuesta = await pedir(`${API_URL}/admin/riesgo`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function calidadDatos(token) {
  const respuesta = await pedir(`${API_URL}/admin/calidad`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function serviciosExternos(token) {
  const respuesta = await pedir(`${API_URL}/admin/servicios`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

async function descargarExcel(url, token) {
  const respuesta = await pedir(url, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!respuesta.ok) {
    throw errorDelBackend(await respuesta.json());
  }
  return await respuesta.blob();
}

export function excelAdmin(filtro, token) {
  return descargarExcel(`${API_URL}/admin/panel/excel?${consultaPanel(filtro)}`, token);
}

export function excelComercio(filtro, token) {
  return descargarExcel(`${API_URL}/comercios/metricas/excel?${consultaMetricas(filtro)}`, token);
}

export function excelMapa(filtro, token) {
  const consulta = new URLSearchParams({ periodo: filtro.periodo });
  if (filtro.ciudad) consulta.set("ciudad", filtro.ciudad);
  return descargarExcel(`${API_URL}/admin/mapa/excel?${consulta}`, token);
}


export async function respaldos(token) {
  const respuesta = await pedir(`${API_URL}/admin/respaldos`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function hacerRespaldo(token) {
  const respuesta = await pedir(`${API_URL}/admin/respaldos`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function detalleAnomalia(fila, token) {
  const [, cuit, promocion] = fila.destino.split(":");
  const consulta = new URLSearchParams({ tipo: fila.anomalia, cuit, promocion });
  const respuesta = await pedir(`${API_URL}/admin/panel/anomalia?${consulta}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function sesionesAbiertas(token) {
  const respuesta = await pedir(`${API_URL}/sesion/abiertas`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function cerrarSesionAbierta(idSesion, token) {
  const respuesta = await pedir(`${API_URL}/sesion/abiertas/${encodeURIComponent(idSesion)}/cerrar`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function cerrarOtrasSesiones(token) {
  const respuesta = await pedir(`${API_URL}/sesion/abiertas/cerrar-otras`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function cerrarSesionActual(token) {
  try {
    await pedir(`${API_URL}/sesion/cerrar`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    });
  } catch {
    return null;
  }
  return null;
}

export async function actividadSospechosa(periodo, token) {
  const consulta = new URLSearchParams({ periodo });
  const respuesta = await pedir(`${API_URL}/admin/sospechosas?${consulta}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function descargarMisDatos(contrasenia, token) {
  const respuesta = await pedir(`${API_URL}/mis-datos`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ contrasenia }),
  });
  if (!respuesta.ok) {
    throw errorDelBackend(await respuesta.json());
  }
  const nombre = `mis-datos-voyage-${new Date().toISOString().slice(0, 10)}.zip`;
  return { blob: await respuesta.blob(), nombre };
}
export async function registroAuditoria(filtro, token) {
  const consulta = new URLSearchParams({ periodo: filtro.periodo, pagina: String(filtro.pagina) });
  if (filtro.categoria) consulta.set("categoria", filtro.categoria);
  if (filtro.administrador) consulta.set("administrador", String(filtro.administrador));
  const respuesta = await pedir(`${API_URL}/admin/auditoria?${consulta}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function avisoMantenimiento() {
  try {
    const respuesta = await fetch(`${API_URL}/mantenimiento`);
    if (!respuesta.ok) return null;
    return (await respuesta.json()).aviso;
  } catch {
    return null;
  }
}

export async function verMantenimiento(token) {
  const respuesta = await pedir(`${API_URL}/admin/mantenimiento`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function publicarMantenimiento(mensaje, hasta, token) {
  const respuesta = await pedir(`${API_URL}/admin/mantenimiento`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ mensaje, hasta }),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}

export async function quitarMantenimiento(idAviso, token) {
  const respuesta = await pedir(`${API_URL}/admin/mantenimiento/${idAviso}/quitar`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) {
    throw errorDelBackend(datos);
  }
  return datos;
}