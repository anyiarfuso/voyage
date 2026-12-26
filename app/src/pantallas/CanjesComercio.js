import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import Etiqueta from "../componentes/Etiqueta";
import MarcoComercio from "../componentes/MarcoComercio";
import Paginador from "../componentes/Paginador";
import { resumenCanjes } from "../api";
import { useMedidas } from "../medidas";
import { colores, fuentes, tono } from "../tema";

const PERIODOS = ["Hoy", "Semana", "Mes"];
const ESTADOS = ["Todos", "Utilizado", "Pendiente", "Expirado"];
const TITULO_CANJES = { Hoy: "Canjes de hoy", Semana: "Canjes de la semana", Mes: "Canjes del mes" };
const TEXTO_PERIODO = { Hoy: "hoy", Semana: "esta semana", Mes: "este mes" };
const ANTERIOR = { Hoy: "ayer", Semana: "la semana pasada", Mes: "el mes pasado" };

function fechaCanje(iso) {
  const fecha = new Date(iso);
  const hoy = new Date();
  const ayer = new Date();
  ayer.setDate(hoy.getDate() - 1);
  const hora = fecha.toLocaleTimeString("es-AR", { hour: "2-digit", minute: "2-digit" });
  if (fecha.toDateString() === hoy.toDateString()) return `Hoy, ${hora}`;
  if (fecha.toDateString() === ayer.toDateString()) return `Ayer, ${hora}`;
  return `${fecha.toLocaleDateString("es-AR", { day: "2-digit", month: "2-digit" })}, ${hora}`;
}

export default function CanjesComercio({ token, nombre, onSesionVencida, onIr }) {
  const { celular } = useMedidas();
  const [periodo, setPeriodo] = useState("Hoy");
  const [estado, setEstado] = useState("Todos");
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    setDatos(null);
    resumenCanjes(periodo, estado, pagina, token)
      .then((respuesta) => { setDatos(respuesta); setError(null); })
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e)));
  }, [periodo, estado, pagina]);

  const variacion = datos?.variacion;

  return (
    <MarcoComercio nombre={nombre} actual="Canjes" onIr={onIr} token={token} onSesionVencida={onSesionVencida}>
      <View style={estilos.encabezado}>
        <View style={{ flex: 1, minWidth: 220 }}>
          <Text style={estilos.titulo} accessibilityRole="header">Canjes</Text>
          {datos && <Text style={estilos.subtitulo}>Códigos validados en {datos.nombre_local}</Text>}
        </View>
        <View style={estilos.segmento}>
          {PERIODOS.map((p) => (
            <Pressable accessibilityRole="button" key={p} style={[estilos.opcion, periodo === p && estilos.opcionActiva]} onPress={() => { setPeriodo(p); setPagina(1); }}>
              <Text style={[estilos.textoOpcion, periodo === p && { color: colores.sobreBordo }]}>{p}</Text>
            </Pressable>
          ))}
        </View>
      </View>

      {error ? (
        <View style={[estilos.error, { maxWidth: 520 }]}>
          <Feather name="alert-triangle" size={18} color={colores.error} />
          <Text style={estilos.textoError}>{error.mensaje}</Text>
        </View>
      ) : !datos ? (
        <ActivityIndicator style={{ margin: 40 }} color={colores.bordo} />
      ) : (
        <>
          <View style={[estilos.indicadores, celular && { flexDirection: "column" }]}>
            <View style={[estilos.indicador, estilos.indicadorPrincipal]}>
              <Text style={[estilos.etiqueta, { color: tono("#d8c3aa") }]}>{TITULO_CANJES[periodo]}</Text>
              <Text style={[estilos.numero, { color: colores.sobreBordo }]}>{datos.canjes_periodo}</Text>
              <Text style={[estilos.pie, { color: tono("#d8c3aa") }]}>
                {variacion === null ? `${ANTERIOR[periodo]} no hubo canjes` : `${variacion >= 0 ? "+" : ""}${variacion}% ${datos.comparado_con}`}
              </Text>
            </View>
            <View style={estilos.indicador}>
              <Text style={estilos.etiqueta}>Códigos sin usar</Text>
              <Text style={estilos.numero}>{datos.sin_usar}</Text>
              <Text style={estilos.pie}>vencen a las 24 h</Text>
            </View>
            <View style={estilos.indicador}>
              <Text style={estilos.etiqueta}>Expirados</Text>
              <Text style={estilos.numero}>{datos.expirados_periodo}</Text>
              <Text style={estilos.pie}>{TEXTO_PERIODO[periodo]}</Text>
            </View>
          </View>

          <View style={estilos.chips}>
            {ESTADOS.map((e) => (
              <Pressable accessibilityRole="button" key={e} style={[estilos.chip, estado === e && estilos.chipActivo]} onPress={() => { setEstado(e); setPagina(1); }}>
                <Text style={[estilos.textoChip, estado === e && { color: colores.sobreBordo }]}>{e === "Todos" ? "Todos" : `${e}s`}</Text>
              </Pressable>
            ))}
          </View>

          <View style={estilos.tabla}>
            <View style={estilos.filaTitulos}>
              <Text style={[estilos.columna, { width: 130 }]}>CÓDIGO</Text>
              <Text style={[estilos.columna, { flex: 1 }]}>PROMOCIÓN</Text>
              {!celular && <Text style={[estilos.columna, { width: 130 }]}>FECHA</Text>}
              <Text style={[estilos.columna, { width: 100 }]}>ESTADO</Text>
            </View>
            {datos.canjes.length === 0 && (
              <Text style={estilos.vacio}>
                {estado === "Todos" ? `No hubo canjes ${TEXTO_PERIODO[periodo]}.` : `No hay códigos ${estado.toLowerCase()}s ${TEXTO_PERIODO[periodo]}.`}
              </Text>
            )}
            {datos.canjes.map((c) => (
              <View key={c.codigo_temporal} style={estilos.fila}>
                <Text style={[estilos.codigo, { width: 130 }]}>{c.codigo_temporal}</Text>
                <Text style={[estilos.celda, { flex: 1 }]} numberOfLines={1}>{c.titulo_promo}</Text>
                {!celular && <Text style={[estilos.celda, { width: 130 }]}>{fechaCanje(c.fecha)}</Text>}
                <View style={{ width: 100 }}><Etiqueta texto={c.estado} /></View>
              </View>
            ))}
                        <Paginador pagina={datos.pagina} paginas={datos.paginas} total={datos.total} porPagina={datos.por_pagina} onCambiar={setPagina} />
          </View>
        </>
      )}
    </MarcoComercio>
  );
}

