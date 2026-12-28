import { useState } from "react";
import { ActivityIndicator, Modal, Platform, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { descargarMisDatos } from "../api";
import { avisarExito, avisarInfo } from "../avisar";
import { colores, fuentes } from "../tema";

const INCLUYE = [
  "Tus datos personales y preferencias",
  "Tus viajes, actividades, votos y encuestas",
  "Gastos de grupo, canjes y reportes",
  "Suscripciones y pagos",
  "Notificaciones, dispositivos y sesiones",
];

export default function DescargarMisDatos({ token, onCerrar, onSesionVencida }) {
  const [contrasenia, setContrasenia] = useState("");
  const [ver, setVer] = useState(false);
  const [error, setError] = useState("");
  const [bajando, setBajando] = useState(false);

  async function descargar() {
    if (Platform.OS !== "web") {
      avisarInfo("Descargar mis datos", "Por ahora la descarga se hace desde la versión web.");
      return;
    }
    setError("");
    setBajando(true);
    try {
      const { blob, nombre } = await descargarMisDatos(contrasenia, token);
      const url = URL.createObjectURL(blob);
      const enlace = document.createElement("a");
      enlace.href = url;
      enlace.download = nombre;
      document.body.appendChild(enlace);
      enlace.click();
      enlace.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      avisarExito("Listo", "Se descargó el archivo con tus datos");
      onCerrar();
    } catch (e) {
      if (e.codigo === "sesion") onSesionVencida(e.mensaje);
      else setError(e.mensaje);
    } finally {
      setBajando(false);
    }
  }

  return (
    <Modal transparent animationType="fade" visible onRequestClose={onCerrar}>
      <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={onCerrar} />
      <View style={estilos.contenedor} pointerEvents="box-none">
        <View style={estilos.tarjeta}>
          <View style={estilos.encabezado}>
            <View style={estilos.icono}>
              <Feather name="download" size={18} color={colores.bordo} />
            </View>
            <Text style={estilos.titulo} accessibilityRole="header">Descargar mis datos</Text>
            <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={onCerrar} hitSlop={10}>
              <Feather name="x" size={22} color={colores.textoSuave} />
            </Pressable>
          </View>

          <Text style={estilos.texto}>
            Te armamos un archivo con todo lo que Voyage guarda sobre vos, como indica la Ley 25.326 de Protección de los Datos Personales.
            Incluye una planilla para leerlo fácil y una copia en formato JSON.
          </Text>
          {INCLUYE.map((t) => (
            <View key={t} style={estilos.fila}>
              <Feather name="check" size={14} color={colores.verde} />
              <Text style={estilos.item}>{t}</Text>
            </View>
          ))}

          <Text style={estilos.etiqueta}>Para protegerte, confirmá tu contraseña</Text>
          <View style={[estilos.campo, !!error && { borderColor: colores.error }]}>
            <Feather name="lock" size={18} color={colores.textoSuave} />
            <TextInput accessibilityLabel="Contraseña"
              style={estilos.entrada}
              value={contrasenia}
              onChangeText={(t) => { setContrasenia(t); setError(""); }}
              secureTextEntry={!ver}
              autoCapitalize="none"
              autoCorrect={false}
              maxLength={72}
              onSubmitEditing={() => contrasenia && !bajando && descargar()}
            />
            <Pressable accessibilityRole="button" accessibilityLabel={ver ? "Ocultar contraseña" : "Mostrar contraseña"} onPress={() => setVer(!ver)} hitSlop={10}>
              <Feather name={ver ? "eye-off" : "eye"} size={18} color={colores.textoSuave} />
            </Pressable>
          </View>
          {!!error && <Text style={estilos.error} accessibilityLiveRegion="polite">{error}</Text>}

          <Pressable accessibilityRole="button" style={[estilos.boton, (!contrasenia || bajando) && { opacity: 0.5 }]}
            disabled={!contrasenia || bajando} onPress={descargar}>
            {bajando ? <ActivityIndicator size="small" color={colores.sobreBordo} /> : <Feather name="download" size={16} color={colores.sobreBordo} />}
            <Text style={estilos.textoBoton}>Descargar</Text>
          </Pressable>
          <Text style={estilos.nota}>El archivo puede tener datos sensibles: guardalo en un lugar seguro y no lo compartas.</Text>
        </View>
      </View>
    </Modal>
  );
}

const estilos = StyleSheet.create({
  fondo: { ...StyleSheet.absoluteFillObject, backgroundColor: "rgba(40, 20, 15, 0.35)" },
  contenedor: { flex: 1, alignItems: "center", justifyContent: "center", padding: 16 },
  tarjeta: { width: "100%", maxWidth: 480, padding: 22, borderRadius: 22, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 14 },
  icono: { width: 36, height: 36, borderRadius: 10, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  titulo: { flex: 1, fontFamily: fuentes.titulo, fontSize: 21, color: colores.texto },
  texto: { fontFamily: fuentes.normal, fontSize: 14, lineHeight: 20, color: colores.textoSuave, marginBottom: 10 },
  fila: { flexDirection: "row", alignItems: "center", gap: 8, marginBottom: 5 },
  item: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto },
  etiqueta: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto, marginTop: 14, marginBottom: 8 },
  campo: { flexDirection: "row", alignItems: "center", gap: 10, height: 50, paddingHorizontal: 14, borderRadius: 14, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta },
  entrada: { flex: 1, height: "100%", fontFamily: fuentes.normal, fontSize: 15, color: colores.texto },
  error: { fontFamily: fuentes.normal, fontSize: 13, color: colores.error, marginTop: 6 },
  boton: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, height: 50, borderRadius: 14, backgroundColor: colores.bordo, marginTop: 16 },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  nota: { fontFamily: fuentes.normal, fontSize: 12, lineHeight: 17, color: colores.textoSuave, marginTop: 10 },
});