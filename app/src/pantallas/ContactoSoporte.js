import { useEffect, useState } from "react";
import { ActivityIndicator, Image, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import * as ImagePicker from "expo-image-picker";

import { enviarConsulta, obtenerFormularioSoporte } from "../api";
import { avisar,avisarExito } from "../avisar";
import HojaInferior from "../componentes/HojaInferior";
import { colores, fuentes, tono } from "../tema";

const LARGO_MAXIMO = 1000;

export default function ContactoSoporte({ token, onVolver }) {
  const [formulario, setFormulario] = useState(null);
  const [motivo, setMotivo] = useState(null);
  const [mensaje, setMensaje] = useState("");
  const [adjunto, setAdjunto] = useState(null);
  const [eligiendoMotivo, setEligiendoMotivo] = useState(false);
  const [error, setError] = useState(null);
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    obtenerFormularioSoporte(token)
      .then(setFormulario)
      .catch((e) => {
        avisar("Escribinos", e.mensaje);
        onVolver();
      });
  }, [token]);

  async function elegirImagen() {
    const permiso = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permiso.granted) {
      avisar("Adjuntar captura", "Necesitamos permiso para acceder a tus fotos.");
      return;
    }
    const resultado = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ["images"], quality: 0.7 });
    if (!resultado.canceled) {
      setAdjunto(resultado.assets[0]);
    }
  }

  async function enviar() {
    setError(null);
    setEnviando(true);
    try {
      const respuesta = await enviarConsulta({ motivo: motivo || "", mensaje, adjunto }, token);
      avisarExito("Mensaje enviado", `${respuesta.mensaje}. Te escribimos a ${respuesta.mail}.`);
      onVolver();
      return;
    } catch (e) {
      setError(e);
    }
    setEnviando(false);
  }

  if (!formulario) {
    return (
      <View style={{ flex: 1, justifyContent: "center" }}>
        <ActivityIndicator color={colores.bordo} />
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <View>
          <Text style={estilos.titulo} accessibilityRole="header">Escribinos</Text>
          <Text style={estilos.subtitulo}>Te respondemos en menos de 24 h</Text>
        </View>
      </View>

      <Text style={estilos.etiqueta}>Motivo</Text>
      <Pressable accessibilityRole="button" style={estilos.campo} onPress={() => setEligiendoMotivo(true)}>
        <Feather name="tag" size={18} color={colores.textoSuave} />
        <Text style={[estilos.textoCampo, !motivo && { color: colores.textoClaro }]}>{motivo || "Elegí un motivo"}</Text>
        <Feather name="chevron-right" size={20} color={colores.textoSuave} />
      </Pressable>

      <Text style={estilos.etiqueta}>Mensaje</Text>
      <View style={estilos.areaMensaje}>
        <TextInput accessibilityLabel="Mensaje"
          style={estilos.entradaMensaje}
          value={mensaje}
          onChangeText={setMensaje}
          placeholder="Contanos qué pasó"
          placeholderTextColor={colores.textoClaro}
          multiline
          maxLength={LARGO_MAXIMO}
          textAlignVertical="top"
        />
        <Text style={estilos.contador}>{mensaje.length} / {LARGO_MAXIMO}</Text>
      </View>

      <Text style={estilos.etiqueta}>Adjuntar captura (opcional)</Text>
      {adjunto ? (
        <View style={estilos.adjunto}>
          <Image source={{ uri: adjunto.uri }} style={estilos.miniatura} />
          <Text style={estilos.nombreAdjunto} numberOfLines={1}>{adjunto.fileName || "Captura"}</Text>
          <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={() => setAdjunto(null)} hitSlop={10}>
            <Feather name="x" size={20} color={colores.textoSuave} />
          </Pressable>
        </View>
      ) : (
        <Pressable accessibilityRole="button" style={estilos.agregarImagen} onPress={elegirImagen}>
          <Feather name="plus" size={22} color={colores.bordo} />
          <Text style={estilos.textoAgregar}>Agregar imagen</Text>
        </Pressable>
      )}

      <Text style={estilos.etiqueta}>Te respondemos a</Text>
      <View style={estilos.campo}>
        <Feather name="mail" size={18} color={colores.textoSuave} />
        <Text style={estilos.textoCampo}>{formulario.mail}</Text>
      </View>

      {error && (
        <View style={estilos.error}>
          <View style={estilos.filaError}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={estilos.textoError}>{error.mensaje}</Text>
          </View>
          {error.opciones && <Text style={estilos.detalleError}>Falta: {error.opciones.join(", ")}</Text>}
        </View>
      )}

      <Pressable accessibilityRole="button" style={[estilos.botonPrimario, enviando && { opacity: 0.7 }]} onPress={enviar} disabled={enviando}>
        {enviando ? (
          <ActivityIndicator color={colores.sobreBordo} />
        ) : (
          <Text style={estilos.textoPrimario}>Enviar mensaje</Text>
        )}
      </Pressable>

      <HojaInferior visible={eligiendoMotivo} onCerrar={() => setEligiendoMotivo(false)}>
        <Text style={estilos.tituloHoja}>Motivo</Text>
        {formulario.motivos.map((m) => (
          <Pressable accessibilityRole="button"
            key={m}
            style={[estilos.opcionMotivo, motivo === m && estilos.opcionElegida]}
            onPress={() => { setMotivo(m); setEligiendoMotivo(false); }}
          >
            <Text style={estilos.textoMotivo}>{m}</Text>
            {motivo === m && <Feather name="check" size={18} color={colores.bordo} />}
          </Pressable>
        ))}
      </HojaInferior>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 20 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6, marginTop: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16, marginBottom: 12,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  textoCampo: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto },
  areaMensaje: {
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
    padding: 14, marginBottom: 12,
  },
  entradaMensaje: {
    minHeight: 110, fontFamily: fuentes.normal, fontSize: 15, lineHeight: 21, color: colores.texto, outlineStyle: "none",
  },
  contador: { alignSelf: "flex-end", fontFamily: fuentes.normal, fontSize: 12, color: colores.textoClaro },
  agregarImagen: {
    alignItems: "center", justifyContent: "center", gap: 6, height: 90, marginBottom: 12,
    borderWidth: 1.5, borderStyle: "dashed", borderColor: colores.borde, borderRadius: 14,
  },
  textoAgregar: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
  adjunto: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 10, marginBottom: 12,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  miniatura: { width: 48, height: 48, borderRadius: 8 },
  nombreAdjunto: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  error: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginTop: 8, gap: 8 },
  filaError: { flexDirection: "row", alignItems: "center", gap: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  detalleError: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginLeft: 30 },
  botonPrimario: {
    height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center", marginTop: 20,
  },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.sobreBordo },
  tituloHoja: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto, marginBottom: 14 },
  opcionMotivo: {
    flexDirection: "row", alignItems: "center", height: 50, paddingHorizontal: 16, marginBottom: 10,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  opcionElegida: { borderColor: colores.bordo },
  textoMotivo: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto },
});