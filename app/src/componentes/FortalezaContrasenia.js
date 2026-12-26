import { StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { evaluarContrasenia } from "../fortaleza";
import { colores, fuentes } from "../tema";

export default function FortalezaContrasenia({ contrasenia, datosPersonales }) {
  const resultado = evaluarContrasenia(contrasenia, datosPersonales);
  if (!resultado) return null;
  const color = [colores.error, colores.error, colores.mostaza, colores.verde][resultado.nivel];
  return (
    <View style={estilos.caja} accessibilityLiveRegion="polite" aria-live="polite">
      <View style={estilos.fila}>
        <Feather name={resultado.nivel === 3 ? "shield" : "alert-circle"} size={14} color={color} />
        <Text style={estilos.titulo}>Qué tan difícil es de adivinar:</Text>
        <Text style={[estilos.nivel, { color }]}>{resultado.texto}</Text>
      </View>
      {!!resultado.consejo && <Text style={estilos.consejo}>{resultado.consejo}</Text>}
    </View>
  );
}

const estilos = StyleSheet.create({
  caja: { marginTop: 6, marginBottom: 10 },
  fila: { flexDirection: "row", alignItems: "center", gap: 6, flexWrap: "wrap" },
  titulo: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave },
  nivel: { fontFamily: fuentes.negrita, fontSize: 12.5 },
  consejo: { fontFamily: fuentes.normal, fontSize: 12, lineHeight: 17, color: colores.textoSuave, marginTop: 3 },
});