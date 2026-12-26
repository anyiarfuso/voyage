import { StyleSheet, Text, View } from "react-native";

import { colores, fuentes, tono } from "../tema";

const TONOS = {
  verde: { fondo: tono("#dce8d3"), texto: tono("#3f6646") },
  rojo: { fondo: tono("#f5d9cf"), texto: colores.error },
  amarillo: { fondo: tono("#f3e3b5"), texto: tono("#7a5a12") },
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