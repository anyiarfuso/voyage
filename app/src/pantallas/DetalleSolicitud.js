import { createElement, useEffect, useState } from "react";
import { ActivityIndicator, Platform, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import MarcoAdmin from "../componentes/MarcoAdmin";
import Etiqueta from "../componentes/Etiqueta";
import { aprobarSolicitudAlta, rechazarSolicitudAlta, verSolicitudAlta } from "../api";
import { avisar, avisarExito } from "../avisar";
import { cuandoRecibida, periodoPlan, precioPlan } from "../formatoAdmin";
import { colores, fuentes, tono } from "../tema";

function Mapa({ latitud, longitud }) {
  if (Platform.OS !== "web") {
    return <View style={estilos.mapa} />;
  }
  const margen = 0.004;
  const caja = [longitud - margen, latitud - margen, longitud + margen, latitud + margen].join(",");
  return (
    <View style={estilos.mapa}>
      {createElement("iframe", {
        title: "Mapa del local",
        src: `https://www.openstreetmap.org/export/embed.html?bbox=${caja}&layer=mapnik&marker=${latitud},${longitud}`,
        style: { border: 0, width: "100%", height: "100%", borderRadius: 20 },
        referrerPolicy: "no-referrer",
        sandbox: "allow-scripts allow-same-origin",
      })}
    </View>
  );
}

function Dato({ etiqueta, valor, ultimo }) {
  return (
    <View style={[estilos.dato, ultimo && { borderBottomWidth: 0 }]}>
      <Text style={estilos.etiquetaDato}>{etiqueta}</Text>
      <Text style={estilos.valorDato}>{valor}</Text>
    </View>
  );
}

export default function DetalleSolicitud({ token, nombre, cuit, pendientes, onVolver, onSesionVencida, onIr }) {
  const [solicitud, setSolicitud] = useState(null);
  const [motivo, setMotivo] = useState("");
  const [error, setError] = useState(null);
  const [guardando, setGuardando] = useState(null);

  function fallo(e) {
    if (e.codigo === "sesion") {
      onSesionVencida(e.mensaje);
      return;
    }
    setError(e);
  }

  useEffect(() => {
    verSolicitudAlta(cuit, token).then(setSolicitud).catch(fallo);
  }, [cuit]);

  async function aprobar() {
    setError(null);
    setGuardando("aprobar");
    try {
      const respuesta = await aprobarSolicitudAlta(cuit, token);
      avisarExito(respuesta.mensaje, "La suscripción comercial quedó activa y le avisamos al comercio.");
      onVolver();
      return;
    } catch (e) {
      fallo(e);
    }
    setGuardando(null);
  }

  async function rechazar() {
    setError(null);
    if (!motivo.trim()) {
      setError({ codigo: "3.a.1.a", mensaje: "El motivo de rechazo es obligatorio" });
      return;
    }
    setGuardando("rechazar");
    try {
      const respuesta = await rechazarSolicitudAlta(cuit, motivo, token);
      if (respuesta.estado_pago === "Reintegrado") {
        avisarExito(respuesta.mensaje, "Le avisamos al comercio con el motivo.");
      } else {
        avisar("Reintegro pendiente", respuesta.mensaje);
      }
      onVolver();
      return;
    } catch (e) {
      fallo(e);
    }
    setGuardando(null);
  }

  if (!solicitud) {
    return (
      <MarcoAdmin nombre={nombre} actual="Solicitudes" pendientes={pendientes} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
        {error ? (
          <View style={estilos.error}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={estilos.textoError}>{error.mensaje}</Text>
          </View>
        ) : (
          <ActivityIndicator style={{ margin: 40 }} color={colores.bordo} />
        )}
      </MarcoAdmin>
    );
  }

  const pendiente = solicitud.estado_solicitud === "Pendiente de revisión";
  const plan = `${periodoPlan(solicitud.duracion)} · ${precioPlan(solicitud.precio)}`;
  const direccion = solicitud.direccion_fisica.includes(solicitud.nombre_ciudad)
    ? solicitud.direccion_fisica
    : `${solicitud.direccion_fisica}, ${solicitud.nombre_ciudad}`;

  return (
    <MarcoAdmin nombre={nombre} actual="Solicitudes" pendientes={pendientes} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
      <Pressable accessibilityRole="button" onPress={onVolver} hitSlop={8}>
        <Text style={estilos.migas}>Solicitudes › Altas comerciales</Text>
      </Pressable>
      <View style={estilos.filaTitulo}>
        <Text style={estilos.titulo} accessibilityRole="header">{solicitud.nombre_local}</Text>
        <Etiqueta texto={solicitud.estado_solicitud} />
      </View>
      <Text style={estilos.subtitulo}>
        {cuandoRecibida(solicitud.fecha_aceptacion_contrato)} · pago {solicitud.estado_pago.toLowerCase()} por Mercado Pago
      </Text>

      <View style={estilos.cuerpo}>
        <View style={estilos.tarjetaDatos}>
          <Text style={estilos.tituloSeccion}>Datos del comercio</Text>
          <Dato etiqueta="Razón social" valor={solicitud.razon_social} />
          <Dato etiqueta="CUIT" valor={solicitud.cuit} />
          <Dato etiqueta="Dirección del local" valor={direccion} />
          <Dato etiqueta="Categoría comercial" valor={solicitud.nombre_categoria_com} />
          <Dato etiqueta="Responsable" valor={[solicitud.responsable, solicitud.telefono].filter(Boolean).join(" · ")} />
          <Dato etiqueta="Correo para facturas" valor={solicitud.mail_facturacion} />
          <Dato etiqueta="Plan contratado" valor={plan} />
          <Dato etiqueta="Pago (Mercado Pago)" valor={solicitud.estado_pago} />
          <Dato etiqueta="Contrato comercial aceptado" valor={solicitud.acepta_contrato ? "Sí" : "No"} ultimo />
        </View>

        <View style={estilos.lateral}>
          <Mapa latitud={solicitud.latitud} longitud={solicitud.longitud} />

          <View style={estilos.tarjetaDecision}>
            <Text style={estilos.tituloSeccion}>Decisión</Text>

            {pendiente ? (
              <>
                <Pressable accessibilityRole="button" style={[estilos.botonPrimario, guardando && { opacity: 0.7 }]} onPress={aprobar} disabled={!!guardando}>
                  {guardando === "aprobar"
                    ? <ActivityIndicator color={colores.sobreBordo} />
                    : <Text style={estilos.textoPrimario}>Aprobar alta</Text>}
                </Pressable>

                <Text style={estilos.etiquetaMotivo}>Motivo del rechazo</Text>
                <TextInput accessibilityLabel="Obligatorio si rechazás la solicitud"
                  style={estilos.motivo}
                  value={motivo}
                  onChangeText={setMotivo}
                  placeholder="Obligatorio si rechazás la solicitud"
                  placeholderTextColor={colores.textoClaro}
                  multiline
                  maxLength={500}
                />

                {error && (
                  <View style={estilos.error}>
                    <Feather name="alert-triangle" size={18} color={colores.error} />
                    <Text style={estilos.textoError}>{error.mensaje}</Text>
                  </View>
                )}

                <Pressable accessibilityRole="button" style={[estilos.botonSecundario, guardando && { opacity: 0.7 }]} onPress={rechazar} disabled={!!guardando}>
                  {guardando === "rechazar"
                    ? <ActivityIndicator color={colores.error} />
                    : <Text style={estilos.textoSecundario}>Rechazar y reintegrar el pago</Text>}
                </Pressable>
              </>
            ) : (
              <View style={estilos.resultado}>
                <Etiqueta texto={solicitud.estado_solicitud} />
                {solicitud.motivo_rechazo && <Text style={estilos.textoMotivo}>Motivo: {solicitud.motivo_rechazo}</Text>}
              </View>
            )}
          </View>
        </View>
      </View>

      {pendiente && (
        <View style={estilos.nota}>
          <Feather name="info" size={16} color={colores.textoSuave} />
          <Text style={estilos.textoNota}>Al aprobar se activa la suscripción comercial y le avisamos al comercio por correo.</Text>
        </View>
      )}
    </MarcoAdmin>
  );
}

const estilos = StyleSheet.create({
  migas: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, textDecorationLine: "underline" },
  filaTitulo: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", columnGap: 16, rowGap: 6, marginTop: 6 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, lineHeight: 38, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, marginTop: 6, marginBottom: 26 },
  cuerpo: { flexDirection: "row", flexWrap: "wrap", gap: 32, alignItems: "flex-start" },
  tarjetaDatos: { flexGrow: 3, flexShrink: 1, flexBasis: 420, padding: 24, backgroundColor: colores.tarjeta, borderRadius: 20, borderWidth: 1, borderColor: colores.borde },
  tituloSeccion: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto, marginBottom: 10 },
  dato: { flexDirection: "row", justifyContent: "space-between", gap: 20, paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: colores.segmento },
  etiquetaDato: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  valorDato: { flexShrink: 1, fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto, textAlign: "right" },
  lateral: { flexGrow: 1, flexShrink: 1, flexBasis: 360, gap: 20 },
  mapa: { height: 210, borderRadius: 20, overflow: "hidden", backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  tarjetaDecision: { padding: 24, backgroundColor: colores.tarjeta, borderRadius: 20, borderWidth: 1, borderColor: colores.borde },
  botonPrimario: { height: 46, borderRadius: 23, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  etiquetaMotivo: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 18, marginBottom: 6 },
  motivo: {
    minHeight: 72, padding: 14, borderRadius: 12, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.fondo,
    fontFamily: fuentes.normal, fontSize: 14, color: colores.texto, textAlignVertical: "top", outlineStyle: "none", marginBottom: 14,
  },
  botonSecundario: {
    height: 42, borderRadius: 21, borderWidth: 2, borderColor: colores.error, alignItems: "center", justifyContent: "center",
  },
  textoSecundario: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.error },
  error: { flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginBottom: 14 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  resultado: { gap: 10 },
  textoMotivo: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  nota: { flexDirection: "row", alignItems: "center", gap: 10, marginTop: 20, marginLeft: 4 },
  textoNota: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
});