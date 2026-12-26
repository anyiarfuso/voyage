import { useEffect, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import { registrarAviso } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const ESTILO_POR_TIPO = {
  exito: { fondo: tono("#dce8d3"), color: tono("#3f6646"), icono: "check-circle", segundos: 4 },
  error: { fondo: tono("#f5d9cf"), color: colores.error, icono: "alert-triangle", segundos: 6 },
  info: { fondo: colores.tarjeta, color: colores.bordo, icono: "info", segundos: 4 },
};

export default function Aviso() {
  const [aviso, setAviso] = useState(null);

  useEffect(() => {
    registrarAviso(setAviso);
    return () => registrarAviso(null);
  }, []);

  useEffect(() => {
    if (!aviso) return;
    const temporizador = setTimeout(() => setAviso(null), ESTILO_POR_TIPO[aviso.tipo].segundos * 1000);
    return () => clearTimeout(temporizador);
  }, [aviso]);

  if (!aviso) return null;
  const estilo = ESTILO_POR_TIPO[aviso.tipo];

  return (
    <View style={estilos.contenedor} pointerEvents="box-none">
      <View style={[estilos.caja, { backgroundColor: estilo.fondo }]} role={aviso.tipo === "error" ? "alert" : "status"} aria-live={aviso.tipo === "error" ? "assertive" : "polite"}>
        <Feather name={estilo.icono} size={18} color={estilo.color} />
        <View style={estilos.textos}>
          <Text style={[estilos.titulo, { color: estilo.color }]} accessibilityRole="header">{aviso.titulo}</Text>
          {!!aviso.mensaje && <Text style={estilos.mensaje}>{aviso.mensaje}</Text>}
        </View>
        <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={() => setAviso(null)} hitSlop={10}>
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
    borderRadius: 14,
    padding: 14,
    shadowColor: "#000",
    shadowOpacity: 0.12,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 2 },
    elevation: 4,
  },
  textos: { flex: 1, gap: 2 },
  titulo: { fontFamily: fuentes.negrita, fontSize: 14 },
  mensaje: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
});