const estilos = StyleSheet.create({
  encabezado: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 16, marginBottom: 24 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, marginTop: 4 },
  segmento: { flexDirection: "row", padding: 4, borderRadius: 22, backgroundColor: colores.segmento },
  opcion: { paddingHorizontal: 18, paddingVertical: 8, borderRadius: 18 },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcion: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto },
  indicadores: { flexDirection: "row", gap: 14, marginBottom: 24 },
  indicador: { flex: 1, padding: 20, borderRadius: 20, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  indicadorPrincipal: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  numero: { fontFamily: fuentes.titulo, fontSize: 34, color: colores.texto, marginTop: 6 },
  pie: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 4 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginBottom: 12 },
  chip: { paddingHorizontal: 14, paddingVertical: 7, borderRadius: 16, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta },
  chipActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoChip: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto },
  tabla: { backgroundColor: colores.tarjeta, borderRadius: 20, borderWidth: 1, borderColor: colores.borde, paddingHorizontal: 16, paddingVertical: 8 },
  filaTitulos: { flexDirection: "row", alignItems: "center", gap: 12, height: 40, borderBottomWidth: 1, borderBottomColor: colores.borde },
  columna: { fontFamily: fuentes.negrita, fontSize: 11, letterSpacing: 0.6, color: colores.textoSuave },
  fila: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 52, borderBottomWidth: 1, borderBottomColor: colores.borde },
  codigo: { fontFamily: fuentes.negrita, fontSize: 13.5, letterSpacing: 0.5, color: colores.texto },
  celda: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, padding: 16 },
  error: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderRadius: 14, backgroundColor: tono("#f5d9cf") },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
});