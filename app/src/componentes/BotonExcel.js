import { useState } from "react";
import { ActivityIndicator, Platform, Pressable, StyleSheet, Text } from "react-native";
import { Feather } from "@expo/vector-icons";

import { avisarExito, avisarInfo } from "../avisar";
import { colores, fuentes } from "../tema";

export default function BotonExcel({ obtener, nombre, deshabilitado, onError }) {
  const [bajando, setBajando] = useState(false);

  async function bajar() {
    if (Platform.OS !== "web") {
      avisarInfo("Excel", "Por ahora el Excel se descarga desde la versión web.");
      return;
    }
    setBajando(true);
    try {
      const blob = await obtener();
      const url = URL.createObjectURL(blob);
      const enlace = document.createElement("a");
      enlace.href = url;
      enlace.download = nombre;
      document.body.appendChild(enlace);
      enlace.click();
      enlace.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      avisarExito("Excel descargado", nombre);
    } catch (e) {
      onError(e);
    } finally {
      setBajando(false);
    }
  }

  const apagado = deshabilitado || bajando;
  return (
    <Pressable accessibilityRole="button" style={[estilos.boton, apagado && { opacity: 0.6 }]} disabled={apagado} onPress={bajar}>
      {bajando ? <ActivityIndicator size="small" color={colores.bordo} /> : <Feather name="grid" size={16} color={colores.bordo} />}
      <Text style={estilos.texto}>Excel</Text>
    </Pressable>
  );
}

const estilos = StyleSheet.create({
  boton: { flexDirection: "row", alignItems: "center", gap: 8, height: 46, paddingHorizontal: 16, borderRadius: 14, borderWidth: 1.5, borderColor: colores.bordo, backgroundColor: colores.tarjeta },
  texto: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
});