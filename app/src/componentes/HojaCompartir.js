import { useEffect, useState } from "react";
import { ActivityIndicator, Linking, Platform, Pressable, Share, StyleSheet, Switch, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import HojaInferior from "./HojaInferior";
import CodigoQR from "./CodigoQR";
import { compartirItinerario } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes } from "../tema";

const MEDIOS = [
  { nombre: "Copiar", icono: "copy" },
  { nombre: "WhatsApp", icono: "message-circle" },
  { nombre: "Correo", icono: "mail" },
  { nombre: "Código QR", icono: "grid" },
  { nombre: "Más", icono: "share-2" },
];

export default function HojaCompartir({ visible, idItinerario, token, onCerrar, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [costos, setCostos] = useState(false);
  const [promociones, setPromociones] = useState(false);
  const [verQR, setVerQR] = useState(false);

  useEffect(() => {
    if (!visible) {
      setVerQR(false);
      return;
    }
    compartirItinerario(idItinerario, token)
      .then(setDatos)
      .catch((e) => {
        onCerrar();
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else avisar("Compartir itinerario", e.mensaje);
      });
  }, [visible, idItinerario]);

  const enlace = datos ? `${datos.enlace}${costos ? "&costos=1" : ""}${promociones ? "&promociones=1" : ""}` : "";
  const titulo = datos ? (datos.nombre_grupo || datos.nombre_ciudad) : "";
  const mensaje = `Mirá el itinerario de ${titulo} en Voyage: ${enlace}`;

  async function copiar() {
    try {
      if (Platform.OS === "web" && navigator.clipboard) {
        await navigator.clipboard.writeText(enlace);
      } else {
        await Share.share({ message: enlace });
        return;
      }
      avisarExito("Enlace copiado", "Pegalo donde quieras compartirlo.");
    } catch {
      avisar("Copiar", "No se pudo copiar el enlace");
    }
  }

  async function mas() {
    try {
      if (Platform.OS === "web") {
        if (navigator.share) {
          await navigator.share({ title: `Itinerario de ${titulo}`, text: mensaje });
        } else {
          await copiar();
        }
        return;
      }
      await Share.share({ message: mensaje, title: `Itinerario de ${titulo}` });
    } catch {
      return;
    }
  }

  function elegir(medio) {
    if (medio === "Copiar") copiar();
    else if (medio === "WhatsApp") Linking.openURL(`https://wa.me/?text=${encodeURIComponent(mensaje)}`);
    else if (medio === "Correo") Linking.openURL(`mailto:?subject=${encodeURIComponent(`Itinerario de ${titulo}`)}&body=${encodeURIComponent(mensaje)}`);
    else if (medio === "Código QR") setVerQR(true);
    else mas();
  }

  return (
    <HojaInferior visible={visible} onCerrar={onCerrar}>
      {!datos ? (
        <ActivityIndicator color={colores.bordo} style={{ marginVertical: 40 }} />
      ) : verQR ? (
        <View>
          <Text style={estilos.titulo} accessibilityRole="header">Código QR</Text>
          <Text style={estilos.subtitulo}>Escanealo con la cámara para abrir el itinerario.</Text>
          <View style={{ marginVertical: 18 }}><CodigoQR valor={enlace} tamanio={210} /></View>
          <Pressable accessibilityRole="button" style={estilos.botonContorno} onPress={() => setVerQR(false)}>
            <Text style={estilos.textoContorno}>Volver</Text>
          </Pressable>
        </View>
      ) : (
        <View>
          <Text style={estilos.titulo} accessibilityRole="header">Compartir itinerario</Text>
          <Text style={estilos.subtitulo}>Enlace de solo lectura · gratis</Text>

          <View style={estilos.enlace}>
            <Feather name="link" size={16} color={colores.textoSuave} />
            <Text style={estilos.textoEnlace} numberOfLines={1}>{enlace.replace(/^https?:\/\//, "")}</Text>
            <Pressable accessibilityRole="button" onPress={copiar} hitSlop={8}>
              <Text style={estilos.copiar}>Copiar</Text>
            </Pressable>
          </View>

          {!!datos.aviso_grupo && (
            <View style={estilos.aviso}>
              <Feather name="users" size={16} color={colores.textoSuave} />
              <Text style={estilos.textoAviso}>{datos.aviso_grupo}.</Text>
            </View>
          )}

          <Opcion texto="Incluir costos estimados" valor={costos} onCambio={setCostos} />
          <Opcion texto="Incluir promociones del viaje" valor={promociones} onCambio={setPromociones} />

          <View style={estilos.medios}>
            {MEDIOS.map((m) => (
              <Pressable accessibilityRole="button" key={m.nombre} style={estilos.medio} onPress={() => elegir(m.nombre)}>
                <View style={estilos.icono}><Feather name={m.icono} size={20} color={colores.bordo} /></View>
                <Text style={estilos.textoMedio}>{m.nombre}</Text>
              </Pressable>
            ))}
          </View>
          <Text style={estilos.pie}>Quien abra el enlace ve el itinerario pero no lo edita.</Text>
        </View>
      )}
    </HojaInferior>
  );
}

function Opcion({ texto, valor, onCambio }) {
  return (
    <View style={estilos.opcion}>
      <Text style={estilos.textoOpcion}>{texto}</Text>
      <Switch
        value={valor}
        onValueChange={onCambio}
        trackColor={{ false: colores.pista, true: colores.bordo }}
        thumbColor={colores.tarjeta}
        activeThumbColor={colores.tarjeta}
      />
    </View>
  );
}

const estilos = StyleSheet.create({
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2, marginBottom: 14 },
  enlace: {
    flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 14, height: 48, borderRadius: 14,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  textoEnlace: { flex: 1, fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto },
  copiar: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.bordo },
  aviso: {
    flexDirection: "row", gap: 10, marginTop: 12, padding: 12, borderRadius: 14,
    backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde,
  },
  textoAviso: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, lineHeight: 18, color: colores.textoSuave },
  opcion: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: colores.borde },
  textoOpcion: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  medios: { flexDirection: "row", justifyContent: "space-between", marginTop: 18 },
  medio: { alignItems: "center", width: 64 },
  icono: {
    width: 50, height: 50, borderRadius: 25, alignItems: "center", justifyContent: "center",
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  textoMedio: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.texto, marginTop: 6, textAlign: "center" },
  pie: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, textAlign: "center", marginTop: 16 },
  botonContorno: { height: 48, borderRadius: 24, borderWidth: 1.5, borderColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoContorno: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.bordo },
});