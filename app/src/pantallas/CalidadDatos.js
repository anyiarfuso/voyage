import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import MarcoAdmin from "../componentes/MarcoAdmin";
import AyudaPantalla from "../componentes/AyudaPantalla";
import { calidadDatos } from "../api";
import { avisar } from "../avisar";
import { colores, fuentes, tono } from "../tema";
import { useMedidas } from "../medidas";

const MOSTAZA = colores.mostaza;
const VERDE = colores.verde;
const COLOR_SEVERIDAD = { Alta: colores.bordo, Media: MOSTAZA, Baja: colores.textoClaro };

function colorPuntaje(puntaje) {
  if (puntaje >= 90) return VERDE;
  if (puntaje >= 75) return MOSTAZA;
  return colores.bordo;
}

function Chequeo({ c }) {
  const [abierto, setAbierto] = useState(false);
  const ok = c.afectados === 0;
  const parte = c.total ? (c.afectados * 100) / c.total : 0;
  return (
    <View style={estilos.chequeo}>
      <View style={estilos.filaChequeo}>
        <View style={[estilos.icono, { backgroundColor: ok ? tono("#e3e7d6") : colores.segmento }]}>
          <Feather name={ok ? "check" : c.severidad === "Alta" ? "x-octagon" : "alert-triangle"} size={16}
            color={ok ? VERDE : COLOR_SEVERIDAD[c.severidad]} />
        </View>
        <View style={{ flex: 1 }}>
          <View style={estilos.filaTitulo}>
            <Text style={estilos.tituloChequeo}>{c.titulo}</Text>
            {!ok && (
              <View style={[estilos.severidad, { borderColor: COLOR_SEVERIDAD[c.severidad] }]}>
                <Text style={[estilos.textoSeveridad, { color: COLOR_SEVERIDAD[c.severidad] }]}>Prioridad {c.severidad.toLowerCase()}</Text>
              </View>
            )}
          </View>
          <Text style={estilos.detalle}>
            {ok ? `Sin problemas · revisamos ${c.total.toLocaleString("es-AR")} ${c.unidad}`
              : `${c.afectados.toLocaleString("es-AR")} de ${c.total.toLocaleString("es-AR")} ${c.unidad}`}
          </Text>
          {!ok && (
            <>
              <View style={estilos.pista}>
                <View style={[estilos.relleno, { width: `${Math.max(parte, 2)}%`, backgroundColor: COLOR_SEVERIDAD[c.severidad] }]} />
              </View>
              <Text style={estilos.accion}>{c.accion}</Text>
              {!!c.ejemplos.length && (
                <Pressable accessibilityRole="button" style={estilos.verEjemplos} onPress={() => setAbierto(!abierto)}>
                  <Text style={estilos.textoVerEjemplos}>{abierto ? "Ocultar ejemplos" : "Ver ejemplos"}</Text>
                  <Feather name={abierto ? "chevron-up" : "chevron-down"} size={14} color={colores.bordo} />
                </Pressable>
              )}
              {abierto && c.ejemplos.map((e) => (
                <View key={e} style={estilos.ejemplo}>
                  <View style={estilos.vineta} />
                  <Text style={estilos.textoEjemplo}>{e}</Text>
                </View>
              ))}
              {abierto && c.afectados > c.ejemplos.length && (
                <Text style={[estilos.detalle, { marginLeft: 14 }]}>y {c.afectados - c.ejemplos.length} más</Text>
              )}
            </>
          )}
        </View>
      </View>
    </View>
  );
}

