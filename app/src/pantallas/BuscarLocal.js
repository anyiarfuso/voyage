import { createElement, useEffect, useState } from "react";
import { ActivityIndicator, Platform, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import BarraComercio from "../componentes/BarraComercio";
import { buscarLocales, seleccionarLocal } from "../api";
import { avisarInfo } from "../avisar";
import { colores, fuentes, tono } from "../tema";
import { useMedidas } from "../medidas";

function Mapa({ local, chico }) {
  if (Platform.OS !== "web") {
    return <View style={[estilos.mapa, chico && estilos.mapaChico]} />;
  }
  if (!local) {
    return (
      <View style={[estilos.mapa, estilos.mapaVacio]}>
        <Feather name="map-pin" size={28} color={colores.textoClaro} />
        <Text style={estilos.textoMapaVacio}>Elegí tu local para verlo en el mapa</Text>
      </View>
    );
  }
  const margen = 0.004;
  const caja = [local.longitud - margen, local.latitud - margen, local.longitud + margen, local.latitud + margen].join(",");
  const url = `https://www.openstreetmap.org/export/embed.html?bbox=${caja}&layer=mapnik&marker=${local.latitud},${local.longitud}`;
  return (
    <View style={[estilos.mapa, chico && estilos.mapaChico]}>
      {createElement("iframe", {
        title: "Mapa del local",
        src: url,
        style: { border: 0, width: "100%", height: "100%", borderRadius: 20 },
        referrerPolicy: "no-referrer",
        sandbox: "allow-scripts allow-same-origin",
      })}
    </View>
  );
}

export default function BuscarLocal({ token, nombre, onContinuar, onSesionVencida }) {
  const [texto, setTexto] = useState("");
  const [locales, setLocales] = useState([]);
  const [buscando, setBuscando] = useState(false);
  const [elegido, setElegido] = useState(null);
  const [error, setError] = useState(null);
  const [cargando, setCargando] = useState(false);
  const { ancho } = useMedidas();
  const angosto = ancho < 1100;

  useEffect(() => {
    if (texto.trim().length < 2) {
      setLocales([]);
      return;
    }
    let vigente = true;
    setBuscando(true);
    const espera = setTimeout(() => {
      buscarLocales(texto.trim(), token)
        .then((resultado) => vigente && setLocales(resultado))
        .catch((e) => {
          if (!vigente) return;
          if (e.codigo === "sesion") onSesionVencida(e.mensaje);
          else setError(e);
        })
        .finally(() => vigente && setBuscando(false));
    }, 350);
    return () => {
      vigente = false;
      clearTimeout(espera);
    };
  }, [texto]);

  function elegir(local) {
    setError(null);
    setElegido(local);
  }

  async function continuar() {
    if (!elegido) {
      setError({ mensaje: "Elegí tu local de la lista" });
      return;
    }
    setError(null);
    setCargando(true);
    try {
      const formulario = await seleccionarLocal(elegido.id_poi, token);
      onContinuar(formulario);
      return;
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      setError(e);
    }
    setCargando(false);
  }

  return (
    <ScrollView contentContainerStyle={estilos.pagina}>
      <BarraComercio nombre={nombre} paso={1} />
      <View style={estilos.cuerpo}>
        <View style={estilos.columna}>
          <Text style={estilos.titulo} accessibilityRole="header">Buscá tu local</Text>
          <Text style={estilos.subtitulo}>Así los viajeros lo encuentran en sus itinerarios.</Text>

          <View style={estilos.campo}>
            <Feather name="search" size={18} color={colores.textoSuave} />
            <TextInput accessibilityLabel="Nombre de tu local"
              style={estilos.entrada}
              value={texto}
              onChangeText={(valor) => {
                setTexto(valor);
                setElegido(null);
              }}
              placeholder="Nombre de tu local"
              placeholderTextColor={colores.textoClaro}
              maxLength={100}
              autoCorrect={false}
            />
            {buscando && <ActivityIndicator size="small" color={colores.bordo} />}
          </View>

          {locales.map((local) => {
            const seleccionado = elegido?.id_poi === local.id_poi;
            const detalle = [local.direccion_fisica, local.nombre_categoria].filter(Boolean).join(" · ");
            return (
              <Pressable accessibilityRole="button"
                key={local.id_poi}
                style={[estilos.resultado, seleccionado && estilos.resultadoElegido]}
                onPress={() => elegir(local)}
              >
                <Feather name="map-pin" size={18} color={seleccionado ? colores.bordo : colores.textoSuave} />
                <View style={estilos.textosResultado}>
                  <Text style={estilos.nombreLocal}>{local.nombre}</Text>
                  <Text style={estilos.direccion}>{detalle}</Text>
                  {local.vinculado && <Text style={estilos.vinculado}>Ya está vinculado a un comercio</Text>}
                </View>
                {seleccionado && <Feather name="check-circle" size={18} color={colores.bordo} />}
              </Pressable>
            );
          })}

          {texto.trim().length >= 2 && !buscando && locales.length === 0 && (
            <Text style={estilos.sinResultados}>No encontramos locales con ese nombre.</Text>
          )}

          <Pressable accessibilityRole="button"
            style={estilos.contactanos}
            onPress={() => avisarInfo("¿No aparece tu local?", "Solicitar el alta de un local es otro caso de uso (CUU16) y todavía no está programado.")}
          >
            <Feather name="help-circle" size={16} color={colores.textoSuave} />
            <Text style={estilos.textoContactanos}>
              ¿No aparece tu local? <Text style={estilos.enlace}>Contactanos</Text>
            </Text>
          </Pressable>

          {error && (
            <View style={estilos.error}>
              <Feather name="alert-triangle" size={18} color={colores.error} />
              <Text style={estilos.textoError}>{error.mensaje}</Text>
            </View>
          )}

          {angosto && elegido && <Mapa local={elegido} chico />}

          <View style={estilos.espacio} />

          <Pressable accessibilityRole="button" style={[estilos.botonPrimario, cargando && { opacity: 0.7 }]} onPress={continuar} disabled={cargando}>
            {cargando ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoPrimario}>Continuar</Text>}
          </Pressable>
        </View>

        {!angosto && <Mapa local={elegido} />}
      </View>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  pagina: { flexGrow: 1, backgroundColor: colores.fondo, paddingBottom: 48 },
  cuerpo: { flexDirection: "row", flexWrap: "wrap", justifyContent: "center", gap: 40, paddingHorizontal: 16 },
  columna: { width: 440, maxWidth: "100%" },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto, marginBottom: 6 },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave, marginBottom: 22 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 52, paddingHorizontal: 16, marginBottom: 14,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  entrada: { flex: 1, minWidth: 0, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  resultado: {
    flexDirection: "row", alignItems: "center", gap: 14, minHeight: 64, paddingHorizontal: 16, paddingVertical: 10,
    marginBottom: 12, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  resultadoElegido: { borderColor: colores.bordo, borderWidth: 2 },
  textosResultado: { flex: 1, gap: 3 },
  nombreLocal: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  direccion: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  vinculado: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.error },
  sinResultados: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, marginBottom: 12 },
  contactanos: { flexDirection: "row", alignItems: "center", gap: 10, marginTop: 20, marginLeft: 6 },
  textoContactanos: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  enlace: { fontFamily: fuentes.negrita, color: colores.bordo, textDecorationLine: "underline" },
  error: {
    flexDirection: "row", alignItems: "center", gap: 12, marginTop: 20,
    backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14,
  },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  espacio: { flex: 1, minHeight: 24 },
  botonPrimario: { height: 50, borderRadius: 25, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  mapa: {
    width: 560, maxWidth: "100%", height: 598, borderRadius: 20, overflow: "hidden",
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  mapaVacio: { alignItems: "center", justifyContent: "center", gap: 10 },
  mapaChico: { width: "100%", height: 240, marginTop: 8 },
  textoMapaVacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoClaro },
});