import { useEffect, useRef, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";

import { climaDelViaje } from "../api";
import { diaCorto, rangoCorto } from "../formato";
import { colores, fuentes, tono } from "../tema";

const ICONOS = {
  soleado: { icono: "weather-sunny", color: tono("#c98a1b") },
  parcial: { icono: "weather-partly-cloudy", color: tono("#b0892f") },
  nublado: { icono: "weather-cloudy", color: tono("#7d7466") },
  niebla: { icono: "weather-fog", color: tono("#7d7466") },
  llovizna: { icono: "weather-rainy", color: tono("#4f6f8f") },
  lluvia: { icono: "weather-pouring", color: tono("#3e6286") },
  nieve: { icono: "weather-snowy", color: tono("#6b8aa6") },
  tormenta: { icono: "weather-lightning-rainy", color: tono("#5b4a7a") },
};

const ANCHO_HORA = 58;

function iconoDeHora(estado, hora) {
  const deNoche = hora < 7 || hora >= 20;
  if (deNoche && estado === "soleado") return { icono: "weather-night", color: tono("#5b5a7a") };
  if (deNoche && estado === "parcial") return { icono: "weather-night-partly-cloudy", color: tono("#5b5a7a") };
  return ICONOS[estado] || ICONOS.nublado;
}

function HoraPorHora({ horas }) {
  const tira = useRef(null);
  return (
    <ScrollView
      ref={tira}
      horizontal
      showsHorizontalScrollIndicator={false}
      contentContainerStyle={estilos.horas}
      onLayout={() => tira.current?.scrollTo({ x: ANCHO_HORA * 8, animated: false })}
    >
      {horas.map((h) => {
        const cielo = iconoDeHora(h.estado, h.hora);
        return (
          <View key={h.hora} style={estilos.hora}>
            <Text style={estilos.textoHora}>{String(h.hora).padStart(2, "0")} h</Text>
            <MaterialCommunityIcons name={cielo.icono} size={22} color={cielo.color} />
            <Text style={estilos.temperaturaHora}>{h.temperatura}°</Text>
            <Text style={[estilos.lluviaHora, !h.lluvia && { opacity: 0 }]}>{h.lluvia || 0}%</Text>
          </View>
        );
      })}
    </ScrollView>
  );
}

export default function ClimaViaje({ idItinerario, token, onVolver, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);
  const [abierto, setAbierto] = useState(null);

  function cargar() {
    setError(null);
    setDatos(null);
    climaDelViaje(idItinerario, token)
      .then((d) => {
        setDatos(d);
        setAbierto(d.dias.length ? d.dias[0].fecha : null);
      })
      .catch((e) => {
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else setError(e.mensaje);
      });
  }

  useEffect(cargar, [idItinerario]);

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido}>
        <View style={estilos.encabezado}>
          <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
            <Feather name="chevron-left" size={22} color={colores.texto} />
          </Pressable>
          <View style={{ flex: 1, marginLeft: 12 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Clima del viaje</Text>
            {!!datos && (
              <Text style={estilos.subtitulo}>
                {datos.nombre_grupo ? `${datos.nombre_grupo} · ` : ""}{datos.ciudad} · {rangoCorto(datos.fecha_inicio, datos.fecha_fin)}
              </Text>
            )}
          </View>
        </View>

        {!datos && !error && <ActivityIndicator color={colores.bordo} style={{ marginTop: 60 }} />}

        {!!error && (
          <View style={estilos.vacio}>
            <MaterialCommunityIcons name="weather-cloudy-alert" size={40} color={colores.textoSuave} />
            <Text style={estilos.textoVacio}>{error}</Text>
            <Pressable accessibilityRole="button" style={estilos.botonContorno} onPress={cargar}>
              <Text style={estilos.textoContorno}>Reintentar</Text>
            </Pressable>
          </View>
        )}

        {!!datos && datos.dias.length === 0 && (
          <View style={estilos.vacio}>
            <MaterialCommunityIcons name="calendar-clock" size={40} color={colores.textoSuave} />
            <Text style={estilos.textoVacio}>{datos.aviso}</Text>
          </View>
        )}

        {!!datos && datos.consejos.length > 0 && (
          <View style={estilos.consejos}>
            {datos.consejos.map((c) => (
              <View key={c} style={estilos.consejo}>
                <Feather name="info" size={15} color={colores.bordo} />
                <Text style={estilos.textoConsejo}>{c}.</Text>
              </View>
            ))}
          </View>
        )}

        {!!datos && datos.dias.map((d) => {
          const cielo = ICONOS[d.estado] || ICONOS.nublado;
          const desplegado = abierto === d.fecha && d.horas.length > 0;
          return (
            <Pressable accessibilityRole="button" key={d.fecha} style={estilos.tarjeta} onPress={() => setAbierto(desplegado ? null : d.fecha)} disabled={!d.horas.length}>
              <View style={estilos.filaDia}>
                <View style={estilos.icono}>
                  <MaterialCommunityIcons name={cielo.icono} size={30} color={cielo.color} />
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={estilos.dia}>Día {d.dia} · {diaCorto(d.fecha)}</Text>
                  <Text style={estilos.descripcion}>{d.descripcion}</Text>
                  {d.lluvia !== null && (
                    <View style={estilos.filaLluvia}>
                      <MaterialCommunityIcons name="water-outline" size={14} color={tono("#3e6286")} />
                      <View style={estilos.barra}>
                        <View style={[estilos.relleno, { width: `${d.lluvia}%` }]} />
                      </View>
                      <Text style={estilos.textoLluvia}>{d.lluvia}%</Text>
                    </View>
                  )}
                </View>
                <View style={estilos.temperaturas}>
                  <Text style={estilos.maxima}>{d.maxima}°</Text>
                  <Text style={estilos.minima}>{d.minima}°</Text>
                </View>
              </View>
              {desplegado && <HoraPorHora horas={d.horas} />}
              {d.horas.length > 0 && (
                <View style={estilos.verHoras}>
                  <Text style={estilos.textoVerHoras}>{desplegado ? "Ocultar hora por hora" : "Ver hora por hora"}</Text>
                  <Feather name={desplegado ? "chevron-up" : "chevron-down"} size={15} color={colores.bordo} />
                </View>
              )}
            </Pressable>
          );
        })}

        {!!datos && datos.dias.length > 0 && !!datos.aviso && <Text style={estilos.nota}>{datos.aviso}</Text>}
        {!!datos && datos.dias.length > 0 && <Text style={estilos.fuente}>Datos del clima: Open-Meteo</Text>}
      </ScrollView>
    </View>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { padding: 20, paddingBottom: 40 },
  encabezado: { flexDirection: "row", alignItems: "center", marginBottom: 18 },
  botonRedondo: { width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: colores.borde },
  titulo: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  consejos: { gap: 8, marginBottom: 16 },
  consejo: { flexDirection: "row", alignItems: "center", gap: 10, padding: 12, borderRadius: 14, backgroundColor: tono("#f0e0b0") },
  textoConsejo: { flex: 1, fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto },
  tarjeta: { padding: 14, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 10 },
  filaDia: { flexDirection: "row", alignItems: "center", gap: 14 },
  horas: { paddingTop: 14, paddingBottom: 4 },
  hora: { width: ANCHO_HORA, alignItems: "center", gap: 5 },
  textoHora: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  temperaturaHora: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  lluviaHora: { fontFamily: fuentes.negrita, fontSize: 11, color: tono("#3e6286") },
  verHoras: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 4, marginTop: 10 },
  textoVerHoras: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.bordo },
  icono: { width: 52, height: 52, borderRadius: 26, backgroundColor: colores.fondo, alignItems: "center", justifyContent: "center" },
  dia: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  descripcion: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  filaLluvia: { flexDirection: "row", alignItems: "center", gap: 6, marginTop: 8 },
  barra: { flex: 1, height: 6, borderRadius: 3, backgroundColor: colores.pista, overflow: "hidden" },
  relleno: { height: 6, backgroundColor: tono("#3e6286") },
  textoLluvia: { fontFamily: fuentes.negrita, fontSize: 12, color: tono("#3e6286"), width: 36, textAlign: "right" },
  temperaturas: { alignItems: "flex-end" },
  maxima: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.texto },
  minima: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  vacio: { alignItems: "center", gap: 12, marginTop: 50, paddingHorizontal: 20 },
  textoVacio: { fontFamily: fuentes.normal, fontSize: 14.5, color: colores.textoSuave, textAlign: "center", lineHeight: 21 },
  botonContorno: { height: 44, paddingHorizontal: 24, borderRadius: 22, borderWidth: 1.5, borderColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoContorno: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.bordo },
  nota: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, textAlign: "center", marginTop: 6 },
  fuente: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoClaro, textAlign: "center", marginTop: 14 },
});