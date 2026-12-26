import { useState } from "react";
import { Modal, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { AYUDA } from "../textosAyuda";
import { colores, fuentes } from "../tema";

export default function AyudaPantalla({ tema }) {
  const [abierta, setAbierta] = useState(false);
  const ayuda = AYUDA[tema];
  if (!ayuda) return null;

  return (
    <>
      <Pressable accessibilityRole="button" accessibilityLabel={`Ayuda: ${ayuda.titulo}`} style={estilos.boton} onPress={() => setAbierta(true)} hitSlop={8}>
        <Feather name="help-circle" size={18} color={colores.textoSuave} />
      </Pressable>
      {abierta && (
        <Modal transparent animationType="fade" visible onRequestClose={() => setAbierta(false)}>
          <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={() => setAbierta(false)} />
          <View style={estilos.contenedor} pointerEvents="box-none">
            <View style={estilos.tarjeta}>
              <View style={estilos.encabezado}>
                <View style={estilos.icono}>
                  <Feather name="help-circle" size={18} color={colores.bordo} />
                </View>
                <Text style={estilos.titulo} accessibilityRole="header">{ayuda.titulo}</Text>
                <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={() => setAbierta(false)} hitSlop={10}>
                  <Feather name="x" size={22} color={colores.textoSuave} />
                </Pressable>
              </View>
              <ScrollView>
                {ayuda.secciones.map((s) => (
                  <View key={s.pregunta} style={estilos.seccion}>
                    <Text style={estilos.pregunta}>{s.pregunta}</Text>
                    <Text style={estilos.respuesta}>{s.respuesta}</Text>
                  </View>
                ))}
              </ScrollView>
            </View>
          </View>
        </Modal>
      )}
    </>
  );
}

const estilos = StyleSheet.create({
  boton: { width: 32, height: 32, borderRadius: 16, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta },
  fondo: { ...StyleSheet.absoluteFillObject, backgroundColor: "rgba(40, 20, 15, 0.35)" },
  contenedor: { flex: 1, alignItems: "center", justifyContent: "center", padding: 16 },
  tarjeta: { width: "100%", maxWidth: 560, maxHeight: "85%", padding: 24, borderRadius: 22, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 14 },
  icono: { width: 36, height: 36, borderRadius: 10, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  titulo: { flex: 1, fontFamily: fuentes.titulo, fontSize: 21, color: colores.texto },
  seccion: { paddingVertical: 12, borderTopWidth: 1, borderTopColor: colores.borde },
  pregunta: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto, marginBottom: 4 },
  respuesta: { fontFamily: fuentes.normal, fontSize: 14, lineHeight: 21, color: colores.textoSuave },
});