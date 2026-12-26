import { Platform, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { useTema } from "../apariencia";
import { colores, fuentes } from "../tema";

const OPCIONES = [
  { clave: "claro", titulo: "Claro", icono: "sun" },
  { clave: "oscuro", titulo: "Oscuro", icono: "moon" },
  { clave: "automatico", titulo: "Automático", icono: "monitor" },
];

export default function SelectorTema({ compacto }) {
  const { preferencia, cambiar } = useTema();
  if (Platform.OS !== "web") return null;
  return (
    <View>
      {compacto && <Text style={estilos.etiqueta}>Apariencia</Text>}
      <View style={estilos.grupo} accessibilityRole="radiogroup" accessibilityLabel="Apariencia">
        {OPCIONES.map((o) => {
          const activo = preferencia === o.clave;
          return (
            <Pressable
              key={o.clave}
              accessibilityRole="radio"
              accessibilityState={{ checked: activo }}
              accessibilityLabel={o.titulo}
              style={[estilos.opcion, compacto && estilos.opcionCompacta, activo && estilos.opcionActiva]}
              onPress={() => cambiar(o.clave)}
            >
              <Feather name={o.icono} size={15} color={activo ? colores.sobreBordo : colores.textoSuave} />
              {!compacto && <Text style={[estilos.texto, activo && estilos.textoActivo]}>{o.titulo}</Text>}
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  etiqueta: { fontFamily: fuentes.negrita, fontSize: 10, letterSpacing: 1, color: colores.textoSuave, marginBottom: 6, marginLeft: 4, textTransform: "uppercase" },
  grupo: { flexDirection: "row", gap: 4, padding: 4, borderRadius: 12, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  opcion: { flex: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, height: 36, borderRadius: 9 },
  opcionCompacta: { height: 32 },
  opcionActiva: { backgroundColor: colores.bordo },
  texto: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto },
  textoActivo: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
});