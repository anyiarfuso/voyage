
import { StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { colores, fuentes } from "../tema";

export default function MapaCalor() {
  return (
    <View style={estilos.caja}>
      <Feather name="map" size={28} color={colores.textoSuave} />
      <Text style={estilos.texto}>El mapa se ve en la versión web.</Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  caja: { flex: 1, alignItems: "center", justifyContent: "center", gap: 8, borderRadius: 14, backgroundColor: colores.segmento },
  texto: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
});