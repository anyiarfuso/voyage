import { useEffect, useState } from "react";
import { ActivityIndicator, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { proyeccionCanjes } from "../api";
import { colores, fuentes } from "../tema";

const ALTO = 110;

export default function TendenciaCanjes({ token, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    proyeccionCanjes(token)
      .then(setDatos)
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e.mensaje)));
  }, []);

  const proy = datos?.proyeccion;
  const columnas = datos ? [...datos.meses] : [];
  if (proy && !columnas.some((m) => m.clave === proy.clave)) {
    columnas.push({ mes: proy.mes, clave: proy.clave, canjes: 0 });
  }
  const maximo = Math.max(1, ...columnas.map((m) => m.canjes), proy ? proy.valor : 0);

  return (
    <View style={estilos.tarjeta}>
      <View style={estilos.cabecera}>
        <Text style={estilos.titulo}>Tendencia de canjes</Text>
        <View style={estilos.insignia}>
          <Feather name="cpu" size={12} color={colores.bordo} />
          <Text style={estilos.textoInsignia}>Ciencia de datos</Text>
        </View>
      </View>

      {error && <Text style={estilos.ayuda}>{error}</Text>}
      {!datos && !error && <ActivityIndicator style={{ marginTop: 30 }} color={colores.bordo} />}

      {datos && (
        <>
          {proy ? (
            <>
              <Text style={estilos.ayuda}>Canjes esperados para {proy.mes_largo}</Text>
              <View style={estilos.filaValor}>
                <Text style={estilos.valor}>{proy.valor}</Text>
                <Text style={[estilos.tendencia, { color: proy.tendencia >= 0 ? "#4f7a55" : colores.error }]}>
                  <Feather name={proy.tendencia >= 0 ? "trending-up" : "trending-down"} size={14} /> {proy.tendencia > 0 ? "+" : ""}{proy.tendencia}% por mes
                </Text>
              </View>
              <Text style={estilos.ayuda}>
                Entre {proy.minimo} y {proy.maximo}
                {proy.acumulado !== null ? ` · llevás ${proy.acumulado} (${proy.avance ?? 0}%)` : ""}
              </Text>
            </>
          ) : (
            <Text style={estilos.ayuda}>Con 3 meses completos de canjes vas a ver acá cuántos se esperan el mes que viene.</Text>
          )}

          <View style={estilos.grafico}>
            {columnas.map((m) => {
              const esProyeccion = proy && m.clave === proy.clave;
              return (
                <View key={m.clave} style={estilos.columna}>
                  <Text style={[estilos.numero, esProyeccion && { color: colores.bordo }]}>
                    {esProyeccion ? `${m.canjes ? `${m.canjes} / ` : ""}${proy.valor}*` : m.canjes || ""}
                  </Text>
                  <View style={[estilos.contenedor, { height: Math.max(esProyeccion ? (proy.valor / maximo) * ALTO : 0, (m.canjes / maximo) * ALTO, 2) }]}>
                    {esProyeccion && <View style={[estilos.marco, { height: (proy.valor / maximo) * ALTO }]} />}
                    <View style={[estilos.barra, { height: Math.max((m.canjes / maximo) * ALTO, m.canjes ? 2 : 0) }]} />
                  </View>
                  <Text style={estilos.mes}>{m.mes}</Text>
                </View>
              );
            })}
          </View>
          {!!proy && <Text style={estilos.nota}>* Proyección por regresión lineal sobre los meses completos. Es orientativa.</Text>}
        </>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  tarjeta: {
    flexGrow: 1, flexBasis: 320, maxWidth: 560, padding: 24, borderRadius: 20, marginBottom: 32,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  cabecera: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 10 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  insignia: { flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  textoInsignia: { fontFamily: fuentes.negrita, fontSize: 11.5, color: colores.bordo },
  ayuda: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 6 },
  filaValor: { flexDirection: "row", alignItems: "baseline", gap: 12, marginTop: 4 },
  valor: { fontFamily: fuentes.titulo, fontSize: 34, color: colores.bordo },
  tendencia: { fontFamily: fuentes.negrita, fontSize: 13.5 },
  grafico: { flexDirection: "row", alignItems: "flex-end", height: ALTO + 44, marginTop: 14 },
  columna: { flex: 1, alignItems: "center", justifyContent: "flex-end" },
  numero: { fontFamily: fuentes.negrita, fontSize: 11.5, color: colores.texto, marginBottom: 4 },
  contenedor: { width: "50%", maxWidth: 34, justifyContent: "flex-end" },
  barra: { width: "100%", borderTopLeftRadius: 6, borderTopRightRadius: 6, backgroundColor: "#c98a1b" },
  marco: { position: "absolute", left: -3, right: -3, bottom: 0, borderWidth: 1.5, borderStyle: "dashed", borderColor: colores.bordo, borderTopLeftRadius: 8, borderTopRightRadius: 8 },
  mes: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 6 },
  nota: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.textoSuave, marginTop: 10 },
});