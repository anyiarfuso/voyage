import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { enviarReporte, formularioReporte } from "../api";
import { colores, fuentes, tono } from "../tema";

export default function ReportarPromocion({ token, promocion, onVolver, onSesionVencida }) {
  const [formulario, setFormulario] = useState(null);
  const [existente, setExistente] = useState(null);
  const [motivo, setMotivo] = useState(null);
  const [comentario, setComentario] = useState("");
  const [error, setError] = useState(null);
  const [enviando, setEnviando] = useState(false);
  const [enviado, setEnviado] = useState(null);

  function manejarError(e) {
    if (e.codigo === "sesion") {
      onSesionVencida(e.mensaje);
      return;
    }
    if (e.codigo === "1.a") {
      setExistente(e);
      return;
    }
    setError(e.mensaje);
  }

  useEffect(() => {
    formularioReporte(promocion.cuit, promocion.id_promocion, token).then(setFormulario).catch(manejarError);
  }, []);

  async function enviar() {
    setError(null);
    if (!motivo) {
      setError("Debe seleccionar un motivo");
      return;
    }
    setEnviando(true);
    try {
      setEnviado(await enviarReporte(promocion.cuit, promocion.id_promocion, { motivo, comentario }, token));
    } catch (e) {
      manejarError(e);
    }
    setEnviando(false);
  }

  const encabezado = (
    <View style={estilos.encabezado}>
      <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
        <Feather name="chevron-left" size={22} color={colores.texto} />
      </Pressable>
      <Text style={estilos.titulo} accessibilityRole="header">Reportar cupón</Text>
    </View>
  );

  if (enviado) {
    return (
      <View style={estilos.pantalla}>
        <ScrollView contentContainerStyle={estilos.contenido}>
          {encabezado}
          <View style={estilos.centro}>
            <View style={estilos.circulo}>
              <Feather name="check" size={34} color={colores.sobreBordo} />
            </View>
            <Text style={estilos.gracias}>Gracias por avisarnos</Text>
            <Text style={estilos.textoGracias}>
              {enviado.mensaje} y te contamos por correo qué hicimos.
            </Text>
          </View>
          <View style={estilos.resumen}>
            <Feather name="flag" size={18} color={colores.bordo} />
            <View style={{ flex: 1 }}>
              <Text style={estilos.motivoResumen}>{enviado.motivo}</Text>
              <Text style={estilos.detalleResumen}>
                {enviado.beneficio} · {enviado.nombre_local} · N.º {enviado.id_reporte}
              </Text>
            </View>
          </View>
        </ScrollView>
        <View style={estilos.pie}>
          <Pressable accessibilityRole="button" style={estilos.botonPrimario} onPress={onVolver}>
            <Text style={estilos.textoPrimario}>Volver a la promoción</Text>
          </Pressable>
        </View>
      </View>
    );
  }

  if (existente) {
    return (
      <View style={estilos.pantalla}>
        <ScrollView contentContainerStyle={estilos.contenido}>
          {encabezado}
          <View style={estilos.aviso}>
            <Feather name="info" size={18} color={colores.bordo} />
            <View style={{ flex: 1 }}>
              <Text style={estilos.motivoResumen}>{existente.mensaje}</Text>
              <Text style={estilos.detalleResumen}>
                Reporte N.º {existente.opciones.id_reporte} · {existente.opciones.estado}
              </Text>
            </View>
          </View>
        </ScrollView>
        <View style={estilos.pie}>
          <Pressable accessibilityRole="button" style={estilos.botonContorno} onPress={onVolver}>
            <Text style={estilos.textoContorno}>Volver</Text>
          </Pressable>
        </View>
      </View>
    );
  }

  if (!formulario) {
    return (
      <View style={estilos.pantalla}>
        <View style={estilos.contenido}>
          {encabezado}
          {error ? <Text style={estilos.textoError}>{error}</Text> : <ActivityIndicator color={colores.bordo} />}
        </View>
      </View>
    );
  }

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
        {encabezado}
        <Text style={estilos.promo}>{formulario.beneficio} · {formulario.nombre_local}</Text>
        <Text style={estilos.subtituloPromo}>{formulario.titulo_promo}</Text>

        <Text style={estilos.pregunta}>¿Qué pasó?</Text>
        {formulario.motivos.map((m) => {
          const elegido = motivo === m;
          return (
            <Pressable accessibilityRole="button"
              key={m}
              style={[estilos.opcion, elegido && estilos.opcionElegida]}
              onPress={() => { setMotivo(m); setError(null); }}
            >
              <View style={[estilos.radio, elegido && estilos.radioElegido]}>
                {elegido && <View style={estilos.puntoRadio} />}
              </View>
              <Text style={estilos.textoOpcion}>{m}</Text>
            </Pressable>
          );
        })}

        <Text style={estilos.etiqueta}>Contanos más (opcional)</Text>
        <View style={estilos.areaComentario}>
          <TextInput accessibilityLabel="Contanos más (opcional)"
            style={estilos.entradaComentario}
            value={comentario}
            onChangeText={setComentario}
            placeholder="¿Qué te dijeron en el local?"
            placeholderTextColor={colores.textoClaro}
            multiline
            maxLength={formulario.largo_comentario}
            textAlignVertical="top"
          />
          <Text style={estilos.contador}>{comentario.length} / {formulario.largo_comentario}</Text>
        </View>

        <View style={estilos.aviso}>
          <Feather name="info" size={16} color={colores.textoSuave} />
          <Text style={estilos.textoAviso}>El equipo de Vyntex revisa cada reporte y puede pausar la promoción.</Text>
        </View>

        {!!error && (
          <View style={estilos.error}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={estilos.textoError}>{error}</Text>
          </View>
        )}
      </ScrollView>

      <View style={estilos.pie}>
        <Pressable accessibilityRole="button" style={[estilos.botonPrimario, enviando && { opacity: 0.7 }]} onPress={enviar} disabled={enviando}>
          {enviando ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoPrimario}>Enviar reporte</Text>}
        </Pressable>
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 20, paddingBottom: 24 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 20 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  promo: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.bordo },
  subtituloPromo: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.textoSuave, marginTop: 2, marginBottom: 20 },
  pregunta: { fontFamily: fuentes.titulo, fontSize: 18, color: colores.texto, marginBottom: 12 },
  opcion: {
    flexDirection: "row", alignItems: "center", gap: 12, minHeight: 52, paddingHorizontal: 16, marginBottom: 10,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  opcionElegida: { borderColor: colores.bordo, borderWidth: 1.5 },
  radio: { width: 20, height: 20, borderRadius: 10, borderWidth: 1.5, borderColor: colores.borde, alignItems: "center", justifyContent: "center" },
  radioElegido: { borderColor: colores.bordo },
  puntoRadio: { width: 10, height: 10, borderRadius: 5, backgroundColor: colores.bordo },
  textoOpcion: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 10, marginBottom: 6 },
  areaComentario: {
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14, padding: 14, marginBottom: 12,
  },
  entradaComentario: { minHeight: 100, fontFamily: fuentes.normal, fontSize: 15, lineHeight: 21, color: colores.texto, outlineStyle: "none" },
  contador: { alignSelf: "flex-end", fontFamily: fuentes.normal, fontSize: 12, color: colores.textoClaro },
  aviso: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderRadius: 14,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  textoAviso: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  error: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderRadius: 14, backgroundColor: tono("#f5d9cf"), marginTop: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  centro: { alignItems: "center", marginTop: 40, marginBottom: 28 },
  circulo: { width: 72, height: 72, borderRadius: 36, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center", marginBottom: 18 },
  gracias: { fontFamily: fuentes.titulo, fontSize: 24, color: colores.texto },
  textoGracias: { fontFamily: fuentes.normal, fontSize: 14.5, lineHeight: 21, color: colores.textoSuave, textAlign: "center", marginTop: 8, maxWidth: 280 },
  resumen: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 16, borderRadius: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  motivoResumen: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  detalleResumen: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 3 },
  pie: { paddingHorizontal: 24, paddingTop: 14, paddingBottom: 28, borderTopWidth: 1, borderTopColor: colores.borde },
  botonPrimario: { height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
  botonContorno: { height: 52, borderRadius: 26, borderWidth: 1.5, borderColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoContorno: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.bordo },
});