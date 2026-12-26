import { StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import { colores, fuentes, tono } from "../tema";

const COLORES = [tono("#5c1a1b"), tono("#c98a1b"), tono("#7d8f5a"), tono("#9c8f7a"), tono("#3f5f7a")];
const ICONOS = { Cultura: "book-open", "Gastronomía": "coffee", "Vida nocturna": "moon", Naturaleza: "sun" };

export default function PerfilesClientes({ datos }) {

  return (
    <View style={estilos.tarjeta}>
      <View style={estilos.cabecera}>
        <Text style={estilos.titulo} accessibilityRole="header">Quiénes canjean tus promos</Text>
        <View style={estilos.insignia}>
          <Feather name="cpu" size={12} color={colores.bordo} />
          <Text style={estilos.textoInsignia}>Ciencia de datos</Text>
        </View>
      </View>

      {datos && !datos.segmentos.length && (
        <Text style={estilos.ayuda}>
          Cuando al menos {datos.minimo} viajeros distintos canjeen tus promos en el período vas a ver acá qué perfiles tienen.
          {datos.clientes ? ` Por ahora: ${datos.clientes}.` : ""}
        </Text>
      )}

      {datos && !!datos.segmentos.length && (
        <>
          <Text style={estilos.ayuda}>
            {datos.clientes} clientes · {datos.canjes} canjes en el período
          </Text>
          <View style={estilos.lista}>
            {datos.segmentos.map((s, i) => (
              <View key={s.nombre}>
                <View style={estilos.fila}>
                  <View style={[estilos.icono, { backgroundColor: COLORES[i % COLORES.length] }]}>
                    <Feather name={ICONOS[s.principal] || "compass"} size={13} color={tono("#fff")} />
                  </View>
                  <Text style={estilos.nombre} numberOfLines={1}>{s.nombre}</Text>
                  <Text style={estilos.porcentaje}>{s.porcentaje}%</Text>
                </View>
                <View style={estilos.pista}>
                  <View style={[estilos.barra, { width: `${s.porcentaje}%`, backgroundColor: COLORES[i % COLORES.length] }]} />
                </View>
              </View>
            ))}
            {!!datos.sin_perfil && (
              <Text style={estilos.nota}>{datos.sin_perfil} {datos.sin_perfil === 1 ? "cliente no tiene" : "clientes no tienen"} perfil todavía.</Text>
            )}
          </View>
          {!!datos.sugerencia && (
            <View style={estilos.sugerencia}>
              <Feather name="zap" size={15} color={colores.bordo} />
              <Text style={estilos.textoSugerencia}>{datos.sugerencia}</Text>
            </View>
          )}
        </>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  tarjeta: {
    padding: 24, borderRadius: 20,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  cabecera: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 10 },
  titulo: { flexShrink: 1, fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  insignia: { flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  textoInsignia: { fontFamily: fuentes.negrita, fontSize: 11.5, color: colores.bordo },
  ayuda: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 6 },
  lista: { gap: 12, marginTop: 16 },
  fila: { flexDirection: "row", alignItems: "center", gap: 10 },
  icono: { width: 26, height: 26, borderRadius: 8, alignItems: "center", justifyContent: "center" },
  nombre: { flex: 1, fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  porcentaje: { fontFamily: fuentes.titulo, fontSize: 17, color: colores.texto },
  pista: { height: 6, borderRadius: 3, backgroundColor: colores.segmento, marginTop: 6, overflow: "hidden" },
  barra: { height: 6, borderRadius: 3 },
  nota: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  sugerencia: { flexDirection: "row", gap: 10, marginTop: 18, padding: 14, borderRadius: 14, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  textoSugerencia: { flex: 1, fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto, lineHeight: 19 },
});