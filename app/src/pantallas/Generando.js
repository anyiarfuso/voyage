import { useEffect, useRef, useState } from "react";
import { ActivityIndicator, Animated, StyleSheet, Text, View } from "react-native";
import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";

import { colores, fuentes } from "../tema";

const ETAPAS = [
  "Buscando lugares según tus intereses",
  "Optimizando el recorrido de cada día",
];
const SEGUNDOS_POR_ETAPA = 8;

export default function Generando({ ciudad, fechas }) {
  const [etapa, setEtapa] = useState(0);
  const pulso = useRef(new Animated.Value(0)).current;

  // los círculos "respiran" mientras se espera
  useEffect(() => {
    const animacion = Animated.loop(
      Animated.sequence([
        Animated.timing(pulso, { toValue: 1, duration: 1200, useNativeDriver: true }),
        Animated.timing(pulso, { toValue: 0, duration: 1200, useNativeDriver: true }),
      ])
    );
    animacion.start();
    return () => animacion.stop();
  }, []);

  // el backend no avisa en qué etapa está: pasamos a la segunda después de unos segundos
  useEffect(() => {
    const reloj = setTimeout(() => setEtapa(1), SEGUNDOS_POR_ETAPA * 1000);
    return () => clearTimeout(reloj);
  }, []);

  const escala = pulso.interpolate({ inputRange: [0, 1], outputRange: [0.96, 1.04] });

  return (
    <View style={estilos.pantalla}>
      <Animated.View style={[estilos.circulo, estilos.circulo1, { transform: [{ scale: escala }] }]}>
        <View style={[estilos.circulo, estilos.circulo2]}>
          <View style={[estilos.circulo, estilos.circulo3]}>
            <View style={[estilos.circulo, estilos.centro]}>
              <MaterialCommunityIcons name="star-four-points-outline" size={30} color={colores.bordo} />
            </View>
          </View>
        </View>
      </Animated.View>

      <Text style={estilos.titulo} accessibilityRole="header">Armando tu itinerario</Text>
      <Text style={estilos.subtitulo}>{ciudad} · {fechas}</Text>

      <View style={estilos.lista}>
        {ETAPAS.map((texto, i) => (
          <View key={texto} style={estilos.etapa}>
            <Indicador estado={i < etapa ? "hecho" : i === etapa ? "actual" : "pendiente"} />
            <Text style={estilos.textoEtapa}>{texto}</Text>
          </View>
        ))}
      </View>
    </View>
  );
}

function Indicador({ estado }) {
  if (estado === "hecho") {
    return (
      <View style={[estilos.indicador, estilos.indicadorHecho]}>
        <Feather name="check" size={15} color={colores.bordo} />
      </View>
    );
  }
  if (estado === "actual") {
    return (
      <View style={estilos.indicador}>
        <ActivityIndicator size="small" color={colores.sobreBordo} />
      </View>
    );
  }
  return <View style={estilos.indicador} />;
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center", paddingHorizontal: 34 },
  circulo: { alignItems: "center", justifyContent: "center" },
  circulo1: { width: 236, height: 236, borderRadius: 118, backgroundColor: "rgba(226,213,181,0.10)" },
  circulo2: { width: 176, height: 176, borderRadius: 88, backgroundColor: "rgba(226,213,181,0.18)" },
  circulo3: { width: 116, height: 116, borderRadius: 58, backgroundColor: "rgba(226,213,181,0.35)" },
  centro: { width: 72, height: 72, borderRadius: 36, backgroundColor: colores.sobreBordo },
  titulo: { fontFamily: fuentes.titulo, fontSize: 24, color: colores.sobreBordo, marginTop: 56 },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 14.5, color: "#d8c3aa", marginTop: 10 },
  lista: { alignSelf: "stretch", marginTop: 36, gap: 26 },
  etapa: { flexDirection: "row", alignItems: "center", gap: 12 },
  indicador: {
    width: 26, height: 26, borderRadius: 13, borderWidth: 1.5, borderColor: "rgba(226,213,181,0.45)",
    alignItems: "center", justifyContent: "center",
  },
  indicadorHecho: { backgroundColor: colores.sobreBordo, borderColor: colores.sobreBordo },
  textoEtapa: { flex: 1, fontFamily: fuentes.normal, fontSize: 14.5, color: colores.sobreBordo },
});