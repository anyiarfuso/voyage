import { StyleSheet, Text, View } from "react-native";

import { colores, fuentes } from "../tema";

const TONOS = {
  verde: { fondo: "#dce8d3", texto: "#4f7a55" },
  rojo: { fondo: "#f5d9cf", texto: colores.error },
  amarillo: { fondo: "#f3e3b5", texto: "#7a5a12" },
  gris: { fondo: colores.segmento, texto: colores.textoSuave },
};

const TONO_POR_ESTADO = {
  "Aprobado": "verde",
  "Aprobada": "verde",
  "Reintegrado": "gris",
  "Reintegro pendiente": "rojo",
  "Pendiente de revisión": "amarillo",
  "Rechazada": "rojo",
  "Utilizado": "verde",
  "Pendiente": "amarillo",
  "Expirado": "gris",
  "En votación": "amarillo",
  "Pausada": "rojo",
  "Finalizada": "gris",
  "Anulado": "gris",
};

export default function Etiqueta({ texto, estado }) {
  const tono = TONOS[TONO_POR_ESTADO[estado || texto] || "gris"];
  return (
    <View style={[estilos.etiqueta, { backgroundColor: tono.fondo }]}>
      <Text style={[estilos.texto, { color: tono.texto }]}>{texto}</Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  etiqueta: { alignSelf: "flex-start", paddingHorizontal: 10, paddingVertical: 4, borderRadius: 10 },
  texto: { fontFamily: fuentes.negrita, fontSize: 12 },
});