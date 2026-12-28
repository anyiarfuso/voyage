import { useEffect, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { avisoMantenimiento } from "../api";
import { colores, fuentes } from "../tema";

const CADA_CUANTO = 5 * 60 * 1000;

export default function FranjaMantenimiento() {
  const [aviso, setAviso] = useState(null);
  const [oculto, setOculto] = useState(null);

  useEffect(() => {
    let activo = true;
    function buscar() {
      avisoMantenimiento().then((a) => activo && setAviso(a));
    }
    buscar();
    const intervalo = setInterval(buscar, CADA_CUANTO);
    return () => {
      activo = false;
      clearInterval(intervalo);
    };
  }, []);

  if (!aviso || oculto === aviso.id_aviso || new Date(aviso.hasta) <= new Date()) {
    return null;
  }

  return (
    <View style={estilos.franja} accessibilityRole="alert" accessibilityLiveRegion="polite">
      <Feather name="tool" size={16} color={colores.fondo} />
      <Text style={estilos.texto}>
        {aviso.mensaje}
        <Text style={estilos.hasta}>{`  ·  Aviso vigente hasta el ${aviso.hasta_texto}`}</Text>
      </Text>
      <Pressable accessibilityRole="button" accessibilityLabel="Ocultar aviso" hitSlop={10} onPress={() => setOculto(aviso.id_aviso)}>
        <Feather name="x" size={18} color={colores.fondo} />
      </Pressable>
    </View>
  );
}

const estilos = StyleSheet.create({
  franja: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 16, paddingVertical: 10, backgroundColor: colores.mostaza },
  texto: { flex: 1, fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.fondo },
  hasta: { fontFamily: fuentes.normal },
});