import { useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import BuscadorComercio from "./BuscadorComercio";
import Campanita from "./Campanita";
import SelectorTema from "./SelectorTema";
import SesionesAbiertas from "./SesionesAbiertas";
import { iniciales } from "../pantallas/Perfil";
import { avisarInfo } from "../avisar";
import { colores, fuentes } from "../tema";
import { useMedidas } from "../medidas";

const DESTINOS = ["Panel", "Promociones", "Canjes", "Métricas"];
const MENU = [
  { titulo: "Panel", icono: "grid" },
  { titulo: "Promociones", icono: "tag" },
  { titulo: "Canjes", icono: "check-square" },
  { titulo: "Métricas", icono: "bar-chart-2" },
  { titulo: "Mi comercio", icono: "shopping-bag" },
];

export default function MarcoComercio({ nombre, actual, children, onIr, token, onSesionVencida }) {
  const { menuArriba, celular } = useMedidas();
  const [menuAbierto, setMenuAbierto] = useState(false);
  const [verSesiones, setVerSesiones] = useState(false);
  
  function abrirDestino(destino) {
    if (destino === "comercio:panel") onIr?.("Panel");
    else if (destino === "comercio:canjes") onIr?.("Canjes");
    else if (destino.startsWith("comercio:promocion")) onIr?.("Promociones");
  }
  return (
    <View style={[estilos.marco, menuArriba && { flexDirection: "column" }]}>
      {menuArriba && menuAbierto && <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondoMenu} onPress={() => setMenuAbierto(false)} />}
      {(!menuArriba || menuAbierto) && (
      <View style={[estilos.menu, menuArriba && estilos.menuArriba]}>
        <ScrollView contentContainerStyle={estilos.contenidoMenu} showsVerticalScrollIndicator={false}>
        {!menuArriba && <Text style={estilos.voyage}>Voyage</Text>}
        {!menuArriba && <Text style={estilos.panel}>PANEL DE COMERCIO</Text>}

        <View style={estilos.items}>
          {MENU.map((item) => {
            const activo = item.titulo === actual;
            return (
              <Pressable accessibilityRole="button"
                key={item.titulo}
                style={[estilos.item, activo && estilos.itemActivo]}
                onPress={() => {
                  if (activo && !(onIr && DESTINOS.includes(item.titulo))) return;
                  setMenuAbierto(false);
                  if (onIr && DESTINOS.includes(item.titulo)) onIr(item.titulo);
                  else avisarInfo(item.titulo, "Es otro caso de uso y todavía no está programado.");
                }}
              >
                <Feather name={item.icono} size={18} color={activo ? colores.sobreBordo : colores.textoSuave} />
                <Text style={[estilos.textoItem, activo && estilos.textoItemActivo]}>{item.titulo}</Text>
              </Pressable>
            );
          })}
        </View>
        <Pressable accessibilityRole="button" style={estilos.sesiones} onPress={() => setVerSesiones(true)}>
          <Feather name="monitor" size={16} color={colores.textoSuave} />
          <Text style={estilos.textoSesiones}>Sesiones abiertas</Text>
        </Pressable>

        <View style={estilos.tema}>
          <SelectorTema compacto />
        </View>
        <View style={estilos.cuenta}>
          <View style={estilos.avatar}>
            <Text style={estilos.textoAvatar}>{iniciales(nombre)}</Text>
          </View>
          <Text style={[estilos.nombreCuenta, { flex: 1 }]} numberOfLines={1}>{nombre}</Text>
        </View>
        </ScrollView>
      </View>

      )}
      <View style={estilos.principal}>
        <View style={[estilos.barra, menuArriba && estilos.barraArriba]}>
          {menuArriba && (
            <Pressable accessibilityRole="button" style={estilos.marcaArriba} onPress={() => setMenuAbierto(!menuAbierto)}>
              <Feather name={menuAbierto ? "x" : "menu"} size={22} color={colores.bordo} />
              <Text style={estilos.voyageArriba}>Voyage</Text>
            </Pressable>
          )}
          {!!token && (
            <BuscadorComercio token={token} onSesionVencida={onSesionVencida} estilo={menuArriba ? estilos.buscadorArriba : estilos.buscador} />
          )}
          {!!token && <Campanita token={token} onSesionVencida={onSesionVencida} onDestino={abrirDestino} />}
          <View style={estilos.avatarChico}>
            <Text style={estilos.textoAvatarChico}>{iniciales(nombre)}</Text>
          </View>
          {!celular && <Text style={estilos.nombreBarra}>{(nombre || "").split(" ")[0]}</Text>}
        </View>
        <ScrollView contentContainerStyle={[estilos.contenido, menuArriba && estilos.contenidoArriba]} keyboardShouldPersistTaps="handled">
          {children}
        </ScrollView>
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  marco: { flex: 1, flexDirection: "row", backgroundColor: colores.fondo },
  menu: {
    width: 240, paddingHorizontal: 16, paddingTop: 32, paddingBottom: 24,
    backgroundColor: colores.tarjeta, borderRightWidth: 1, borderRightColor: colores.borde,
  },
  voyage: { fontFamily: fuentes.titulo, fontSize: 26, color: colores.bordo, marginLeft: 16 },
  panel: { fontFamily: fuentes.negrita, fontSize: 9, letterSpacing: 1, color: colores.textoSuave, marginLeft: 16, marginTop: 4 },
  contenidoMenu: { flexGrow: 1 },
  items: { marginTop: 40, marginBottom: 16, gap: 6, flexGrow: 1 },
  item: { flexDirection: "row", alignItems: "center", gap: 14, height: 44, paddingHorizontal: 16, borderRadius: 12 },
  itemActivo: { backgroundColor: colores.bordo },
  textoItem: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto },
  textoItemActivo: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  sesiones: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 14, paddingVertical: 10, marginBottom: 10, borderRadius: 12 },
  textoSesiones: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  tema: { marginBottom: 18 },
  cuenta: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 16 },
  avatar: { width: 36, height: 36, borderRadius: 18, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoAvatar: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.sobreBordo },
  nombreCuenta: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  principal: { flex: 1 },
  menuArriba: { position: "absolute", top: 73, left: 0, bottom: 0, width: 280, maxWidth: "85%", zIndex: 20, paddingTop: 0 },
  barraArriba: { paddingHorizontal: 16 },
  marcaArriba: { flexDirection: "row", alignItems: "center", gap: 12, marginRight: "auto", flexShrink: 0 },
  voyageArriba: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.bordo },
  contenidoArriba: { paddingHorizontal: 16, paddingTop: 20 },
  fondoMenu: { position: "absolute", top: 73, left: 0, right: 0, bottom: 0, zIndex: 19, backgroundColor: "rgba(40, 20, 15, 0.35)" },
  buscador: { marginRight: "auto" },
  buscadorArriba: { marginHorizontal: 4 },
  barra: {
    zIndex: 10, height: 73, paddingHorizontal: 40, flexDirection: "row", alignItems: "center", justifyContent: "flex-end", gap: 10,
    borderBottomWidth: 1, borderBottomColor: colores.borde, backgroundColor: colores.tarjeta,
  },
  avatarChico: { width: 32, height: 32, borderRadius: 16, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoAvatarChico: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.sobreBordo },
  nombreBarra: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  contenido: { width: "100%", maxWidth: 1208, alignSelf: "center", paddingHorizontal: 48, paddingTop: 26, paddingBottom: 48 },
});