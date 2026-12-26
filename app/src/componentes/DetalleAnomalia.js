import { useEffect, useState } from "react";
import { ActivityIndicator, Modal, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { detalleAnomalia } from "../api";
import { colores, fuentes } from "../tema";

const ALTO_GRAFICO = 120;
const ALTO_HORAS = 56;

function numero(valor) {
  return String(valor).replace(".", ",");
}

function Dato({ titulo, valor, detalle }) {
  return (
    <View style={estilos.dato}>
      <Text style={estilos.etiquetaDato}>{titulo}</Text>
      <Text style={estilos.valorDato}>{valor}</Text>
      {!!detalle && <Text style={estilos.detalleDato}>{detalle}</Text>}
    </View>
  );
}

export default function DetalleAnomalia({ fila, token, onCerrar, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    detalleAnomalia(fila, token)
      .then(setDatos)
      .catch((e) => {
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else setError(e.mensaje);
      });
  }, [fila, token]);

  const maximo = datos ? Math.max(1, datos.umbral, ...datos.serie.map((d) => d.valor)) : 1;
  const maximoHora = datos?.por_hora ? Math.max(1, ...datos.por_hora) : 1;
  const canjes = datos?.tipo === "canjes";
  const indicePico = datos ? datos.serie.findIndex((d) => d.pico) : -1;

  return (
    <Modal transparent animationType="fade" visible onRequestClose={onCerrar}>
      <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={onCerrar} />
      <View style={estilos.contenedor} pointerEvents="box-none">
        <View style={estilos.tarjeta}>
          <View style={estilos.encabezado}>
            <View style={{ flex: 1 }}>
              <Text style={estilos.titulo} accessibilityRole="header">{fila.titulo}</Text>
              {datos && <Text style={estilos.subtitulo}>{datos.promocion.titulo} · {datos.promocion.comercio}</Text>}
            </View>
            <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={onCerrar} hitSlop={10}>
              <Feather name="x" size={22} color={colores.textoSuave} />
            </Pressable>
          </View>

          {!datos && !error && <ActivityIndicator style={{ margin: 24 }} color={colores.bordo} />}
          {!!error && <Text style={estilos.error}>{error}</Text>}

          {datos && (
            <ScrollView>
              <View style={estilos.datos}>
                <Dato titulo={canjes ? "Canjes del pico" : "Reportes esta semana"} valor={canjes ? datos.pico.valor : datos.semana}
                  detalle={canjes ? `El ${datos.pico.etiqueta}` : null} />
                <Dato titulo="Lo habitual" valor={canjes ? numero(datos.media) : numero(datos.habitual_semanal)}
                  detalle={canjes ? "por día" : "por semana"} />
                {canjes ? (
                  <Dato titulo="Desvíos (z)" valor={numero(datos.pico.z)} detalle="anomalía desde 3" />
                ) : (
                  <Dato titulo="Motivos distintos" valor={datos.motivos.length} />
                )}
                {canjes && <Dato titulo="Viajeros distintos" valor={datos.clientes} detalle={`máx. ${datos.max_por_cliente} por persona`} />}
              </View>

              <Text style={estilos.seccion}>Últimos 30 días</Text>
              <View style={estilos.grafico} accessibilityLabel={`Gráfico de ${datos.unidad} por día`}>
                {canjes && (
                  <View style={[estilos.umbral, { bottom: 16 + (ALTO_GRAFICO * datos.umbral) / maximo }]}>
                    <Text style={estilos.textoUmbral}>umbral {numero(datos.umbral)}</Text>
                  </View>
                )}
                {datos.serie.map((d, i) => (
                  <View key={d.fecha} style={estilos.columna}>
                    {d.pico && <Text style={estilos.valorPico}>{d.valor}</Text>}
                    <View style={[estilos.barra, { height: Math.max(2, (ALTO_GRAFICO * d.valor) / maximo) }, d.pico && estilos.barraPico]} />
                    <Text style={estilos.dia}>{d.pico || (i % 5 === 4 && Math.abs(i - indicePico) > 2) ? d.etiqueta : " "}</Text>
                  </View>
                ))}
              </View>

              {canjes && (
                <>
                  <Text style={estilos.seccion}>Canjes del {datos.pico.etiqueta} por hora</Text>
                  <View style={estilos.horas}>
                    {datos.por_hora.map((n, h) => (
                      <View key={h} style={estilos.columna}>
                        <View style={[estilos.barraHora, { height: Math.max(2, (ALTO_HORAS * n) / maximoHora) }, n === maximoHora && n > 0 && estilos.barraPico]} />
                        <Text style={estilos.dia}>{h % 6 === 0 ? `${h}h` : " "}</Text>
                      </View>
                    ))}
                  </View>
                </>
              )}

              {!canjes && datos.motivos.length > 0 && (
                <>
                  <Text style={estilos.seccion}>Motivos de esta semana</Text>
                  {datos.motivos.map((m) => (
                    <View key={m.motivo} style={estilos.motivo}>
                      <Text style={[estilos.textoLectura, { flex: 1 }]}>{m.motivo}</Text>
                      <Text style={estilos.cantidad}>{m.cantidad}</Text>
                    </View>
                  ))}
                </>
              )}

              <Text style={estilos.seccion}>Qué significa</Text>
              {datos.lecturas.map((l) => (
                <View key={l} style={estilos.lectura}>
                  <Feather name="chevron-right" size={14} color={colores.bordo} style={{ marginTop: 3 }} />
                  <Text style={[estilos.textoLectura, { flex: 1 }]}>{l}</Text>
                </View>
              ))}
              <Text style={estilos.nota}>
                Se compara cada día con los 28 anteriores (puntaje z). Moderar la promoción es el CU25 y todavía no está programado.
              </Text>
            </ScrollView>
          )}
        </View>
      </View>
    </Modal>
  );
}

