import { createElement, useEffect, useState } from "react";
import { ActivityIndicator, Platform, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import HorasPico from "../componentes/HorasPico";
import MarcoComercio from "../componentes/MarcoComercio";
import PerfilesClientes from "../componentes/PerfilesClientes";
import ResumenPeriodo from "../componentes/ResumenPeriodo";
import TendenciaCanjes from "../componentes/TendenciaCanjes";
import BotonExcel from "../componentes/BotonExcel";
import AyudaPantalla from "../componentes/AyudaPantalla";

import { excelComercio, informeComercio, metricasComercio } from "../api";
import { avisar, avisarExito, avisarInfo } from "../avisar";
import { useMedidas } from "../medidas";
import { colores, fuentes } from "../tema";

const PERIODOS = [
  { clave: "30", texto: "30 días" },
  { clave: "90", texto: "90 días" },
  { clave: "anio", texto: "Este año" },
  { clave: "rango", texto: "Personalizado" },
];

function iso(fecha) {
  const local = new Date(fecha.getTime() - fecha.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

function haceDias(dias) {
  const fecha = new Date();
  fecha.setDate(fecha.getDate() - dias);
  return iso(fecha);
}

function CampoFecha({ etiqueta, valor, maximo, onCambiar }) {
  return (
    <View style={estilos.campoFecha}>
      <Text style={estilos.etiquetaCampo}>{etiqueta}</Text>
      <View style={estilos.campo}>
        <Feather name="calendar" size={15} color={colores.textoSuave} />
        {Platform.OS === "web"
          ? createElement("input", {
            type: "date",
            "aria-label": etiqueta,
            value: valor,
            max: maximo,
            onChange: (e) => onCambiar(e.target.value),
            style: { flex: 1, marginLeft: 8, border: "none", outline: "none", background: "transparent", fontSize: 14, color: colores.texto, fontFamily: "inherit" },
          })
          : <TextInput accessibilityLabel="AAAA-MM-DD" style={estilos.entrada} value={valor} onChangeText={onCambiar} placeholder="AAAA-MM-DD" />}
      </View>
    </View>
  );
}

export default function MetricasComercio({ token, nombre, onSesionVencida, onIr }) {
  const { celular } = useMedidas();
  const [filtro, setFiltro] = useState({ periodo: "90" });
  const [personalizado, setPersonalizado] = useState(false);
  const [desde, setDesde] = useState(haceDias(29));
  const [hasta, setHasta] = useState(haceDias(0));
  const [datos, setDatos] = useState(null);
  const [descargando, setDescargando] = useState(false);

  function fallo(e, titulo) {
    if (e.codigo === "sesion") onSesionVencida(e.mensaje);
    else avisar(titulo, e.mensaje);
  }

  useEffect(() => {
    setDatos(null);
    metricasComercio(filtro, token).then(setDatos).catch((e) => fallo(e, "Métricas"));
  }, [filtro]);

  function elegir(clave) {
    if (clave === "rango") {
      setPersonalizado(true);
      return;
    }
    setPersonalizado(false);
    setFiltro({ periodo: clave });
  }

  function aplicarRango() {
    if (!desde || !hasta) {
      avisar("Rango de fechas", "Completá las dos fechas.");
      return;
    }
    if (desde > hasta) {
      avisar("Rango de fechas", "La fecha desde tiene que ser anterior o igual a la fecha hasta.");
      return;
    }
    setFiltro({ periodo: "rango", desde, hasta });
  }

  async function descargar() {
    if (Platform.OS !== "web") {
      avisarInfo("Informe", "Por ahora el informe se descarga desde la versión web.");
      return;
    }
    setDescargando(true);
    try {
      const blob = await informeComercio(filtro, token);
      const nombreArchivo = `metricas-voyage-${datos.desde}_a_${datos.hasta}.pdf`;
      const url = URL.createObjectURL(blob);
      const enlace = document.createElement("a");
      enlace.href = url;
      enlace.download = nombreArchivo;
      document.body.appendChild(enlace);
      enlace.click();
      enlace.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      avisarExito("Informe descargado", nombreArchivo);
    } catch (e) {
      fallo(e, "Informe");
    } finally {
      setDescargando(false);
    }
  }

  const activo = personalizado ? "rango" : filtro.periodo;

  return (
    <MarcoComercio nombre={nombre} actual="Métricas" onIr={onIr} token={token} onSesionVencida={onSesionVencida}>
      <View style={[estilos.encabezado, celular && { flexDirection: "column", alignItems: "flex-start" }]}>
        <View style={{ flexShrink: 1 }}>
          <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Métricas</Text>
            <AyudaPantalla tema="metricas" />
          </View>
          <Text style={estilos.subtitulo}>{datos ? `${datos.nombre_local} · ${datos.texto_periodo}` : " "}</Text>
        </View>
        <View style={estilos.acciones}>
          <View style={estilos.selector}>
            {PERIODOS.map((p) => (
              <Pressable accessibilityRole="button" key={p.clave} style={[estilos.opcion, activo === p.clave && estilos.opcionActiva]} onPress={() => elegir(p.clave)}>
                <Text style={[estilos.textoOpcion, activo === p.clave && estilos.textoOpcionActiva]}>{p.texto}</Text>
              </Pressable>
            ))}
          </View>
          <Pressable accessibilityRole="button" style={[estilos.botonInforme, (!datos || descargando) && { opacity: 0.6 }]} disabled={!datos || descargando} onPress={descargar}>
            {descargando ? <ActivityIndicator size="small" color={colores.sobreBordo} /> : <Feather name="download" size={16} color={colores.sobreBordo} />}
            <Text style={estilos.textoBoton}>Descargar informe</Text>
          </Pressable>
          <BotonExcel obtener={() => excelComercio(filtro, token)} nombre={datos ? `metricas-voyage-${datos.desde}_a_${datos.hasta}.xlsx` : ""}
            deshabilitado={!datos} onError={(e) => fallo(e, "Excel")} />
        </View>
      </View>

      {personalizado && (
        <View style={[estilos.barraRango, celular && { flexDirection: "column", alignItems: "stretch" }]}>
          <CampoFecha etiqueta="Desde" valor={desde} maximo={hasta || haceDias(0)} onCambiar={setDesde} />
          <CampoFecha etiqueta="Hasta" valor={hasta} maximo={haceDias(0)} onCambiar={setHasta} />
          <Pressable accessibilityRole="button" style={estilos.botonAplicar} onPress={aplicarRango}>
            <Feather name="check" size={16} color={colores.sobreBordo} />
            <Text style={estilos.textoBoton}>Aplicar</Text>
          </Pressable>
          <Text style={[estilos.ayuda, { flexBasis: 160, flexGrow: 1 }]}>Hasta un año.</Text>
        </View>
      )}

      {!datos ? (
        <ActivityIndicator color={colores.bordo} style={{ marginTop: 60 }} />
      ) : (
        <View style={estilos.fila}>
          <View style={estilos.columna}>
            <TendenciaCanjes datos={datos.tendencia} />
            <PerfilesClientes datos={datos.perfiles} />
          </View>
          <View style={estilos.columna}>
            <ResumenPeriodo datos={datos.resumen} />
            <HorasPico datos={datos.horas_pico} />
          </View>
        </View>
      )}
    </MarcoComercio>
  );
}

const estilos = StyleSheet.create({
  encabezado: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 16, marginBottom: 22 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, marginTop: 4 },
  acciones: { flexDirection: "row", alignItems: "center", gap: 10, flexWrap: "wrap" },
  selector: { flexDirection: "row", padding: 4, borderRadius: 14, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  opcion: { paddingHorizontal: 14, height: 36, borderRadius: 10, alignItems: "center", justifyContent: "center" },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcion: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  textoOpcionActiva: { color: colores.sobreBordo },
  botonInforme: { flexDirection: "row", alignItems: "center", gap: 8, height: 46, paddingHorizontal: 18, borderRadius: 23, backgroundColor: colores.bordo },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.sobreBordo },
  barraRango: { flexDirection: "row", alignItems: "flex-end", flexWrap: "wrap", gap: 14, padding: 16, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 20 },
  campoFecha: { width: 200, maxWidth: "100%" },
  etiquetaCampo: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto, marginBottom: 6 },
  campo: { flexDirection: "row", alignItems: "center", height: 44, paddingHorizontal: 12, borderRadius: 12, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.fondo },
  entrada: { flex: 1, marginLeft: 8, fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  botonAplicar: { flexDirection: "row", alignItems: "center", gap: 8, height: 44, paddingHorizontal: 18, borderRadius: 12, backgroundColor: colores.bordo },
  ayuda: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  fila: { flexDirection: "row", flexWrap: "wrap", alignItems: "flex-start", gap: 20, marginBottom: 32 },
  columna: { flexGrow: 1, flexBasis: 360, gap: 20 },
});