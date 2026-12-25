import { KeyboardAvoidingView, Modal, Platform, Pressable, StyleSheet, View } from "react-native";

import { colores } from "../tema";

export default function HojaInferior({ visible, onCerrar, children }) {
  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onCerrar}>
      <KeyboardAvoidingView style={estilos.contenedor} behavior={Platform.OS === "ios" ? "padding" : undefined}>
        <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={onCerrar} />
        <View style={estilos.hoja}>
          <View style={estilos.manija} />
          {children}
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}

const estilos = StyleSheet.create({
  contenedor: { flex: 1, justifyContent: "flex-end" },
  fondo: { ...StyleSheet.absoluteFillObject, backgroundColor: "rgba(42,19,20,0.45)" },
  hoja: {
    backgroundColor: colores.fondo, borderTopLeftRadius: 28, borderTopRightRadius: 28,
    paddingHorizontal: 24, paddingTop: 10, paddingBottom: 32,
  },
  manija: { alignSelf: "center", width: 48, height: 5, borderRadius: 3, backgroundColor: colores.pista, marginBottom: 16 },
});