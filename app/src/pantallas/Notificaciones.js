import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Switch, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { cambiarNotificacion, obtenerNotificaciones } from "../api";
import { avisar } from "../avisar";
import { colores, fuentes } from "../tema";

export default function Notificaciones({ token, onVolver }) {
  const [tipos, setTipos] = useState(null);

  useEffect(() => {
    obtenerNotificaciones(token)
      .then(setTipos)
      .catch((e) => {
        avisar("Notificaciones", e.mensaje);
        onVolver();
      });
  }, [token]);

  async function cambiar(id_tipo, activa) {
    setTipos((actuales) => actuales.map((t) => (t.id_tipo === id_tipo ? { ...t, activa } : t)));
    try {
      await cambiarNotificacion(id_tipo, activa, token);
    } catch (e) {
      setTipos((actuales) => actuales.map((t) => (t.id_tipo === id_tipo ? { ...t, activa: !activa } : t)));
      avisar("Notificaciones", e.mensaje);
    }
  }

  if (!tipos) {
    return (
      <View style={{ flex: 1, justifyContent: "center" }}>
        <ActivityIndicator color={colores.bordo} />
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={estilos.contenido}>
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <View>
          <Text style={estilos.titulo} accessibilityRole="header">Notificaciones</Text>
          <Text style={estilos.subtitulo}>Elegí qué avisos recibir</Text>
        </View>
      </View>

      <View style={estilos.tarjeta}>
        {tipos.map((t, i) => (
          <View key={t.id_tipo} style={[estilos.fila, i < tipos.length - 1 && estilos.separador]}>
            <View style={{ flex: 1 }}>
              <Text style={estilos.nombre}>{t.nombre}</Text>
              {t.descripcion ? <Text style={estilos.descripcion}>{t.descripcion}</Text> : null}
            </View>
            <Switch
              value={t.activa}
              onValueChange={(valor) => cambiar(t.id_tipo, valor)}
              trackColor={{ false: colores.pista, true: colores.bordo }}
              thumbColor={colores.tarjeta}
              activeThumbColor={colores.tarjeta}
            />
          </View>
        ))}
      </View>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 24 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  tarjeta: {
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
    borderRadius: 18, paddingHorizontal: 16,
  },
  fila: { flexDirection: "row", alignItems: "center", gap: 12, paddingVertical: 14 },
  separador: { borderBottomWidth: 1, borderBottomColor: colores.borde },
  nombre: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  descripcion: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 2 },
});