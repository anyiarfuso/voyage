import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import FortalezaContrasenia from "../componentes/FortalezaContrasenia";
import { crearContrasenia, verificarRecuperacion } from "../api";
import { avisar,avisarExito } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const VERDE = tono("#3f6646");

const REQUISITOS = [
  { texto: "Al menos 8 caracteres", cumple: (c) => c.length >= 8 },
  { texto: "Una letra mayúscula", cumple: (c) => /[A-ZÁÉÍÓÚÑ]/.test(c) },
  { texto: "Un número", cumple: (c) => /[0-9]/.test(c) },
];

export default function NuevaContrasenia({ token, onListo, onPedirOtro }) {
  const [contrasenia, setContrasenia] = useState("");
  const [repeticion, setRepeticion] = useState("");
  const [ver, setVer] = useState(false);
  const [enlaceValido, setEnlaceValido] = useState(null);
  const [error, setError] = useState(null);
  const [guardando, setGuardando] = useState(false);

  useEffect(() => {
    verificarRecuperacion(token)
      .then(() => setEnlaceValido(true))
      .catch((e) => {
        setEnlaceValido(false);
        setError(e);
      });
  }, [token]);

  async function guardar() {
    setError(null);
    setGuardando(true);
    try {
      const respuesta = await crearContrasenia(token, contrasenia, repeticion);
      avisarExito(respuesta.mensaje, "Ya podés iniciar sesión con tu contraseña nueva.");
      onListo();
    } catch (e) {
      if (e.codigo === "3.a") {
        setEnlaceValido(false);
      }
      setError(e);
    }
    setGuardando(false);
  }

  if (enlaceValido === null) {
    return (
      <View style={{ flex: 1, justifyContent: "center" }}>
        <ActivityIndicator color={colores.bordo} />
      </View>
    );
  }

  if (!enlaceValido) {
    return (
      <View style={estilos.invalido}>
        <View style={estilos.circulo}>
          <Feather name="link-2" size={40} color={colores.bordo} />
        </View>
        <Text style={[estilos.titulo, { textAlign: "center" }]} accessibilityRole="header">{error ? error.mensaje : "El enlace no es válido"}</Text>
        <Text style={estilos.textoCentro}>Puede que haya vencido o que ya lo hayas usado.</Text>
        <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { alignSelf: "stretch", marginTop: 32 }]} onPress={onPedirOtro}>
          <Text style={estilos.textoPrimario}>Solicitar un enlace nuevo</Text>
        </Pressable>
        <Pressable accessibilityRole="button" style={estilos.enlaceAbajo} onPress={onListo}>
          <Text style={estilos.enlace}>Volver a iniciar sesión</Text>
        </Pressable>
      </View>
    );
  }

  const coinciden = repeticion.length > 0 && repeticion === contrasenia;

  return (
    <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onListo}>
        <Feather name="chevron-left" size={22} color={colores.texto} />
      </Pressable>
      <View style={estilos.icono}>
        <Feather name="lock" size={26} color={colores.bordo} />
      </View>
      <Text style={estilos.titulo} accessibilityRole="header">Creá una contraseña nueva</Text>

      <Text style={[estilos.etiqueta, { marginTop: 24 }]}>Contraseña nueva</Text>
      <View style={estilos.campo}>
        <Feather name="lock" size={18} color={colores.textoSuave} />
        <TextInput accessibilityLabel="Contraseña nueva"
          style={estilos.entrada}
          value={contrasenia}
          onChangeText={setContrasenia}
          secureTextEntry={!ver}
          autoCapitalize="none"
          autoCorrect={false}
          maxLength={72}
        />
        <Pressable accessibilityRole="button" accessibilityLabel={ver ? "Ocultar contraseña" : "Mostrar contraseña"} onPress={() => setVer(!ver)} hitSlop={10}>
          <Feather name={ver ? "eye-off" : "eye"} size={18} color={colores.textoSuave} />
        </Pressable>
      </View>

      <FortalezaContrasenia contrasenia={contrasenia} />

      <Text style={estilos.etiqueta}>Repetila</Text>
      <View style={estilos.campo}>
        <Feather name="lock" size={18} color={colores.textoSuave} />
        <TextInput accessibilityLabel="Repetila"
          style={estilos.entrada}
          value={repeticion}
          onChangeText={setRepeticion}
          secureTextEntry={!ver}
          autoCapitalize="none"
          autoCorrect={false}
          maxLength={72}
          onSubmitEditing={guardar}
        />
        {coinciden && <Feather name="check" size={18} color={VERDE} />}
      </View>

      <View style={estilos.requisitos}>
        {REQUISITOS.map((r) => {
          const cumple = r.cumple(contrasenia);
          return (
            <View key={r.texto} style={estilos.requisito}>
              <Feather name={cumple ? "check" : "circle"} size={14} color={cumple ? VERDE : colores.textoClaro} />
              <Text style={[estilos.textoRequisito, cumple && { color: colores.texto }]}>{r.texto}</Text>
            </View>
          );
        })}
      </View>

      {error && (
        <View style={estilos.error}>
          <View style={estilos.filaError}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={estilos.textoError}>{error.mensaje}</Text>
          </View>
          {error.codigo === "4.a" && error.opciones && (
            <Text style={estilos.detalleError}>Falta: {error.opciones.join(", ").toLowerCase()}</Text>
          )}
        </View>
      )}

      <Pressable accessibilityRole="button" style={[estilos.botonPrimario, guardando && { opacity: 0.7 }]} onPress={guardar} disabled={guardando}>
        {guardando ? (
          <ActivityIndicator color={colores.sobreBordo} />
        ) : (
          <Text style={estilos.textoPrimario}>Guardar contraseña</Text>
        )}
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
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14, marginBottom: 16,
  },
  entrada: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  requisitos: {
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
    padding: 16, gap: 10, marginBottom: 24,
  },
  requisito: { flexDirection: "row", alignItems: "center", gap: 10 },
  textoRequisito: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  error: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginBottom: 20, gap: 8 },
  filaError: { flexDirection: "row", alignItems: "center", gap: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  detalleError: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginLeft: 30 },
  botonPrimario: {
    height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.sobreBordo },
  enlaceAbajo: { alignItems: "center", marginTop: 20 },
  enlace: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
  invalido: { flex: 1, paddingHorizontal: 24, alignItems: "center", justifyContent: "center" },
  circulo: {
    width: 120, height: 120, borderRadius: 60, backgroundColor: colores.tarjeta,
    alignItems: "center", justifyContent: "center", marginBottom: 24,
  },
  textoCentro: {
    fontFamily: fuentes.normal, fontSize: 15, lineHeight: 22, color: colores.textoSuave, textAlign: "center", marginTop: 12,
  },
});