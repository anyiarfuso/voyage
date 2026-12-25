import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import ListaNotificaciones from "../componentes/ListaNotificaciones";
import { colores, fuentes } from "../tema";

export default function BandejaNotificaciones({ token, onVolver, onConfigurar, onDestino, onSesionVencida }) {
  return (
    <ScrollView style={estilos.pantalla} contentContainerStyle={estilos.contenido}>
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <Text style={estilos.titulo} accessibilityRole="header">Notificaciones</Text>
        <Pressable accessibilityRole="button" style={[estilos.botonRedondo, { marginLeft: "auto" }]} onPress={onConfigurar} accessibilityLabel="Configurar notificaciones">
          <Feather name="settings" size={18} color={colores.texto} />
        </Pressable>
      </View>
      <ListaNotificaciones token={token} onSesionVencida={onSesionVencida} onAbrir={onDestino} />
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 18 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 24, color: colores.texto },
});