import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import Paginador from "./Paginador";
import { bandejaNotificaciones, marcarNotificacionLeida, marcarTodasLeidas } from "../api";
import { colores, fuentes } from "../tema";

const DIAS = ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"];

function grupo(fecha, hoy) {
  const inicioHoy = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate());
  if (fecha >= inicioHoy) return "HOY";
  if (fecha >= new Date(inicioHoy.getTime() - 6 * 86400000)) return "ESTA SEMANA";
  return "ANTERIORES";
}

function hora(fecha, seccion) {
  if (seccion === "HOY") return fecha.toLocaleTimeString("es-AR", { hour: "2-digit", minute: "2-digit" });
  if (seccion === "ESTA SEMANA") return DIAS[fecha.getDay()];
  return fecha.toLocaleDateString("es-AR", { day: "2-digit", month: "2-digit" });
}

export default function ListaNotificaciones({ token, onSesionVencida, onCambio, compacta, onAbrir }) {
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);

  function manejarError(e) {
    if (e.codigo === "sesion") onSesionVencida?.(e.mensaje);
    else setError(e.mensaje);
  }

  useEffect(() => {
    bandejaNotificaciones(pagina, token).then(setDatos).catch(manejarError);
  }, [pagina]);

    async function leer(n) {
    if (!n.leida) {
      try {
        const respuesta = await marcarNotificacionLeida(n.id_notificacion, token);
        setDatos((actual) => ({
          ...actual,
          no_leidas: respuesta.no_leidas,
          notificaciones: actual.notificaciones.map((x) => (x.id_notificacion === n.id_notificacion ? { ...x, leida: true } : x)),
        }));
        onCambio?.(respuesta.no_leidas);
      } catch (e) {
        manejarError(e);
        return;
      }
    }
    if (n.destino) onAbrir?.(n.destino);
  }

  async function leerTodas() {
    try {
      const respuesta = await marcarTodasLeidas(token);
      setDatos((actual) => ({ ...actual, no_leidas: 0, notificaciones: actual.notificaciones.map((x) => ({ ...x, leida: true })) }));
      onCambio?.(respuesta.no_leidas);
    } catch (e) {
      manejarError(e);
    }
  }

  if (error) return <Text style={estilos.error}>{error}</Text>;
  if (!datos) return <ActivityIndicator style={{ margin: 24 }} color={colores.bordo} />;

  const hoy = new Date();
  let seccionAnterior = null;

  return (
    <View>
      <View style={estilos.cabecera}>
        <Text style={estilos.sinLeer}>{datos.no_leidas === 1 ? "1 sin leer" : `${datos.no_leidas} sin leer`}</Text>
        {datos.no_leidas > 0 && (
          <Pressable accessibilityRole="button" onPress={leerTodas} hitSlop={8}>
            <Text style={estilos.marcar}>Marcar leídas</Text>
          </Pressable>
        )}
      </View>

      {datos.notificaciones.length === 0 && <Text style={estilos.vacio}>No tenés notificaciones.</Text>}

      {datos.notificaciones.map((n) => {
        const fecha = new Date(n.fecha_hora);
        const seccion = grupo(fecha, hoy);
        const titulo = seccion !== seccionAnterior ? seccion : null;
        seccionAnterior = seccion;
        return (
          <View key={n.id_notificacion}>
            {titulo && <Text style={estilos.seccion}>{titulo}</Text>}
            <Pressable accessibilityRole="button" style={[estilos.item, compacta && estilos.itemCompacto, !n.leida && estilos.noLeida]} onPress={() => leer(n)}>
              <View style={[estilos.punto, n.leida && { backgroundColor: "transparent" }]} />
              <View style={{ flex: 1 }}>
                <View style={estilos.filaTitulo}>
                  <Text style={[estilos.titulo, n.leida && { fontFamily: fuentes.normal }]} numberOfLines={2}>{n.titulo}</Text>
                  <Text style={estilos.hora}>{hora(fecha, seccion)}</Text>
                </View>
                <Text style={estilos.mensaje}>{n.mensaje}</Text>
              </View>
                {!!n.destino && !!onAbrir && <Feather name="chevron-right" size={18} color={colores.textoSuave} style={{ alignSelf: "center" }} />}
            </Pressable>
          </View>
        );
      })}

      <Paginador pagina={datos.pagina} paginas={datos.paginas} total={datos.total} porPagina={datos.por_pagina} onCambiar={setPagina} />
    </View>
  );
}

const estilos = StyleSheet.create({
  cabecera: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 8 },
  sinLeer: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  marcar: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo, textDecorationLine: "underline" },
  seccion: { fontFamily: fuentes.negrita, fontSize: 11, letterSpacing: 0.8, color: colores.textoSuave, marginTop: 14, marginBottom: 6 },
  item: {
    flexDirection: "row", gap: 10, padding: 14, marginBottom: 8, borderRadius: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  itemCompacto: { padding: 12, marginBottom: 6 },
  noLeida: { borderColor: colores.bordo },
  punto: { width: 8, height: 8, borderRadius: 4, backgroundColor: colores.bordo, marginTop: 6 },
  filaTitulo: { flexDirection: "row", gap: 8, alignItems: "flex-start" },
  titulo: { flex: 1, fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  hora: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  mensaje: { fontFamily: fuentes.normal, fontSize: 13, lineHeight: 18, color: colores.textoSuave, marginTop: 3 },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, textAlign: "center", paddingVertical: 24 },
  error: { fontFamily: fuentes.normal, fontSize: 14, color: colores.error, padding: 12 },
});