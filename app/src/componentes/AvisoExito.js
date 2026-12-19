import { useEffect, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import { registrarAviso } from "../avisar";
import { colores, fuentes } from "../tema";

const VERDE = "#4f7a55";

export default function AvisoExito() {
  const [aviso, setAviso] = useState(null);

  useEffect(() => {
    registrarAviso(setAviso);
    return () => registrarAviso(null);
  }, []);

  useEffect(() => {
    if (!aviso) return;
    const temporizador = setTimeout(() => setAviso(null), 4000);
    return () => clearTimeout(temporizador);
  }, [aviso]);

  if (!aviso) return null;

  return (
    <View style={estilos.contenedor} pointerEvents="box-none">
      <View style={estilos.caja}>
        <Feather name="check-circle" size={18} color={VERDE} />
        <View style={estilos.textos}>
          <Text style={estilos.titulo}>{aviso.titulo}</Text>
          {!!aviso.mensaje && <Text style={estilos.mensaje}>{aviso.mensaje}</Text>}
        </View>
        <Pressable onPress={() => setAviso(null)} hitSlop={10}>
          <Feather name="x" size={18} color={colores.textoSuave} />
        </Pressable>
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  contenedor: { position: "absolute", top: 16, left: 16, right: 16, alignItems: "center", zIndex: 100 },
  caja: {
    width: "100%",
    maxWidth: 480,
    flexDirection: "row",
    alignItems: "flex-start",
    gap: 10,
    backgroundColor: "#dce8d3",
    borderRadius: 14,
    padding: 14,
    shadowColor: "#000",
    shadowOpacity: 0.12,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 2 },
    elevation: 4,
  },
  textos: { flex: 1, gap: 2 },
  titulo: { fontFamily: fuentes.negrita, fontSize: 14, color: VERDE },
  mensaje: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
});