import { useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import FortalezaContrasenia from "../componentes/FortalezaContrasenia";
import { cambiarContrasenia } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const VERDE = tono("#3f6646");

const REQUISITOS = [
  { texto: "Al menos 8 caracteres", cumple: (c) => c.length >= 8 },
  { texto: "Una mayúscula y un número", cumple: (c) => /[A-ZÁÉÍÓÚÑ]/.test(c) && /[0-9]/.test(c) },
];

function CampoClave({ etiqueta, valor, onCambiar, ver, onVer, extra }) {
  return (
    <>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <View style={estilos.campo}>
        <Feather name="lock" size={18} color={colores.textoSuave} />
        <TextInput accessibilityLabel={etiqueta}
          style={estilos.entrada}
          value={valor}
          onChangeText={onCambiar}
          secureTextEntry={!ver}
          autoCapitalize="none"
          autoCorrect={false}
          maxLength={72}
        />
        {onVer && (
          <Pressable accessibilityRole="button" accessibilityLabel={ver ? "Ocultar contraseña" : "Mostrar contraseña"} onPress={onVer} hitSlop={10}>
            <Feather name={ver ? "eye-off" : "eye"} size={18} color={colores.textoSuave} />
          </Pressable>
        )}
        {extra}
      </View>
    </>
  );
}

export default function CambiarContrasenia({ token, onVolver, onNuevoToken }) {
  const [actual, setActual] = useState("");
  const [nueva, setNueva] = useState("");
  const [repeticion, setRepeticion] = useState("");
  const [verActual, setVerActual] = useState(false);
  const [verNueva, setVerNueva] = useState(false);
  const [error, setError] = useState(null);
  const [guardando, setGuardando] = useState(false);

  const cumplidos = REQUISITOS.filter((r) => r.cumple(nueva)).length;
  const coinciden = repeticion.length > 0 && repeticion === nueva;

  async function actualizar() {
    setError(null);
    setGuardando(true);
    try {
      const respuesta = await cambiarContrasenia({
        contrasenia_actual: actual,
        contrasenia: nueva,
        repeticion_contrasenia: repeticion,
      }, token);
      onNuevoToken(respuesta.token_sesion);
      avisarExito(respuesta.mensaje, "");
      onVolver();
      return;
    } catch (e) {
      setError(e);
    }
    setGuardando(false);
  }

  return (
    <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <Text style={estilos.titulo} accessibilityRole="header">Cambiar contraseña</Text>
      </View>

      <CampoClave etiqueta="Contraseña actual" valor={actual} onCambiar={setActual} ver={verActual} onVer={() => setVerActual(!verActual)} />
      <CampoClave etiqueta="Contraseña nueva" valor={nueva} onCambiar={setNueva} ver={verNueva} onVer={() => setVerNueva(!verNueva)} />

      <View style={estilos.barras}>
        {REQUISITOS.map((r, i) => (
          <View key={r.texto} style={[estilos.barra, i < cumplidos && { backgroundColor: cumplidos === REQUISITOS.length ? VERDE : colores.bordo }]} />
        ))}
      </View>
      {cumplidos === REQUISITOS.length && <Text style={estilos.segura}>Cumple los requisitos</Text>}
      <FortalezaContrasenia contrasenia={nueva} />

      <CampoClave
        etiqueta="Repetí la contraseña nueva"
        valor={repeticion}
        onCambiar={setRepeticion}
        ver={verNueva}
        extra={coinciden ? <Feather name="check" size={18} color={VERDE} /> : null}
      />

      <View style={estilos.requisitos}>
        {REQUISITOS.map((r) => {
          const cumple = r.cumple(nueva);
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
          {error.codigo === "2.b" && error.opciones && (
            <Text style={estilos.detalleError}>Falta: {error.opciones.join(", ").toLowerCase()}</Text>
          )}
        </View>
      )}

      <Pressable accessibilityRole="button" style={[estilos.botonPrimario, guardando && { opacity: 0.7 }]} onPress={actualizar} disabled={guardando}>
        {guardando ? (
          <ActivityIndicator color={colores.sobreBordo} />
        ) : (
          <Text style={estilos.textoPrimario}>Actualizar contraseña</Text>
        )}
      </Pressable>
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
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14, marginBottom: 14,
  },
  entrada: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  barras: { flexDirection: "row", gap: 6, marginTop: -4, marginBottom: 6 },
  barra: { flex: 1, height: 4, borderRadius: 2, backgroundColor: colores.pista },
  segura: { fontFamily: fuentes.negrita, fontSize: 12, color: VERDE, marginBottom: 10 },
  requisitos: {
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
    padding: 16, gap: 10, marginTop: 6, marginBottom: 24,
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
});