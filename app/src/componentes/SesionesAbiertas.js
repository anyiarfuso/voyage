import { useEffect, useState } from "react";
import { ActivityIndicator, Modal, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { cerrarOtrasSesiones, cerrarSesionAbierta, sesionesAbiertas } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes } from "../tema";

function hace(iso) {
  const minutos = Math.max(0, Math.floor((Date.now() - new Date(iso).getTime()) / 60000));
  if (minutos < 2) return "ahora";
  if (minutos < 60) return `hace ${minutos} min`;
  const horas = Math.floor(minutos / 60);
  if (horas < 24) return `hace ${horas} h`;
  const dias = Math.floor(horas / 24);
  return `hace ${dias} ${dias === 1 ? "día" : "días"}`;
}

function fecha(iso) {
  return new Date(iso).toLocaleString("es-AR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
}

function icono(dispositivo) {
  return /Android|iPhone|iPad|App Voyage/.test(dispositivo) ? "smartphone" : "monitor";
}

export default function SesionesAbiertas({ token, onCerrar, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [ocupado, setOcupado] = useState(null);

  function fallo(e) {
    if (e.codigo === "sesion") onSesionVencida(e.mensaje);
    else avisar("Sesiones abiertas", e.mensaje);
  }

  useEffect(() => {
    sesionesAbiertas(token).then(setDatos).catch(fallo);
  }, [token]);

  function cerrarUna(s) {
    setOcupado(s.id_sesion);
    cerrarSesionAbierta(s.id_sesion, token)
      .then((d) => {
        setDatos(d);
        avisarExito("Sesión cerrada", s.dispositivo);
      })
      .catch(fallo)
      .finally(() => setOcupado(null));
  }

  function cerrarOtras() {
    setOcupado("todas");
    cerrarOtrasSesiones(token)
      .then((d) => {
        setDatos(d);
        avisarExito("Listo", d.mensaje);
      })
      .catch(fallo)
      .finally(() => setOcupado(null));
  }

  return (
    <Modal transparent animationType="fade" visible onRequestClose={onCerrar}>
      <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={onCerrar} />
      <View style={estilos.contenedor} pointerEvents="box-none">
        <View style={estilos.tarjeta}>
          <View style={estilos.encabezado}>
            <View style={estilos.iconoTitulo}>
              <Feather name="shield" size={18} color={colores.bordo} />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={estilos.titulo} accessibilityRole="header">Sesiones abiertas</Text>
              <Text style={estilos.subtitulo}>Dispositivos donde tu cuenta está iniciada</Text>
            </View>
            <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={onCerrar} hitSlop={10}>
              <Feather name="x" size={22} color={colores.textoSuave} />
            </Pressable>
          </View>

          {!datos && <ActivityIndicator style={{ margin: 24 }} color={colores.bordo} />}

          {datos && (
            <ScrollView>
              {datos.sesiones.length === 0 && (
                <Text style={estilos.vacio}>No hay sesiones registradas. Las que inicies a partir de ahora van a aparecer acá.</Text>
              )}
              {datos.sesiones.map((s) => (
                <View key={s.id_sesion} style={[estilos.sesion, s.actual && estilos.sesionActual]}>
                  <View style={estilos.icono}>
                    <Feather name={icono(s.dispositivo)} size={18} color={colores.bordo} />
                  </View>
                  <View style={{ flex: 1 }}>
                    <View style={estilos.filaNombre}>
                      <Text style={estilos.dispositivo}>{s.dispositivo}</Text>
                      {s.actual && (
                        <View style={estilos.pildora}>
                          <Text style={estilos.textoPildora}>Esta sesión</Text>
                        </View>
                      )}
                    </View>
                    <Text style={estilos.detalle}>
                      {s.actual ? "Activa ahora" : `Último uso ${hace(s.ultimo_uso)}`} · Inició el {fecha(s.inicio)}
                    </Text>
                    <Text style={estilos.detalle}>IP {s.ip}</Text>
                  </View>
                  {!s.actual && (
                    <Pressable accessibilityRole="button" accessibilityLabel={`Cerrar la sesión de ${s.dispositivo}`}
                      style={[estilos.botonChico, ocupado && { opacity: 0.6 }]} disabled={!!ocupado} onPress={() => cerrarUna(s)}>
                      {ocupado === s.id_sesion ? <ActivityIndicator size="small" color={colores.error} /> : <Text style={estilos.textoChico}>Cerrar</Text>}
                    </Pressable>
                  )}
                </View>
              ))}

              <Pressable accessibilityRole="button" style={[estilos.boton, (!datos.otras || ocupado) && { opacity: 0.5 }]}
                disabled={!datos.otras || !!ocupado} onPress={cerrarOtras}>
                {ocupado === "todas" ? <ActivityIndicator size="small" color={colores.sobreBordo} /> : <Feather name="log-out" size={16} color={colores.sobreBordo} />}
                <Text style={estilos.textoBoton}>Cerrar sesión en todos los demás</Text>
              </Pressable>
              <Text style={estilos.nota}>
                Si ves un dispositivo que no reconocés, cerrá esa sesión y cambiá tu contraseña. La IP se muestra incompleta para cuidar tu privacidad.
              </Text>
            </ScrollView>
          )}
        </View>
      </View>
    </Modal>
  );
}

const estilos = StyleSheet.create({
  fondo: { ...StyleSheet.absoluteFillObject, backgroundColor: "rgba(40, 20, 15, 0.35)" },
  contenedor: { flex: 1, alignItems: "center", justifyContent: "center", padding: 16 },
  tarjeta: { width: "100%", maxWidth: 560, maxHeight: "88%", padding: 22, borderRadius: 22, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 16 },
  iconoTitulo: { width: 36, height: 36, borderRadius: 10, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  titulo: { fontFamily: fuentes.titulo, fontSize: 21, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, marginVertical: 12 },
  sesion: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 10 },
  sesionActual: { borderColor: colores.bordo },
  icono: { width: 38, height: 38, borderRadius: 11, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  filaNombre: { flexDirection: "row", alignItems: "center", gap: 8, flexWrap: "wrap" },
  dispositivo: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  pildora: { paddingHorizontal: 8, paddingVertical: 2, borderRadius: 10, backgroundColor: colores.bordo },
  textoPildora: { fontFamily: fuentes.negrita, fontSize: 11, color: colores.sobreBordo },
  detalle: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 3 },
  botonChico: { minWidth: 74, height: 36, paddingHorizontal: 12, borderRadius: 10, borderWidth: 1.5, borderColor: colores.error, alignItems: "center", justifyContent: "center" },
  textoChico: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.error },
  boton: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, height: 48, borderRadius: 14, backgroundColor: colores.bordo, marginTop: 6 },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  nota: { fontFamily: fuentes.normal, fontSize: 12, lineHeight: 17, color: colores.textoSuave, marginTop: 12 },
});