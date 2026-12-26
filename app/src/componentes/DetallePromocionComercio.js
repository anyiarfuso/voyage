import { useEffect, useState } from "react";
import { ActivityIndicator, Modal, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import Etiqueta from "./Etiqueta";
import { detallePromocionComercio } from "../api";
import { colores, fuentes, tono } from "../tema";

function fecha(iso) {
  const [anio, mes, dia] = iso.slice(0, 10).split("-");
  return `${dia}/${mes}/${anio}`;
}

function fechaHora(iso) {
  const valor = new Date(iso);
  return `${fecha(iso)} ${valor.toLocaleTimeString("es-AR", { hour: "2-digit", minute: "2-digit" })}`;
}

export default function DetallePromocionComercio({ idPromocion, token, onCerrar, onSesionVencida }) {
  const [detalle, setDetalle] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (idPromocion == null) return;
    setDetalle(null);
    setError(null);
    detallePromocionComercio(idPromocion, token)
      .then(setDetalle)
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e.mensaje)));
  }, [idPromocion]);

  if (idPromocion == null) {
    return null;
  }

  const condiciones = detalle ? [
    detalle.descripcion,
    detalle.compra_minima ? `Compra mínima de $ ${Number(detalle.compra_minima).toLocaleString("es-AR")}` : null,
    detalle.dias_validos.length ? `Válido: ${detalle.dias_validos.join(", ")}` : null,
  ].filter(Boolean) : [];

  return (
    <Modal transparent animationType="fade" visible onRequestClose={onCerrar}>
      <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={onCerrar} />
      <View style={estilos.contenedor} pointerEvents="box-none">
        <View style={estilos.tarjeta}>
          <View style={estilos.encabezado}>
            <Text style={estilos.titulo} accessibilityRole="header">Detalle de la promoción</Text>
            <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={onCerrar} hitSlop={10}>
              <Feather name="x" size={22} color={colores.textoSuave} />
            </Pressable>
          </View>

          {!detalle && !error && <ActivityIndicator style={{ margin: 24 }} color={colores.bordo} />}
          {!!error && <Text style={estilos.error}>{error}</Text>}

          {detalle && (
            <ScrollView>
              <View style={estilos.portada}>
                <Text style={estilos.beneficio}>{detalle.beneficio}</Text>
                <View style={{ flex: 1 }}>
                  <Text style={estilos.nombre}>{detalle.titulo_promo}</Text>
                  <Text style={estilos.detalle}>
                    {detalle.estado}{["Activa", "Programada"].includes(detalle.estado) && !detalle.visible ? " · Oculta para los viajeros" : ""}
                  </Text>
                </View>
              </View>

              {condiciones.map((c) => <Text key={c} style={estilos.condicion}>{c}</Text>)}

              <View style={estilos.datos}>
                <View style={estilos.dato}>
                  <Text style={estilos.etiquetaDato}>Vigencia</Text>
                  <Text style={estilos.valorDato}>{fecha(detalle.fecha_inicio)} al {fecha(detalle.fecha_fin)}</Text>
                </View>
                <View style={estilos.dato}>
                  <Text style={estilos.etiquetaDato}>Canjes</Text>
                  <Text style={estilos.valorDato}>{detalle.canjes.Utilizado} de {detalle.cantidad_max_canjes ?? "∞"}</Text>
                </View>
              </View>

              <View style={estilos.contadores}>
                {Object.entries(detalle.canjes).map(([estado, cantidad]) => (
                  <View key={estado} style={estilos.contador}>
                    <Text style={estilos.numero}>{cantidad}</Text>
                    <Etiqueta texto={estado} />
                  </View>
                ))}
              </View>

              <Text style={estilos.subtitulo}>Últimos códigos</Text>
              {detalle.ultimos_canjes.length === 0 && <Text style={estilos.vacio}>Todavía nadie pidió un código.</Text>}
              {detalle.ultimos_canjes.map((c) => (
                <View key={c.codigo_temporal} style={estilos.fila}>
                  <Text style={estilos.codigo}>{c.codigo_temporal}</Text>
                  <Text style={estilos.fecha}>{fechaHora(c.fecha)}</Text>
                  <Etiqueta texto={c.estado} />
                </View>
              ))}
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
  tarjeta: {
    width: "100%", maxWidth: 560, maxHeight: "90%", padding: 24, borderRadius: 22,
    backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde,
  },
  encabezado: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 16 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 21, color: colores.texto },
  portada: { flexDirection: "row", alignItems: "center", gap: 16, padding: 16, borderRadius: 16, backgroundColor: colores.bordo, marginBottom: 14 },
  beneficio: { fontFamily: fuentes.titulo, fontSize: 28, color: colores.sobreBordo },
  nombre: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  detalle: { fontFamily: fuentes.normal, fontSize: 12.5, color: tono("#d8c3aa"), marginTop: 2 },
  condicion: { fontFamily: fuentes.normal, fontSize: 14, lineHeight: 20, color: colores.texto, marginBottom: 4 },
  datos: { flexDirection: "row", gap: 10, marginTop: 10, marginBottom: 14 },
  dato: { flex: 1, padding: 12, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  etiquetaDato: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  valorDato: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto, marginTop: 4 },
  contadores: { flexDirection: "row", gap: 10, marginBottom: 18 },
  contador: { flex: 1, alignItems: "center", gap: 6, padding: 12, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  numero: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.texto },
  subtitulo: { fontFamily: fuentes.titulo, fontSize: 16, color: colores.texto, marginBottom: 6 },
  vacio: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.textoSuave },
  fila: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 44, borderBottomWidth: 1, borderBottomColor: colores.borde },
  codigo: { fontFamily: fuentes.negrita, fontSize: 13.5, letterSpacing: 0.5, color: colores.texto, width: 110 },
  fecha: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  error: { fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
});