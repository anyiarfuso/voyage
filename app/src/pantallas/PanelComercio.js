import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import Etiqueta from "../componentes/Etiqueta";
import MarcoComercio from "../componentes/MarcoComercio";


import { ultimosCanjes, validarCodigoCanje } from "../api";
import { avisarExito } from "../avisar";
import { useMedidas } from "../medidas";
import { colores, fuentes, tono } from "../tema";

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

export default function PanelComercio({ token, nombre, onSesionVencida, onIr }) {
  const { celular } = useMedidas();
  const [datos, setDatos] = useState(null);
  const [errorInicial, setErrorInicial] = useState(null);
  const [codigo, setCodigo] = useState("");
  const [resultado, setResultado] = useState(null);
  const [error, setError] = useState(null);
  const [validando, setValidando] = useState(false);

  function cargar() {
    ultimosCanjes(token)
      .then(setDatos)
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setErrorInicial(e)));
  }

  useEffect(cargar, []);

  async function validar() {
    setError(null);
    setResultado(null);
    if (!codigo.trim()) {
      setError({ mensaje: "Ingresá el código que te muestra el viajero" });
      return;
    }
    setValidando(true);
    try {
      const respuesta = await validarCodigoCanje(codigo.trim(), token);
      setResultado(respuesta);
      setCodigo("");
      avisarExito(respuesta.resultado, `${respuesta.beneficio} · ${respuesta.titulo_promo}`);
      cargar();
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      setError(e);
      if (e.codigo === "3.c") cargar();
    }
    setValidando(false);
  }

  const primerNombre = (nombre || "").split(" ")[0];

  return (
    <MarcoComercio nombre={nombre} actual="Panel" onIr={onIr} token={token} onSesionVencida={onSesionVencida}>
      <View style={estilos.encabezado}>
        <View style={{ flex: 1, minWidth: 220 }}>
          <Text style={estilos.titulo} accessibilityRole="header">Hola, {primerNombre}</Text>
          {datos && <Text style={estilos.subtitulo}>{datos.nombre_local} · Comercio activo</Text>}
        </View>
        <Pressable accessibilityRole="button" style={estilos.botonMetricas} onPress={() => onIr("Métricas")}>
          <Feather name="bar-chart-2" size={18} color={colores.bordo} />
          <Text style={estilos.textoBotonMetricas}>Ver métricas</Text>
        </Pressable>
        <Pressable accessibilityRole="button" style={estilos.botonNueva} onPress={() => onIr("Nueva promoción")}>
          <Feather name="plus" size={18} color={colores.sobreBordo} />
          <Text style={estilos.textoBotonNueva}>Nueva promoción</Text>
        </Pressable>
      </View>

      {errorInicial ? (
        <View style={[estilos.error, { maxWidth: 520 }]}>
          <Feather name="alert-triangle" size={18} color={colores.error} />
          <Text style={estilos.textoError}>{errorInicial.mensaje}</Text>
        </View>
      ) : (
        <>
          
          
          <View style={estilos.validar}>
            <Text style={estilos.tituloTarjeta}>Validar código de cliente</Text>
            <Text style={estilos.ayuda}>Pedile el código al viajero e ingresalo antes de cobrar.</Text>
            <View style={[estilos.filaCodigo, celular && { flexDirection: "column" }]}>
              <TextInput accessibilityLabel="BAR-7K2Q9M"
                style={estilos.entrada}
                value={codigo}
                onChangeText={(texto) => { setCodigo(texto.toUpperCase()); setError(null); }}
                placeholder="BAR-7K2Q9M"
                placeholderTextColor={colores.textoClaro}
                autoCapitalize="characters"
                autoCorrect={false}
                maxLength={30}
                onSubmitEditing={validar}
              />
              <Pressable accessibilityRole="button" style={[estilos.botonValidar, validando && { opacity: 0.7 }]} onPress={validar} disabled={validando}>
                {validando ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoValidar}>Validar</Text>}
              </Pressable>
            </View>

            {resultado && (
              <View style={estilos.valido}>
                <Feather name="check-circle" size={18} color={tono("#3f6646")} />
                <View style={{ flex: 1 }}>
                  <Text style={estilos.textoValido}>Canje válido · aplicá el descuento</Text>
                  <Text style={estilos.promoValida}>{resultado.beneficio} · {resultado.titulo_promo}</Text>
                  <Text style={estilos.condiciones}>
                    {[
                      resultado.descripcion,
                      resultado.compra_minima ? `Compra mínima $ ${Number(resultado.compra_minima).toLocaleString("es-AR")}` : null,
                      resultado.dias_validos.length ? `Válido: ${resultado.dias_validos.join(", ")}` : null,
                    ].filter(Boolean).join(" · ")}
                  </Text>
                </View>
              </View>
            )}

            {error && (
              <View style={estilos.error}>
                <Feather name="alert-triangle" size={18} color={colores.error} />
                <Text style={estilos.textoError}>{error.mensaje}</Text>
              </View>
            )}
          </View>
          <Text style={estilos.tituloSeccion}>Últimos canjes</Text>
          <View style={estilos.tabla}>
            <View style={estilos.filaTitulos}>
              <Text style={[estilos.columna, { width: 130 }]}>CÓDIGO</Text>
              <Text style={[estilos.columna, { flex: 1 }]}>PROMOCIÓN</Text>
              {!celular && <Text style={[estilos.columna, { width: 120 }]}>FECHA</Text>}
              <Text style={[estilos.columna, { width: 100 }]}>ESTADO</Text>
            </View>
            {!datos && <ActivityIndicator style={{ margin: 20 }} color={colores.bordo} />}
            {datos && datos.canjes.length === 0 && <Text style={estilos.vacio}>Todavía no hay canjes.</Text>}
            {datos?.canjes.map((c) => (
              <View key={c.codigo_temporal} style={estilos.fila}>
                <Text style={[estilos.codigo, { width: 130 }]}>{c.codigo_temporal}</Text>
                <Text style={[estilos.celda, { flex: 1 }]} numberOfLines={1}>{c.titulo_promo}</Text>
                {!celular && <Text style={[estilos.celda, { width: 120 }]}>{fechaCanje(c.fecha)}</Text>}
                <View style={{ width: 100 }}><Etiqueta texto={c.estado} /></View>
              </View>
            ))}
          </View>
        </>
      )}
    </MarcoComercio>
  );
}

