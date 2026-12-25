import { Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { colores, fuentes } from "../tema";

export default function Paginador({ pagina, paginas, total, porPagina, onCambiar }) {
  if (!total) {
    return null;
  }
  const desde = (pagina - 1) * porPagina + 1;
  const hasta = Math.min(pagina * porPagina, total);
  const primera = pagina <= 1;
  const ultima = pagina >= paginas;
  return (
    <View style={estilos.fila}>
      <Text style={estilos.texto}>Mostrando {desde}–{hasta} de {total}</Text>
      {paginas > 1 && (
        <View style={estilos.botones}>
          <Pressable accessibilityRole="button" accessibilityLabel="Página anterior" style={[estilos.boton, primera && estilos.desactivado]} onPress={() => onCambiar(pagina - 1)} disabled={primera}>
            <Feather name="chevron-left" size={18} color={colores.texto} />
          </Pressable>
          <Text style={estilos.pagina}>Página {pagina} de {paginas}</Text>
          <Pressable accessibilityRole="button" accessibilityLabel="Página siguiente" style={[estilos.boton, ultima && estilos.desactivado]} onPress={() => onCambiar(pagina + 1)} disabled={ultima}>
            <Feather name="chevron-right" size={18} color={colores.texto} />
          </Pressable>
        </View>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  fila: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", justifyContent: "space-between", gap: 12, paddingTop: 12, paddingBottom: 4 },
  texto: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  botones: { flexDirection: "row", alignItems: "center", gap: 10 },
  boton: {
    width: 34, height: 34, borderRadius: 17, alignItems: "center", justifyContent: "center",
    backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde,
  },
  desactivado: { opacity: 0.35 },
  pagina: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto },
});