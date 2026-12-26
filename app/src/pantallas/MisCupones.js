import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import Paginador from "../componentes/Paginador";
import { misCupones } from "../api";
import { colores, fuentes, tono } from "../tema";

function fechaCorta(iso) {
  const [, mes, dia] = iso.slice(0, 10).split("-");
  return `${dia}/${mes}`;
}

function faltaPara(vencimiento) {
  const minutos = Math.max(0, Math.floor((new Date(vencimiento) - new Date()) / 60000));
  return `${Math.floor(minutos / 60)} h ${minutos % 60} min`;
}

export default function MisCupones({ token, onVolver, onAbrir, onSesionVencida }) {
  const [pestania, setPestania] = useState("Disponibles");
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    misCupones(pagina, token)
      .then((respuesta) => { setDatos(respuesta); setError(null); })
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e.mensaje)));
  }, [pagina]);

  return (
    <ScrollView style={estilos.pantalla} contentContainerStyle={estilos.contenido}>
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <View>
          <Text style={estilos.titulo} accessibilityRole="header">Cupones</Text>
          <Text style={estilos.subtitulo}>Descuentos de comercios aliados</Text>
        </View>
      </View>

      {!!error && <Text style={estilos.error}>{error}</Text>}
      {!datos && !error && <ActivityIndicator style={{ margin: 32 }} color={colores.bordo} />}

      {datos && (
        <>
          <View style={estilos.segmento}>
            {[["Disponibles", datos.disponibles.length], ["Usados", datos.usados.total]].map(([nombre, cantidad]) => (
              <Pressable accessibilityRole="button" key={nombre} style={[estilos.opcion, pestania === nombre && estilos.opcionActiva]} onPress={() => setPestania(nombre)}>
                <Text style={[estilos.textoOpcion, pestania === nombre && { color: colores.sobreBordo }]}>{nombre} ({cantidad})</Text>
              </Pressable>
            ))}
          </View>

          {pestania === "Disponibles" && (
            <>
              {datos.disponibles.length === 0 && (
                <Text style={estilos.vacio}>Todavía no hay cupones en tus viajes confirmados.</Text>
              )}
              {datos.disponibles.map((c) => (
                <Pressable accessibilityRole="button" key={`${c.cuit}-${c.id_promocion}`} style={estilos.cupon} onPress={() => onAbrir(c)}>
                  <View style={estilos.talon}>
                    <Text style={estilos.beneficio} numberOfLines={2}>{c.beneficio.replace(" off", "")}</Text>
                    {c.beneficio.endsWith(" off") && <Text style={estilos.off}>OFF</Text>}
                  </View>
                  <View style={estilos.cuerpo}>
                    <Text style={estilos.nombre} numberOfLines={1}>{c.titulo_promo}</Text>
                    <Text style={estilos.detalle} numberOfLines={1}>{c.nombre_local} · vence {fechaCorta(c.fecha_fin)}</Text>
                    {c.codigo_pendiente ? (
                      <Text style={estilos.codigo}>
                        {c.codigo_pendiente.codigo_temporal} · vence en {faltaPara(c.codigo_pendiente.vencimiento)}
                      </Text>
                    ) : (
                      <Text style={estilos.enViaje}>En tu {c.en_itinerario} · {c.ciudad}</Text>
                    )}
                  </View>
                  <Feather name="chevron-right" size={20} color={colores.textoSuave} />
                </Pressable>
              ))}
              <Text style={estilos.ayuda}>Los cupones aparecen según los lugares de tus itinerarios.</Text>
            </>
          )}

          {pestania === "Usados" && (
            <>
              {datos.usados.cupones.length === 0 && <Text style={estilos.vacio}>Todavía no usaste ningún cupón.</Text>}
              {datos.usados.cupones.map((c) => (
                <View key={c.codigo_temporal} style={[estilos.cupon, estilos.usado]}>
                  <View style={[estilos.talon, { backgroundColor: colores.segmento }]}>
                    <Text style={[estilos.beneficio, { color: colores.textoSuave }]} numberOfLines={2}>{c.beneficio.replace(" off", "")}</Text>
                  </View>
                  <View style={estilos.cuerpo}>
                    <Text style={estilos.nombre} numberOfLines={1}>{c.titulo_promo}</Text>
                    <Text style={estilos.detalle} numberOfLines={1}>{c.nombre_local} · usado el {fechaCorta(c.fecha)}</Text>
                    <Text style={estilos.detalle}>{c.codigo_temporal}</Text>
                  </View>
                </View>
              ))}
              <Paginador pagina={datos.usados.pagina} paginas={datos.usados.paginas} total={datos.usados.total} porPagina={datos.usados.por_pagina} onCambiar={setPagina} />
            </>
          )}
        </>
      )}
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 20 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 24, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  segmento: { flexDirection: "row", padding: 4, borderRadius: 24, backgroundColor: colores.segmento, marginBottom: 18 },
  opcion: { flex: 1, height: 40, borderRadius: 20, alignItems: "center", justifyContent: "center" },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcion: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  cupon: {
    flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 12, paddingRight: 14, borderRadius: 18, overflow: "hidden",
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  usado: { opacity: 0.85 },
  talon: { width: 84, alignSelf: "stretch", alignItems: "center", justifyContent: "center", backgroundColor: colores.bordo, paddingVertical: 16 },
  beneficio: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.sobreBordo, textAlign: "center" },
  off: { fontFamily: fuentes.negrita, fontSize: 11, letterSpacing: 1, color: tono("#d8c3aa") },
  cuerpo: { flex: 1, paddingVertical: 14 },
  nombre: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 3 },
  enViaje: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.bordo, marginTop: 6 },
  codigo: { fontFamily: fuentes.negrita, fontSize: 12.5, color: tono("#7a5a12"), marginTop: 6 },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, textAlign: "center", paddingVertical: 24 },
  ayuda: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, textAlign: "center", marginTop: 8 },
  error: { fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
});