const estilos = StyleSheet.create({
  fondo: { ...StyleSheet.absoluteFillObject, backgroundColor: "rgba(40, 20, 15, 0.35)" },
  contenedor: { flex: 1, alignItems: "center", justifyContent: "center", padding: 16 },
  tarjeta: { width: "100%", maxWidth: 640, maxHeight: "90%", padding: 24, borderRadius: 22, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  encabezado: { flexDirection: "row", alignItems: "flex-start", gap: 12, marginBottom: 16 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 21, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.textoSuave, marginTop: 4 },
  error: { fontFamily: fuentes.normal, fontSize: 14, color: colores.error, marginVertical: 12 },
  datos: { flexDirection: "row", flexWrap: "wrap", gap: 10, marginBottom: 6 },
  dato: { flexGrow: 1, flexBasis: 120, padding: 12, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  etiquetaDato: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  valorDato: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.texto, marginTop: 4 },
  detalleDato: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.textoSuave, marginTop: 2 },
  seccion: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto, marginTop: 18, marginBottom: 8 },
  grafico: { flexDirection: "row", alignItems: "flex-end", gap: 2, height: ALTO_GRAFICO + 36, padding: 0 },
  columna: { flex: 1, alignItems: "center", justifyContent: "flex-end" },
  barra: { width: "80%", borderTopLeftRadius: 3, borderTopRightRadius: 3, backgroundColor: colores.pista },
  barraPico: { backgroundColor: colores.error },
  valorPico: { fontFamily: fuentes.negrita, fontSize: 11, color: colores.error, marginBottom: 2 },
  dia: { fontFamily: fuentes.normal, fontSize: 9.5, color: colores.textoSuave, marginTop: 4 },
  umbral: { position: "absolute", left: 0, right: 0, borderTopWidth: 1, borderStyle: "dashed", borderColor: colores.mostaza },
  textoUmbral: { position: "absolute", left: 0, top: -16, fontFamily: fuentes.negrita, fontSize: 10, color: colores.mostaza },
  horas: { flexDirection: "row", alignItems: "flex-end", gap: 2, height: ALTO_HORAS + 20 },
  barraHora: { width: "75%", borderTopLeftRadius: 2, borderTopRightRadius: 2, backgroundColor: colores.mostaza },
  motivo: { flexDirection: "row", alignItems: "center", gap: 10, paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: colores.borde },
  cantidad: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  lectura: { flexDirection: "row", gap: 6, marginBottom: 6 },
  textoLectura: { fontFamily: fuentes.normal, fontSize: 13.5, lineHeight: 19, color: colores.texto },
  nota: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.textoSuave, marginTop: 12 },
});