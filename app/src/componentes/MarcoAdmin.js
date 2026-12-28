import { useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import SelectorTema from "./SelectorTema";
import { iniciales } from "../pantallas/Perfil";
import { avisarInfo } from "../avisar";
import { colores, fuentes } from "../tema";
import { useMedidas } from "../medidas";
import Campanita from "./Campanita";
import SesionesAbiertas from "./SesionesAbiertas";
const MENU = [
  { titulo: "Panel", icono: "grid" },
  { titulo: "Solicitudes", icono: "inbox" },
  { titulo: "Mapa de actividad", icono: "map" },
  { titulo: "Calidad de datos", icono: "shield" },
  { titulo: "Servicios externos", icono: "activity" },
  { titulo: "Actividad sospechosa", icono: "alert-octagon" },
  { titulo: "Registro de auditoría", icono: "file-text" },
  { titulo: "Mantenimiento", icono: "tool" },
  { titulo: "Comercios", icono: "shopping-bag" },
  { titulo: "Publicidad", icono: "volume-2" },
  { titulo: "Precios de planes", icono: "dollar-sign" },
  { titulo: "Categorías", icono: "tag" },
  { titulo: "Administradores", icono: "users" },
];

function noProgramado(nombre) {
  avisarInfo(nombre, "Es otro caso de uso y todavía no está programado.");
}

const NAVEGABLES = ["Panel", "Solicitudes", "Mapa de actividad", "Calidad de datos", "Servicios externos", "Actividad sospechosa", "Registro de auditoría", "Mantenimiento"];

function abrirDestino(destino, onIr) {
  if (destino === "admin:panel" && onIr) {
    onIr("Panel");
  } else if (destino.startsWith("admin:servicios") && onIr) {
    onIr("Servicios externos");
  } else if (destino === "admin:sospechosas" && onIr) {
    onIr("Actividad sospechosa");
  } else if (destino === "admin:calidad" && onIr) {
    onIr("Calidad de datos");
  } else if (destino.startsWith("promocion:")) {
    avisarInfo("Promoción reportada", "Moderar una promoción reportada es el CU25 y todavía no está programado.");
  } else if (destino.startsWith("consulta:")) {
    avisarInfo("Consulta de soporte", "Responder consultas de soporte todavía no está programado.");
  }
}

export default function MarcoAdmin({ nombre, actual, pendientes, children, token, onSesionVencida, onIr }) {
  const primerNombre = (nombre || "").split(" ")[0];
  const { menuArriba } = useMedidas();
  const [menuAbierto, setMenuAbierto] = useState(false);
  const [verSesiones, setVerSesiones] = useState(false);
  return (
    <View style={[estilos.marco, menuArriba && { flexDirection: "column" }]}>
      {menuArriba && menuAbierto && <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondoMenu} onPress={() => setMenuAbierto(false)} />}
      {(!menuArriba || menuAbierto) && (
      <View style={[estilos.menu, menuArriba && estilos.menuArriba]}>
        <ScrollView contentContainerStyle={estilos.contenidoMenu} showsVerticalScrollIndicator={false}>
        {!menuArriba && <Text style={estilos.voyage}>Voyage</Text>}
        {!menuArriba && <Text style={estilos.administracion}>ADMINISTRACIÓN VYNTEX</Text>}

        <View style={estilos.items}>
          {MENU.map((item) => {
            const activo = item.titulo === actual;
            return (
              <Pressable accessibilityRole="button"
                key={item.titulo}
                style={[estilos.item, activo && estilos.itemActivo]}
                onPress={() => !activo && (onIr && NAVEGABLES.includes(item.titulo) ? onIr(item.titulo) : noProgramado(item.titulo))}
              >
                <Feather name={item.icono} size={18} color={activo ? colores.sobreBordo : colores.textoSuave} />
                <Text style={[estilos.textoItem, activo && estilos.textoItemActivo]}>{item.titulo}</Text>
                {item.titulo === "Solicitudes" && pendientes > 0 && (
                  <View style={[estilos.contador, activo && estilos.contadorActivo]}>
                    <Text style={[estilos.textoContador, activo && estilos.textoContadorActivo]}>{pendientes}</Text>
                  </View>
                )}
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

        <Pressable accessibilityRole="button" style={estilos.cuenta} onPress={() => noProgramado("Mi cuenta")}>
          <View style={estilos.avatar}>
            <Text style={estilos.textoAvatar}>{iniciales(nombre)}</Text>
          </View>
          <View style={{ flex: 1 }}>
            <Text style={estilos.nombreCuenta} numberOfLines={1}>{nombre}</Text>
            <Text style={estilos.miCuenta}>Mi cuenta</Text>
          </View>
        </Pressable>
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
          {!!token && <Campanita token={token} onSesionVencida={onSesionVencida} onDestino={(d) => abrirDestino(d, onIr)} estilo={{ marginRight: 12 }} />}
          <View style={estilos.usuario}>
            <View style={estilos.avatarChico}>
              <Text style={estilos.textoAvatarChico}>{iniciales(nombre)}</Text>
            </View>
            <Text style={estilos.nombreBarra}>{primerNombre}</Text>
          </View>
        </View>
        <ScrollView contentContainerStyle={[estilos.contenido, menuArriba && estilos.contenidoArriba]} keyboardShouldPersistTaps="handled">
          {children}
        </ScrollView>
      </View>
      {verSesiones && <SesionesAbiertas token={token} onCerrar={() => setVerSesiones(false)} onSesionVencida={onSesionVencida} />}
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
  administracion: { fontFamily: fuentes.negrita, fontSize: 9, letterSpacing: 1, color: colores.textoSuave, marginLeft: 16, marginTop: 4 },
  contenidoMenu: { flexGrow: 1 },
  items: { marginTop: 40, marginBottom: 16, gap: 6, flexGrow: 1 },
  item: { flexDirection: "row", alignItems: "center", gap: 14, height: 44, paddingHorizontal: 16, borderRadius: 12 },
  itemActivo: { backgroundColor: colores.bordo },
  textoItem: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto },
  textoItemActivo: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  contador: { minWidth: 22, height: 22, borderRadius: 11, paddingHorizontal: 6, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  contadorActivo: { backgroundColor: colores.sobreBordo },
  textoContador: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.sobreBordo },
  textoContadorActivo: { color: colores.bordo },
  sesiones: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 14, paddingVertical: 10, marginBottom: 10, borderRadius: 12 },
  textoSesiones: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  tema: { marginBottom: 18 },
  cuenta: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 16 },
  avatar: { width: 36, height: 36, borderRadius: 18, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoAvatar: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.sobreBordo },
  nombreCuenta: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  miCuenta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  principal: { flex: 1 },
  menuArriba: { position: "absolute", top: 73, left: 0, bottom: 0, width: 280, maxWidth: "85%", zIndex: 20, paddingTop: 0 },
  barraArriba: { paddingHorizontal: 16 },
  marcaArriba: { flexDirection: "row", alignItems: "center", gap: 12, marginRight: "auto" },
  voyageArriba: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.bordo },
  contenidoArriba: { paddingHorizontal: 16, paddingTop: 20 },
  fondoMenu: { position: "absolute", top: 73, left: 0, right: 0, bottom: 0, zIndex: 19, backgroundColor: "rgba(40, 20, 15, 0.35)" },
  barra: {
    height: 73, paddingHorizontal: 40, flexDirection: "row", alignItems: "center", justifyContent: "flex-end",
    borderBottomWidth: 1, borderBottomColor: colores.borde, backgroundColor: colores.tarjeta,
  },
  usuario: { flexDirection: "row", alignItems: "center", gap: 10 },
  avatarChico: { width: 32, height: 32, borderRadius: 16, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoAvatarChico: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.sobreBordo },
  nombreBarra: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  contenido: { paddingHorizontal: 48, paddingTop: 30, paddingBottom: 48 },
});