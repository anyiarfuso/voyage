import { useEffect, useState } from "react";
import { ActivityIndicator, Modal, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import Etiqueta from "./Etiqueta";
import { anularGasto, detalleGasto } from "../api";
import { avisarExito } from "../avisar";
import { pesos } from "../pantallas/GastosGrupo";
import { colores, fuentes, tono } from "../tema";

function fecha(iso) {
  const [anio, mes, dia] = iso.split("-");
  return `${dia}/${mes}/${anio}`;
}

export default function DetalleGasto({ idGrupo, idGasto, token, onCerrar, onAnulado, onSesionVencida }) {
  const [detalle, setDetalle] = useState(null);
  const [error, setError] = useState(null);
  const [confirmando, setConfirmando] = useState(false);
  const [anulando, setAnulando] = useState(false);

  useEffect(() => {
    if (idGasto == null) return;
    setDetalle(null);
    setError(null);
    setConfirmando(false);
    detalleGasto(idGrupo, idGasto, token)
      .then(setDetalle)
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e.mensaje)));
  }, [idGasto]);

  if (idGasto == null) {
    return null;
  }

  async function anular() {
    setAnulando(true);
    try {
      const resumen = await anularGasto(idGrupo, idGasto, token);
      avisarExito("Gasto anulado", `${detalle.descripcion} ya no cuenta para las cuentas del grupo.`);
      onAnulado(resumen);
      return;
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      setError(e.mensaje);
    }
    setAnulando(false);
    setConfirmando(false);
  }

  return (
    <Modal transparent animationType="slide" visible onRequestClose={onCerrar}>
      <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={onCerrar} />
      <View style={estilos.hoja}>
        <View style={estilos.manija} />
        {!detalle && !error && <ActivityIndicator style={{ margin: 24 }} color={colores.bordo} />}
        {!!error && <Text style={estilos.error}>{error}</Text>}
        {detalle && (
          <ScrollView>
            <View style={estilos.encabezado}>
              <View style={{ flex: 1 }}>
                <Text style={[estilos.titulo, detalle.estado === "Anulado" && estilos.tachado]} accessibilityRole="header">{detalle.descripcion}</Text>
                <Text style={estilos.subtitulo}>{detalle.categoria} · {fecha(detalle.fecha)} · pagó {detalle.pagador.split(" ")[0]}</Text>
              </View>
              <Text style={[estilos.monto, detalle.estado === "Anulado" && estilos.tachado]}>{pesos(detalle.monto)}</Text>
            </View>

            {detalle.estado === "Anulado" && (
              <View style={estilos.anulado}>
                <Etiqueta texto="Anulado" />
                {!!detalle.anulado_por && <Text style={estilos.textoAnulado}>por {detalle.anulado_por.split(" ")[0]}</Text>}
              </View>
            )}

            <Text style={estilos.seccion}>Cuánto le toca a cada uno</Text>
            <View style={estilos.tarjeta}>
              {detalle.participantes.map((p, i) => (
                <View key={p.id_usuario} style={[estilos.fila, i > 0 && estilos.separador]}>
                  <Text style={estilos.nombre}>{p.nombre_completo}</Text>
                  <Text style={estilos.parte}>{pesos(p.monto_asignado)}</Text>
                </View>
              ))}
            </View>

            {detalle.puede_anular && !confirmando && (
              <Pressable accessibilityRole="button" style={estilos.botonAnular} onPress={() => setConfirmando(true)}>
                <Feather name="x-circle" size={18} color={colores.error} />
                <Text style={estilos.textoAnular}>Anular gasto</Text>
              </Pressable>
            )}
            {confirmando && (
              <View style={estilos.confirmar}>
                <Text style={estilos.textoConfirmar}>
                  El gasto va a quedar tachado y deja de contar para los saldos y para "quién le debe a quién". No se puede deshacer.
                </Text>
                <View style={estilos.filaBotones}>
                  <Pressable accessibilityRole="button" style={estilos.botonCancelar} onPress={() => setConfirmando(false)} disabled={anulando}>
                    <Text style={estilos.textoCancelar}>Cancelar</Text>
                  </Pressable>
                  <Pressable accessibilityRole="button" style={[estilos.botonConfirmar, anulando && { opacity: 0.7 }]} onPress={anular} disabled={anulando}>
                    {anulando ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoConfirmarBoton}>Sí, anular</Text>}
                  </Pressable>
                </View>
              </View>
            )}
          </ScrollView>
        )}
      </View>
    </Modal>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: "rgba(40, 20, 15, 0.35)" },
  hoja: {
    width: "100%", maxWidth: 480, alignSelf: "center", maxHeight: "85%", backgroundColor: colores.fondo,
    borderTopLeftRadius: 24, borderTopRightRadius: 24, paddingHorizontal: 24, paddingTop: 10, paddingBottom: 28,
  },
  manija: { alignSelf: "center", width: 40, height: 4, borderRadius: 2, backgroundColor: colores.pista, marginBottom: 16 },
  encabezado: { flexDirection: "row", alignItems: "flex-start", gap: 12, marginBottom: 12 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 4 },
  monto: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  tachado: { textDecorationLine: "line-through", color: colores.textoSuave },
  anulado: { flexDirection: "row", alignItems: "center", gap: 8, marginBottom: 12 },
  textoAnulado: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  seccion: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.textoSuave, marginBottom: 6, marginTop: 6 },
  tarjeta: { backgroundColor: colores.tarjeta, borderRadius: 16, borderWidth: 1, borderColor: colores.borde, paddingHorizontal: 14, marginBottom: 16 },
  fila: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", paddingVertical: 12 },
  separador: { borderTopWidth: 1, borderTopColor: colores.borde },
  nombre: { fontFamily: fuentes.normal, fontSize: 14.5, color: colores.texto },
  parte: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  botonAnular: {
    flexDirection: "row", gap: 8, height: 48, borderRadius: 24, borderWidth: 1.5, borderColor: colores.error,
    alignItems: "center", justifyContent: "center",
  },
  textoAnular: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.error },
  confirmar: { padding: 14, borderRadius: 16, backgroundColor: tono("#f5d9cf"), gap: 12 },
  textoConfirmar: { fontFamily: fuentes.normal, fontSize: 13.5, lineHeight: 19, color: colores.texto },
  filaBotones: { flexDirection: "row", gap: 10 },
  botonCancelar: { flex: 1, height: 44, borderRadius: 22, borderWidth: 1.5, borderColor: colores.borde, alignItems: "center", justifyContent: "center", backgroundColor: colores.fondo },
  textoCancelar: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  botonConfirmar: { flex: 1, height: 44, borderRadius: 22, backgroundColor: colores.error, alignItems: "center", justifyContent: "center" },
  textoConfirmarBoton: { fontFamily: fuentes.negrita, fontSize: 14, color: tono("#fff") },
  error: { fontFamily: fuentes.normal, fontSize: 14, color: colores.error, padding: 12 },
});