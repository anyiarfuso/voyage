import { useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { iniciarSesion } from "../api";
import { avisarInfo } from "../avisar";
import { colores, fuentes, tono } from "../tema";

export default function IniciarSesion({ onIngresar, onRegistrarse, onOlvide }) {
  const [mail, setMail] = useState("");
  const [contrasenia, setContrasenia] = useState("");
  const [verContrasenia, setVerContrasenia] = useState(false);
  const [error, setError] = useState(null);
  const [cargando, setCargando] = useState(false);

  async function ingresar() {
    setError(null);
    setCargando(true);
    try {
      const sesion = await iniciarSesion(mail, contrasenia);
      setContrasenia("");
      onIngresar(sesion);
    } catch (e) {
      setError(e);
    }
    setCargando(false);
  }

  function noProgramado(nombre) {
    avisarInfo(nombre, "Es otro caso de uso y todavía no está programado.");
  }

  return (
    <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <Text style={estilos.titulo} accessibilityRole="header">Hola de nuevo</Text>
      <Text style={estilos.subtitulo}>Ingresá para ver tus viajes e itinerarios.</Text>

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
        />
      </View>

      <Text style={estilos.etiqueta}>Contraseña</Text>
      <View style={estilos.campo}>
        <Feather name="lock" size={18} color={colores.textoSuave} />
        <TextInput accessibilityLabel="Contraseña"
          style={estilos.entrada}
          value={contrasenia}
          onChangeText={setContrasenia}
          placeholder="Tu contraseña"
          placeholderTextColor={colores.textoClaro}
          secureTextEntry={!verContrasenia}
          autoCapitalize="none"
          autoCorrect={false}
          maxLength={72}
          onSubmitEditing={ingresar}
        />
        <Pressable accessibilityRole="button" accessibilityLabel={verContrasenia ? "Ocultar contraseña" : "Mostrar contraseña"} onPress={() => setVerContrasenia(!verContrasenia)} hitSlop={10}>
          <Feather name={verContrasenia ? "eye-off" : "eye"} size={18} color={colores.textoSuave} />
        </Pressable>
      </View>

      <Pressable accessibilityRole="button" style={estilos.olvide} onPress={onOlvide}>
        <Text style={estilos.enlace}>¿Olvidaste tu contraseña?</Text>
      </Pressable>

      {error && (
        <View style={estilos.error}>
          <View style={estilos.filaError}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={estilos.textoError}>{error.mensaje}</Text>
          </View>
          {error.codigo === "1.b" && (
            <Pressable accessibilityRole="button" onPress={() => noProgramado("Reenviar correo de verificación")}>
              <Text style={estilos.accionError}>Reenviar correo de verificación</Text>
            </Pressable>
          )}
          {error.codigo === "1.c" && (
            <Text style={estilos.detalleError}>Contacto de soporte: {error.contacto_soporte}</Text>
          )}
        </View>
      )}

      <Pressable accessibilityRole="button" style={[estilos.botonPrimario, cargando && { opacity: 0.7 }]} onPress={ingresar} disabled={cargando}>
        {cargando ? (
          <ActivityIndicator color={colores.sobreBordo} />
        ) : (
          <Text style={estilos.textoPrimario}>Ingresar</Text>
        )}
      </Pressable>

      <View style={estilos.separador}>
        <View style={estilos.linea} />
        <Text style={estilos.o}>o</Text>
        <View style={estilos.linea} />
      </View>

      <Pressable accessibilityRole="button" style={estilos.botonContorno} onPress={() => noProgramado("Continuar con Google")}>
        <Text style={estilos.textoContorno}>Continuar con Google</Text>
      </Pressable>

      <View style={estilos.pie}>
        <Text style={estilos.textoPie}>¿No tenés cuenta?</Text>
        <Pressable accessibilityRole="button" onPress={onRegistrarse}>
          <Text style={estilos.enlacePie}>Registrate</Text>
        </Pressable>
      </View>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 70, paddingBottom: 32 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, marginTop: 6, marginBottom: 32 },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14, marginBottom: 16,
  },
  entrada: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  olvide: { alignSelf: "flex-end", marginBottom: 20 },
  enlace: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo },
  error: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginBottom: 20, gap: 8 },
  filaError: { flexDirection: "row", alignItems: "center", gap: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  accionError: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo, marginLeft: 30 },
  detalleError: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginLeft: 30 },
  botonPrimario: {
    height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.sobreBordo },
  separador: { flexDirection: "row", alignItems: "center", gap: 16, marginVertical: 28 },
  linea: { flex: 1, height: 1, backgroundColor: colores.borde },
  o: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoClaro },
  botonContorno: {
    height: 50, borderRadius: 25, borderWidth: 1.5, borderColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoContorno: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.bordo },
  pie: { marginTop: "auto", paddingTop: 40, alignItems: "center", gap: 6 },
  textoPie: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  enlacePie: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.bordo },
});