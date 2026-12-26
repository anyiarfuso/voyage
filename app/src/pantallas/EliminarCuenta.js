import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { eliminarCuenta, verificarEliminacion } from "../api";
import { avisar, avisarExito, avisarInfo } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const VERDE = tono("#3f6646");

export default function EliminarCuenta({ token, onVolver, onEliminada }) {
  const [verificacion, setVerificacion] = useState(null);
  const [contrasenia, setContrasenia] = useState("");
  const [ver, setVer] = useState(false);
  const [error, setError] = useState(null);
  const [eliminando, setEliminando] = useState(false);

  useEffect(() => {
    verificarEliminacion(token)
      .then(setVerificacion)
      .catch((e) => {
        avisarInfo("Eliminar mi cuenta", e.mensaje);
        onVolver();
      });
  }, [token]);

  async function eliminar() {
    setError(null);
    setEliminando(true);
    try {
      const respuesta = await eliminarCuenta(contrasenia, token);
      avisarExito(respuesta.mensaje, "");
      onEliminada();
      return;
    } catch (e) {
      setError(e);
    }
    setEliminando(false);
  }

  if (!verificacion) {
    return (
      <View style={{ flex: 1, justifyContent: "center" }}>
        <ActivityIndicator color={colores.bordo} />
      </View>
    );
  }

  const bloqueada = verificacion.impedimentos.length > 0;

  return (
    <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <Text style={estilos.titulo} accessibilityRole="header">Eliminar mi cuenta</Text>
      </View>

      <View style={estilos.alerta}>
        <Feather name="alert-triangle" size={18} color={colores.error} />
        <Text style={estilos.textoAlerta}>
          Esta acción no se puede deshacer.
          {verificacion.suscripcion_activa ? " Tu suscripción se cancela sin reintegro." : ""}
        </Text>
      </View>

      <Text style={estilos.subtitulo}>Se borra</Text>
      <View style={estilos.item}>
        <Feather name="x" size={16} color={colores.error} />
        <Text style={estilos.textoItem}>{verificacion.aviso_eliminacion[0]}</Text>
      </View>

      <Text style={estilos.subtitulo}>Se conserva sin tus datos</Text>
      <View style={estilos.item}>
        <Feather name="lock" size={16} color={colores.textoSuave} />
        <Text style={estilos.textoItem}>{verificacion.aviso_eliminacion[1]}</Text>
      </View>
      <View style={estilos.item}>
        <Feather name="lock" size={16} color={colores.textoSuave} />
        <Text style={estilos.textoItem}>Pagos y facturas, por obligación legal</Text>
      </View>

      {bloqueada ? (
        verificacion.impedimentos.map((i) => (
          <View key={i.codigo} style={estilos.impedimento}>
            <View style={estilos.filaError}>
              <Feather name="alert-circle" size={18} color={colores.error} />
              <Text style={estilos.textoError}>{i.motivo}</Text>
            </View>
            <Pressable accessibilityRole="button" onPress={() => avisarInfo(i.opcion, "Es otro caso de uso y todavía no está programado.")}>
              <Text style={estilos.accion}>{i.opcion}</Text>
            </Pressable>
          </View>
        ))
      ) : (
        <>
          <View style={estilos.ok}>
            <Feather name="check" size={18} color={VERDE} />
            <Text style={estilos.textoOk}>
              No tenés deudas en viajes grupales, viajes grupales activos a tu cargo ni alianzas comerciales activas.
            </Text>
          </View>

          <Text style={estilos.etiqueta}>Ingresá tu contraseña para confirmar</Text>
          <View style={estilos.campo}>
            <Feather name="lock" size={18} color={colores.textoSuave} />
            <TextInput accessibilityLabel="Ingresá tu contraseña para confirmar"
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

          {error && (
            <View style={estilos.impedimento}>
              <View style={estilos.filaError}>
                <Feather name="alert-triangle" size={18} color={colores.error} />
                <Text style={estilos.textoError}>{error.mensaje}</Text>
              </View>
            </View>
          )}

          <Pressable accessibilityRole="button" style={[estilos.botonEliminar, eliminando && { opacity: 0.7 }]} onPress={eliminar} disabled={eliminando}>
            {eliminando ? (
              <ActivityIndicator color={tono("#fff")} />
            ) : (
              <Text style={estilos.textoEliminar}>Eliminar mi cuenta</Text>
            )}
          </Pressable>
        </>
      )}

      <Pressable accessibilityRole="button" style={estilos.cancelar} onPress={onVolver}>
        <Text style={estilos.textoCancelar}>Cancelar</Text>
      </Pressable>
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
  alerta: {
    flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: tono("#f5d9cf"),
    borderRadius: 14, padding: 14, marginBottom: 8,
  },
  textoAlerta: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, lineHeight: 20, color: colores.error },
  subtitulo: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto, marginTop: 18, marginBottom: 10 },
  item: { flexDirection: "row", alignItems: "flex-start", gap: 10, marginBottom: 8 },
  textoItem: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, lineHeight: 20, color: colores.texto },
  ok: {
    flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, borderRadius: 14, padding: 14, marginTop: 18, marginBottom: 20,
  },
  textoOk: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, lineHeight: 19, color: colores.textoSuave },
  impedimento: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginTop: 16, gap: 8 },
  filaError: { flexDirection: "row", alignItems: "center", gap: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  accion: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo, marginLeft: 30 },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  entrada: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  botonEliminar: {
    height: 52, borderRadius: 26, backgroundColor: colores.error, alignItems: "center", justifyContent: "center", marginTop: 24,
  },
  textoEliminar: { fontFamily: fuentes.negrita, fontSize: 16, color: tono("#fff") },
  cancelar: { alignItems: "center", marginTop: 18 },
  textoCancelar: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.textoSuave },
});