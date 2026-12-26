import { StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { colores, fuentes, tono } from "../tema";

const COLORES = [tono("#5c1a1b"), tono("#c98a1b"), tono("#7d8f5a"), tono("#9c8f7a"), tono("#3f5f7a")];
const ICONOS = { Cultura: "book-open", "Gastronomía": "coffee", "Vida nocturna": "moon", Naturaleza: "sun" };

export default function PerfilesViajeros({ perfiles }) {
  if (!perfiles) return null;
  const { segmentos } = perfiles;
  return (
    <View style={estilos.tarjeta}>
      <View style={estilos.cabecera}>
        <View style={{ flexShrink: 1 }}>
          <Text style={estilos.titulo} accessibilityRole="header">Perfiles de viajeros</Text>
          <Text style={estilos.detalle}>
            {segmentos.length
              ? `${perfiles.analizados} viajeros agrupados por intereses, presupuesto, ritmo y viajes grupales`
              : `Hacen falta al menos ${perfiles.minimo} viajeros con preferencias o actividades (hay ${perfiles.analizados})`}
          </Text>
        </View>
        <View style={estilos.insignia}>
          <Feather name="cpu" size={12} color={colores.bordo} />
          <Text style={estilos.textoInsignia}>Ciencia de datos</Text>
        </View>
      </View>

      {!!segmentos.length && (
        <>
          <View style={estilos.barraTotal}>
            {segmentos.map((s, i) => (
              <View key={s.nombre} style={{ flex: s.cantidad, backgroundColor: COLORES[i % COLORES.length] }} />
            ))}
          </View>
          <View style={estilos.segmentos}>
            {segmentos.map((s, i) => (
              <View key={s.nombre} style={estilos.segmento}>
                <View style={estilos.filaNombre}>
                  <View style={[estilos.icono, { backgroundColor: COLORES[i % COLORES.length] }]}>
                    <Feather name={ICONOS[s.principal] || "compass"} size={15} color={tono("#fff")} />
                  </View>
                  <Text style={estilos.nombre} numberOfLines={2}>{s.nombre}</Text>
                </View>
                <Text style={estilos.porcentaje}>{s.porcentaje}%</Text>
                <Text style={estilos.detalle}>{s.cantidad} {s.cantidad === 1 ? "viajero" : "viajeros"} · {s.premium}% Premium</Text>
                <View style={estilos.rasgos}>
                  {s.rasgos.map((r) => (
                    <View key={r} style={estilos.rasgo}><Text style={estilos.textoRasgo}>{r}</Text></View>
                  ))}
                </View>
              </View>
            ))}
          </View>
          <Text style={estilos.nota}>
            k-means con k = {perfiles.k}, elegido por silhouette ({String(perfiles.silhouette).replace(".", ",")}).
            {perfiles.sin_datos ? ` ${perfiles.sin_datos === 1 ? "1 viajero sin preferencias ni actividades quedó afuera." : `${perfiles.sin_datos} viajeros sin preferencias ni actividades quedaron afuera.`}` : ""}
          </Text>
        </>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  tarjeta: { padding: 20, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 14 },
  cabecera: { flexDirection: "row", justifyContent: "space-between", alignItems: "flex-start", gap: 12 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 4 },
  insignia: { flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  textoInsignia: { fontFamily: fuentes.negrita, fontSize: 11.5, color: colores.bordo },
  barraTotal: { flexDirection: "row", height: 10, borderRadius: 5, overflow: "hidden", marginTop: 16, gap: 2 },
  segmentos: { flexDirection: "row", flexWrap: "wrap", gap: 12, marginTop: 16 },
  segmento: { flexGrow: 1, flexBasis: 220, padding: 16, borderRadius: 14, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  filaNombre: { flexDirection: "row", alignItems: "center", gap: 10 },
  icono: { width: 30, height: 30, borderRadius: 10, alignItems: "center", justifyContent: "center" },
  nombre: { flex: 1, fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  porcentaje: { fontFamily: fuentes.titulo, fontSize: 28, color: colores.texto, marginTop: 10 },
  rasgos: { flexDirection: "row", flexWrap: "wrap", gap: 6, marginTop: 10 },
  rasgo: { paddingHorizontal: 8, paddingVertical: 3, borderRadius: 10, backgroundColor: colores.segmento },
  textoRasgo: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.texto },
  nota: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 12 },
});