const estilos = StyleSheet.create({
  encabezado: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 16, marginBottom: 26 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, marginTop: 4 },
  botonNueva: { flexDirection: "row", alignItems: "center", gap: 8, height: 46, paddingHorizontal: 22, borderRadius: 23, backgroundColor: colores.bordo },
  textoBotonNueva: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  botonMetricas: { flexDirection: "row", alignItems: "center", gap: 8, height: 46, paddingHorizontal: 20, borderRadius: 23, borderWidth: 1.5, borderColor: colores.bordo },
  textoBotonMetricas: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.bordo },
  validar: {
    width: 520, maxWidth: "100%", padding: 24, borderRadius: 20, marginBottom: 32,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  tituloTarjeta: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  ayuda: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 6, marginBottom: 16 },
  filaCodigo: { flexDirection: "row", gap: 12 },
  entrada: {
    flex: 1, minWidth: 0, height: 54, paddingHorizontal: 16, borderRadius: 14, textAlign: "center",
    backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde,
    fontFamily: fuentes.negrita, fontSize: 20, letterSpacing: 2, color: colores.texto, outlineStyle: "none",
  },
  botonValidar: { height: 54, paddingHorizontal: 34, borderRadius: 27, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoValidar: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
  valido: { flexDirection: "row", gap: 12, marginTop: 16, padding: 16, borderRadius: 14, backgroundColor: tono("#dce8d3") },
  textoValido: { fontFamily: fuentes.negrita, fontSize: 14.5, color: tono("#3f6646") },
  promoValida: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto, marginTop: 4 },
  condiciones: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 3 },
  error: { flexDirection: "row", alignItems: "center", gap: 12, marginTop: 16, padding: 14, borderRadius: 14, backgroundColor: tono("#f5d9cf") },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  tituloSeccion: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto, marginBottom: 12 },
  tabla: { backgroundColor: colores.tarjeta, borderRadius: 20, borderWidth: 1, borderColor: colores.borde, paddingHorizontal: 16, paddingVertical: 8 },
  filaTitulos: { flexDirection: "row", alignItems: "center", gap: 12, height: 40, borderBottomWidth: 1, borderBottomColor: colores.borde },
  columna: { fontFamily: fuentes.negrita, fontSize: 11, letterSpacing: 0.6, color: colores.textoSuave },
  fila: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 52, borderBottomWidth: 1, borderBottomColor: colores.borde },
  codigo: { fontFamily: fuentes.negrita, fontSize: 13.5, letterSpacing: 0.5, color: colores.texto },
  celda: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, padding: 16 },
});