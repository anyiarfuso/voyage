import { useEffect, useState } from "react";
import { Modal, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import ListaNotificaciones from "./ListaNotificaciones";
import { notificacionesNoLeidas } from "../api";
import { colores, fuentes } from "../tema";

const CADA_CUANTO = 60000;

export default function Campanita({ token, onAbrir, onDestino, onSesionVencida, estilo, visible }) {
  const [cantidad, setCantidad] = useState(0);
  const [abierta, setAbierta] = useState(false);

  function actualizar() {
    notificacionesNoLeidas(token)
      .then((datos) => setCantidad(datos.no_leidas))
      .catch((e) => e.codigo === "sesion" && onSesionVencida?.(e.mensaje));
  }

  useEffect(() => {
    actualizar();
    const intervalo = setInterval(actualizar, CADA_CUANTO);
    return () => clearInterval(intervalo);
  }, []);
  
  useEffect(() => {
    if (visible) actualizar();
  }, [visible]);

  return (
    <>
      <Pressable accessibilityRole="button" style={[estilos.boton, estilo]} onPress={() => (onAbrir ? onAbrir() : setAbierta(true))} accessibilityLabel="Notificaciones">
        <Feather name="bell" size={20} color={colores.texto} />
        {cantidad > 0 && (
          <View style={estilos.globo}>
            <Text style={estilos.numero}>{cantidad > 9 ? "9+" : cantidad}</Text>
          </View>
        )}
      </Pressable>

      {!onAbrir && abierta && (
        <Modal transparent animationType="fade" visible onRequestClose={() => setAbierta(false)}>
          <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={() => { setAbierta(false); actualizar(); }} />
          <View style={estilos.panel}>
            <View style={estilos.encabezado}>
              <Text style={estilos.titulo} accessibilityRole="header">Notificaciones</Text>
              <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={() => { setAbierta(false); actualizar(); }} hitSlop={10}>
                <Feather name="x" size={20} color={colores.textoSuave} />
              </Pressable>
            </View>
            <ScrollView>
              <ListaNotificaciones token={token} onSesionVencida={onSesionVencida} onCambio={setCantidad} compacta onAbrir={onDestino && ((d) => { setAbierta(false); actualizar(); onDestino(d); })}/>
            </ScrollView>
          </View>
        </Modal>
      )}
    </>
  );
}

const estilos = StyleSheet.create({
  boton: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  globo: {
    position: "absolute", top: -4, right: -4, minWidth: 18, height: 18, paddingHorizontal: 4, borderRadius: 9,
    backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  numero: { fontFamily: fuentes.negrita, fontSize: 10.5, color: colores.sobreBordo },
  fondo: { ...StyleSheet.absoluteFillObject, backgroundColor: "rgba(40, 20, 15, 0.2)" },
  panel: {
    position: "absolute", top: 76, right: 16, width: 408, maxWidth: "92%", maxHeight: "80%", padding: 18, borderRadius: 20,
    backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde,
    shadowColor: "#000", shadowOpacity: 0.15, shadowRadius: 20, shadowOffset: { width: 0, height: 8 },
  },
  encabezado: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 6 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
});