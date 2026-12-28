import { useEffect, useState } from "react";
import { ActivityIndicator, Image, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import SelectorTema from "../componentes/SelectorTema";
import SesionesAbiertas from "../componentes/SesionesAbiertas";
import DescargarMisDatos from "../componentes/DescargarMisDatos";
import {cerrarSesionActual, obtenerDatosPersonales, obtenerPreferencias, urlFoto  } from "../api";
import { avisar,avisarInfo } from "../avisar";
import { colores, fuentes } from "../tema";

export function iniciales(nombre) {
  return (nombre || "")
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0].toUpperCase())
    .join("");
}

function Opcion({ icono, titulo, detalle, onPress, ultima }) {
  return (
    <Pressable accessibilityRole="button" style={[estilos.opcion, !ultima && estilos.separador]} onPress={onPress}>
      <View style={estilos.iconoOpcion}>
        <Feather name={icono} size={18} color={colores.bordo} />
      </View>
      <View style={{ flex: 1 }}>
        <Text style={estilos.tituloOpcion}>{titulo}</Text>
        {detalle ? <Text style={estilos.detalleOpcion} numberOfLines={1}>{detalle}</Text> : null}
      </View>
      <Feather name="chevron-right" size={20} color={colores.textoSuave} />
    </Pressable>
  );
}

export default function Perfil({ token, onVolver, onPreferencias, onDatosPersonales, onNotificaciones, onAyuda, onCerrarSesion, onCupones }) {
  const [datos, setDatos] = useState(null);
  const [intereses, setIntereses] = useState("");
  const [verSesiones, setVerSesiones] = useState(false);
  const [verDescarga, setVerDescarga] = useState(false);

  useEffect(() => {
    obtenerDatosPersonales(token)
      .then(setDatos)
      .catch((e) => avisar("Perfil", e.mensaje));
    obtenerPreferencias(token)
      .then((r) => setIntereses(
        r.preferencias
          .filter((p) => p.tipo_preferencia === "Categoría de interés")
          .map((p) => p.preferencia)
          .join(", ")
      ))
      .catch(() => setIntereses(""));
  }, [token]);

  if (!datos) {
    return (
      <View style={{ flex: 1, justifyContent: "center" }}>
        <ActivityIndicator color={colores.bordo} />
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={estilos.contenido}>
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <Text style={estilos.titulo} accessibilityRole="header">Perfil</Text>
      </View>

      <View style={estilos.usuario}>
        <View style={estilos.avatar}>
          {datos.foto_perfil ? (
            <Image source={{ uri: urlFoto(datos.foto_perfil) }} style={estilos.imagenAvatar} />
          ) : (
            <Text style={estilos.textoAvatar}>{iniciales(datos.nombre_completo)}</Text>
          )}
        </View>
        <View style={{ flex: 1 }}>
          <Text style={estilos.nombre}>{datos.nombre_completo}</Text>
          <Text style={estilos.mail}>{datos.mail}</Text>
        </View>
      </View>

      <View style={estilos.tarjeta}>
        <Opcion icono="star" titulo="Mis preferencias" detalle={intereses} onPress={onPreferencias} />
        <Opcion icono="user" titulo="Datos personales" onPress={onDatosPersonales} />
        <Opcion icono="tag" titulo="Mis cupones" onPress={onCupones} />
        <Opcion icono="bell" titulo="Notificaciones" onPress={onNotificaciones} />
        <Opcion icono="monitor" titulo="Sesiones abiertas" detalle="Dispositivos donde iniciaste sesión" onPress={() => setVerSesiones(true)} />
        <Opcion icono="download" titulo="Descargar mis datos" detalle="Una copia de todo lo que Voyage guarda sobre vos" onPress={() => setVerDescarga(true)} />
        <Opcion icono="info" titulo="Ayuda y preguntas frecuentes" onPress={onAyuda} ultima />
      </View>
      <View style={[estilos.tarjeta, estilos.apariencia]}>
        <Text style={estilos.tituloApariencia}>Apariencia</Text>
        <SelectorTema />
      </View>
      <Pressable accessibilityRole="button" style={[estilos.tarjeta, estilos.opcion]} onPress={() => { cerrarSesionActual(token); onCerrarSesion(); }}>
        <View style={estilos.iconoOpcion}>
          <Feather name="chevron-left" size={18} color={colores.error} />
        </View>
        <Text style={[estilos.tituloOpcion, { color: colores.error, fontFamily: fuentes.normal }]} accessibilityRole="header">Cerrar sesión</Text>
      </Pressable>
      {verSesiones && <SesionesAbiertas token={token} onCerrar={() => setVerSesiones(false)} onSesionVencida={onCerrarSesion} />}
      {verDescarga && <DescargarMisDatos token={token} onCerrar={() => setVerDescarga(false)} onSesionVencida={onCerrarSesion} />}
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 24 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 26, color: colores.texto },
  usuario: { flexDirection: "row", alignItems: "center", gap: 16, marginBottom: 24 },
  avatar: {
    width: 64, height: 64, borderRadius: 32, backgroundColor: colores.tarjeta,
    borderWidth: 2, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  textoAvatar: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.texto },
  imagenAvatar: { width: 60, height: 60, borderRadius: 30 },
  nombre: { fontFamily: fuentes.titulo, fontSize: 18, color: colores.texto },
  mail: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  tarjeta: {
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
    borderRadius: 18, paddingHorizontal: 14, marginBottom: 16,
  },
  opcion: { flexDirection: "row", alignItems: "center", gap: 14, paddingVertical: 14 },
  separador: { borderBottomWidth: 1, borderBottomColor: colores.borde },
  iconoOpcion: {
    width: 36, height: 36, borderRadius: 10, backgroundColor: colores.segmento,
    alignItems: "center", justifyContent: "center",
  },
  tituloOpcion: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  detalleOpcion: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 2 },
  apariencia: { paddingVertical: 14, gap: 10 },
  tituloApariencia: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
});