export default function CalidadDatos({ token, nombre, pendientes, onIr, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [revisando, setRevisando] = useState(false);
  const { celular } = useMedidas();

  function revisar() {
    setRevisando(true);
    calidadDatos(token)
      .then(setDatos)
      .catch((e) => {
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else avisar("Calidad de datos", e.mensaje);
      })
      .finally(() => setRevisando(false));
  }

  useEffect(revisar, []);

  const ok = datos ? datos.chequeos.length - datos.problemas : 0;
  return (
    <MarcoAdmin nombre={nombre} actual="Calidad de datos" pendientes={pendientes} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
      <View style={[estilos.cabecera, celular && { flexDirection: "column", alignItems: "flex-start", gap: 12 }]}>
        <View style={{ flexShrink: 1 }}>
          <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Calidad de datos</Text>
            <AyudaPantalla tema="calidad" />
          </View>
          <Text style={estilos.subtitulo}>
            {datos ? `Revisado el ${datos.revisado} · se revisa sola todos los días` : " "}
          </Text>
        </View>
        <Pressable accessibilityRole="button" style={[estilos.boton, revisando && { opacity: 0.6 }]} disabled={revisando} onPress={revisar}>
          {revisando ? <ActivityIndicator size="small" color={colores.sobreBordo} /> : <Feather name="refresh-cw" size={16} color={colores.sobreBordo} />}
          <Text style={estilos.textoBoton}>Volver a revisar</Text>
        </Pressable>
      </View>

      {!datos ? (
        <ActivityIndicator color={colores.bordo} style={{ marginTop: 60 }} />
      ) : (
        <>
          <View style={[estilos.resumen, celular && { flexDirection: "column" }]}>
            <View style={[estilos.tarjeta, estilos.puntaje]}>
              <Text style={estilos.tituloIndicador}>Puntaje de calidad</Text>
              <View style={estilos.filaPuntaje}>
                <Text style={[estilos.numero, { color: colorPuntaje(datos.puntaje) }]}>{datos.puntaje}</Text>
                <Text style={estilos.sobre}>/100</Text>
              </View>
              <View style={estilos.pistaGrande}>
                <View style={[estilos.rellenoGrande, { width: `${datos.puntaje}%`, backgroundColor: colorPuntaje(datos.puntaje) }]} />
              </View>
              <Text style={[estilos.calificacion, { color: colorPuntaje(datos.puntaje) }]}>{datos.calificacion}</Text>
            </View>
            <View style={estilos.cifras}>
              {[
                [`${ok} de ${datos.chequeos.length}`, "Chequeos sin problemas", "check-circle", VERDE],
                [datos.problemas, "Con problemas", "alert-triangle", MOSTAZA],
                [datos.importantes, "De prioridad alta", "x-octagon", colores.bordo],
              ].map(([valor, texto, icono, color]) => (
                <View key={texto} style={[estilos.tarjeta, estilos.cifra]}>
                  <View style={estilos.filaEntre}>
                    <Text style={estilos.tituloIndicador}>{texto}</Text>
                    <Feather name={icono} size={16} color={color} />
                  </View>
                  <Text style={estilos.valor}>{valor}</Text>
                </View>
              ))}
            </View>
          </View>

          <View style={estilos.tarjeta}>
            <Text style={estilos.tituloTarjeta}>Chequeos</Text>
            <Text style={estilos.detalle}>El puntaje pondera cada chequeo según su prioridad: alta pesa el triple que baja.</Text>
            {datos.chequeos.map((c) => <Chequeo key={c.clave} c={c} />)}
          </View>
        </>
      )}
    </MarcoAdmin>
  );
}

const estilos = StyleSheet.create({
  cabecera: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 20, gap: 16, flexWrap: "wrap" },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave, marginTop: 4 },
  boton: { flexDirection: "row", alignItems: "center", gap: 8, height: 46, paddingHorizontal: 18, borderRadius: 14, backgroundColor: colores.bordo },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.sobreBordo },
  resumen: { flexDirection: "row", gap: 14, marginBottom: 0 },
  tarjeta: { padding: 20, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 14 },
  puntaje: { flex: 1, minWidth: 260 },
  filaPuntaje: { flexDirection: "row", alignItems: "flex-end", marginTop: 6 },
  numero: { fontFamily: fuentes.titulo, fontSize: 64, lineHeight: 70 },
  sobre: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.textoSuave, marginBottom: 10, marginLeft: 4 },
  pistaGrande: { height: 10, borderRadius: 5, backgroundColor: colores.segmento, marginTop: 8, overflow: "hidden" },
  rellenoGrande: { height: 10, borderRadius: 5 },
  calificacion: { fontFamily: fuentes.negrita, fontSize: 15, marginTop: 10 },
  cifras: { flex: 2, flexDirection: "row", flexWrap: "wrap", gap: 14 },
  cifra: { flexGrow: 1, flexBasis: 180 },
  filaEntre: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 10 },
  tituloIndicador: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.textoSuave },
  valor: { fontFamily: fuentes.titulo, fontSize: 30, color: colores.texto, marginTop: 8 },
  tituloTarjeta: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 4 },
  chequeo: { paddingVertical: 16, borderBottomWidth: 1, borderBottomColor: colores.borde },
  filaChequeo: { flexDirection: "row", gap: 14, alignItems: "flex-start" },
  icono: { width: 34, height: 34, borderRadius: 10, alignItems: "center", justifyContent: "center" },
  filaTitulo: { flexDirection: "row", alignItems: "center", gap: 10, flexWrap: "wrap" },
  tituloChequeo: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  severidad: { paddingHorizontal: 8, paddingVertical: 2, borderRadius: 10, borderWidth: 1 },
  textoSeveridad: { fontFamily: fuentes.negrita, fontSize: 11 },
  pista: { height: 6, borderRadius: 3, backgroundColor: colores.segmento, marginTop: 8, overflow: "hidden", maxWidth: 360 },
  relleno: { height: 6, borderRadius: 3 },
  accion: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginTop: 8 },
  verEjemplos: { flexDirection: "row", alignItems: "center", gap: 4, marginTop: 8, alignSelf: "flex-start" },
  textoVerEjemplos: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo },
  ejemplo: { flexDirection: "row", alignItems: "center", gap: 8, marginTop: 6 },
  vineta: { width: 6, height: 6, borderRadius: 3, backgroundColor: colores.textoClaro },
  textoEjemplo: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, color: colores.texto },
});