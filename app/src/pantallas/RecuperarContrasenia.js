import { useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { solicitarRecuperacion } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes, tono } from "../tema";

export default function RecuperarContrasenia({ onVolver }) {
  const [mail, setMail] = useState("");
  const [enviado, setEnviado] = useState(null);
  const [error, setError] = useState(null);
  const [cargando, setCargando] = useState(false);

  async function enviar(reenvio) {
    if (!mail.trim()) {
      setError({ mensaje: "Ingresá tu correo electrónico" });
      return;
    }
    setError(null);
    setCargando(true);
    try {
      const respuesta = await solicitarRecuperacion(mail);
      setEnviado(respuesta);
      if (reenvio) {
        avisarExito("Correo reenviado", "Te mandamos un enlace nuevo. El anterior ya no sirve.");
      }
    } catch (e) {
      setError(e);
      if (reenvio) {
        avisar("No se pudo reenviar", e.mensaje);
      }
    }
    setCargando(false);
  }

  if (enviado) {
    return (
      <View style={estilos.contenido}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <View style={estilos.centro}>
          <View style={estilos.circulo}>
            <Feather name="mail" size={48} color={colores.bordo} />
          </View>
          <Text style={[estilos.titulo, { textAlign: "center" }]} accessibilityRole="header">Revisá tu correo</Text>
          <Text style={estilos.textoCentro}>
            Te enviamos un enlace a <Text style={estilos.negrita}>{enviado.mail}</Text> para crear una contraseña nueva.
          </Text>
          <Text style={estilos.vence}>{enviado.mensaje}.</Text>
        </View>
        <Pressable accessibilityRole="button" style={estilos.botonPrimario} onPress={onVolver}>
          <Text style={estilos.textoPrimario}>Volver a iniciar sesión</Text>
        </Pressable>
        <Pressable accessibilityRole="button" style={estilos.enlaceAbajo} onPress={() => enviar(true)} disabled={cargando}>
          <Text style={estilos.textoSuave}>¿No te llegó? Reenviar</Text>
        </Pressable>
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
        <Feather name="chevron-left" size={22} color={colores.texto} />
      </Pressable>
      <View style={estilos.icono}>
        <Feather name="lock" size={26} color={colores.bordo} />
      </View>
      <Text style={estilos.titulo} accessibilityRole="header">¿Olvidaste tu contraseña?</Text>
      <Text style={estilos.subtitulo}>Ingresá el correo de tu cuenta y te mandamos un enlace para crear una nueva.</Text>

      <Text style={estilos.etiqueta}>Correo electrónico</Text>
      <View style={estilos.campo}>
        <Feather name="mail" size={18} color={colores.textoSuave} />
        <TextInput accessibilityLabel="Correo electrónico"
          style={estilos.entrada}
          value={mail}
          onChangeText={setMail}
          placeholder="tu@correo.com"
          placeholderTextColor={colores.textoClaro}
          keyboardType="email-address"
          autoCapitalize="none"
          autoCorrect={false}
          maxLength={100}
          onSubmitEditing={() => enviar(false)}
        />
      </View>

      {error && (
        <View style={estilos.error}>
          <Feather name="alert-triangle" size={18} color={colores.error} />
          <Text style={estilos.textoError}>{error.mensaje}</Text>
        </View>
      )}

      <Pressable accessibilityRole="button" style={[estilos.botonPrimario, cargando && { opacity: 0.7 }]} onPress={() => enviar(false)} disabled={cargando}>
        {cargando ? (
          <ActivityIndicator color={colores.sobreBordo} />
        ) : (
          <Text style={estilos.textoPrimario}>Enviar enlace</Text>
        )}
      </Pressable>

      <Pressable accessibilityRole="button" style={estilos.enlaceAbajo} onPress={onVolver}>
        <Text style={estilos.enlace}>Volver a iniciar sesión</Text>
      </Pressable>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  icono: {
    width: 64, height: 64, borderRadius: 18, backgroundColor: colores.tarjeta,
    alignItems: "center", justifyContent: "center", marginTop: 28, marginBottom: 20,
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 30, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 15, lineHeight: 22, color: colores.textoSuave, marginTop: 8, marginBottom: 28 },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14, marginBottom: 24,
  },
  entrada: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  error: {
    flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: tono("#f5d9cf"),
    borderRadius: 14, padding: 14, marginBottom: 20,
  },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  botonPrimario: {
    height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.sobreBordo },
  enlaceAbajo: { alignItems: "center", marginTop: 20 },
  enlace: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
  textoSuave: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  centro: { flex: 1, alignItems: "center", justifyContent: "center", paddingVertical: 32 },
  circulo: {
    width: 170, height: 170, borderRadius: 85, backgroundColor: colores.tarjeta,
    alignItems: "center", justifyContent: "center", marginBottom: 28,
  },
  textoCentro: {
    fontFamily: fuentes.normal, fontSize: 15, lineHeight: 22, color: colores.textoSuave, textAlign: "center", marginTop: 12,
  },
  negrita: { fontFamily: fuentes.negrita, color: colores.texto },
  vence: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoClaro, marginTop: 24 },
});