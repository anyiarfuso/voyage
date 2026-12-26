import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import HojaInferior from "./HojaInferior";
import { cancelarViaje, prepararCancelacion } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes, tono } from "../tema";

export default function HojaCancelarViaje({ visible, idItinerario, token, onCerrar, onCancelado, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [cancelando, setCancelando] = useState(false);

  function fallo(e) {
    onCerrar();
    if (e.codigo === "sesion") onSesionVencida(e.mensaje);
    else avisar("Cancelar viaje", e.mensaje);
  }

  useEffect(() => {
    if (!visible) {
      setDatos(null);
      return;
    }
    prepararCancelacion(idItinerario, token).then(setDatos).catch(fallo);
  }, [visible, idItinerario]);

  async function confirmar() {
    setCancelando(true);
    try {
      const resultado = await cancelarViaje(idItinerario, token);
      onCerrar();
      avisarExito("Viaje cancelado", resultado.mensaje);
      onCancelado();
    } catch (e) {
      fallo(e);
    } finally {
      setCancelando(false);
    }
  }

  return (
    <HojaInferior visible={visible && !!datos} onCerrar={onCerrar}>
      {!!datos && (
        <View>
          <View style={estilos.icono}>
            <Feather name="x-circle" size={26} color={colores.error} />
          </View>
          <Text style={estilos.titulo} accessibilityRole="header">¿Cancelar el viaje a {datos.titulo}?</Text>
          <Text style={estilos.texto}>{datos.confirmacion}.</Text>
          {!!datos.aviso_grupo && (
            <View style={estilos.aviso}>
              <Feather name="users" size={16} color={colores.textoSuave} />
              <Text style={estilos.textoAviso}>{datos.aviso_grupo}.</Text>
            </View>
          )}
          <Pressable accessibilityRole="button" style={[estilos.botonCancelar, cancelando && { opacity: 0.6 }]} disabled={cancelando} onPress={confirmar}>
            {cancelando ? <ActivityIndicator color={tono("#fff")} /> : <Text style={estilos.textoCancelar}>Cancelar viaje</Text>}
          </Pressable>
          <Pressable accessibilityRole="button" style={estilos.botonVolver} disabled={cancelando} onPress={onCerrar}>
            <Text style={estilos.textoVolver}>Volver</Text>
          </Pressable>
        </View>
      )}
    </HojaInferior>
  );
}

const estilos = StyleSheet.create({
  icono: { alignSelf: "center", width: 56, height: 56, borderRadius: 28, alignItems: "center", justifyContent: "center", backgroundColor: tono("#f3dcd6"), marginBottom: 14 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.texto, textAlign: "center" },
  texto: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave, textAlign: "center", marginTop: 8, lineHeight: 21 },
  aviso: { flexDirection: "row", alignItems: "center", gap: 8, marginTop: 16, padding: 12, borderRadius: 14, backgroundColor: colores.tarjeta },
  textoAviso: { flex: 1, fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto },
  botonCancelar: { height: 52, borderRadius: 16, backgroundColor: colores.error, alignItems: "center", justifyContent: "center", marginTop: 22 },
  textoCancelar: { fontFamily: fuentes.negrita, fontSize: 16, color: tono("#fff") },
  botonVolver: { height: 50, borderRadius: 16, borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center", marginTop: 10 },
  textoVolver: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.texto },
});