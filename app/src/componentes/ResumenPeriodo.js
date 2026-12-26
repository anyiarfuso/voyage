import { StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { colores, fuentes, tono } from "../tema";

export default function ResumenPeriodo({ datos }) {
  const variacion = datos.variacion;
  return (
    <View style={estilos.tarjeta}>
      <Text style={estilos.titulo} accessibilityRole="header">Resumen del período</Text>
      <View style={estilos.numeros}>
        <View style={estilos.dato}>
          <Text style={estilos.valor}>{datos.canjes}</Text>
          <Text style={estilos.etiqueta}>Canjes</Text>
          {variacion !== null && (
            <Text style={[estilos.variacion, { color: variacion >= 0 ? tono("#3f6646") : colores.error }]}>
              {variacion > 0 ? "+" : ""}{variacion}% vs. período anterior
            </Text>
          )}
        </View>
        <View style={estilos.dato}>
          <Text style={estilos.valor}>{datos.clientes}</Text>
          <Text style={estilos.etiqueta}>Clientes distintos</Text>
        </View>
        <View style={estilos.dato}>
          <Text style={estilos.valor}>{datos.promos_activas}</Text>
          <Text style={estilos.etiqueta}>Promos activas hoy</Text>
        </View>
      </View>
      {datos.estrella ? (
        <View style={estilos.estrella}>
          <Feather name="star" size={15} color={colores.mostaza} />
          <Text style={estilos.textoEstrella} numberOfLines={2}>
            <Text style={{ fontFamily: fuentes.negrita }}>Promo estrella: </Text>
            {datos.estrella.titulo} · {datos.estrella.canjes} canjes ({datos.estrella.porcentaje}% del total)
          </Text>
        </View>
      ) : (
        <Text style={estilos.ayuda}>No hubo canjes en este período.</Text>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  tarjeta: { padding: 24, borderRadius: 20, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  titulo: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  ayuda: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 14 },
  numeros: { flexDirection: "row", gap: 10, marginTop: 14 },
  dato: { flex: 1, padding: 12, borderRadius: 14, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  valor: { fontFamily: fuentes.titulo, fontSize: 24, color: colores.texto },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 2 },
  variacion: { fontFamily: fuentes.negrita, fontSize: 11.5, marginTop: 4 },
  estrella: { flexDirection: "row", alignItems: "center", gap: 8, marginTop: 14 },
  textoEstrella: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, color: colores.texto },
});