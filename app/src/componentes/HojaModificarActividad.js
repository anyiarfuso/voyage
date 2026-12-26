import { useState } from "react";
import { ActivityIndicator, Modal, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { eliminarActividad, moverActividad } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const HORA = /^([01]\d|2[0-3]):[0-5]\d$/;

export default function HojaModificarActividad({ actividad, dia, idItinerario, token, onCerrar, onActualizado, onSesionVencida }) {
  const [accion, setAccion] = useState("mover");
  const [hora, setHora] = useState("");
  const [conflicto, setConflicto] = useState(null);
  const [error, setError] = useState(null);
  const [guardando, setGuardando] = useState(false);

  if (!actividad) {
    return null;
  }

  function cambiarHora(texto) {
    const numeros = texto.replace(/\D/g, "").slice(0, 4);
    setHora(numeros.length > 2 ? `${numeros.slice(0, 2)}:${numeros.slice(2)}` : numeros);
    setError(null);
  }

  async function aplicar() {
    setError(null);
    if (accion === "mover" && !HORA.test(hora)) {
      setError("Ingresá la hora con el formato HH:MM");
      return;
    }
    setGuardando(true);
    try {
      const respuesta = accion === "mover"
        ? await moverActividad(idItinerario, actividad.id_actividad, hora, token)
        : await eliminarActividad(idItinerario, actividad.id_actividad, token);
      avisarExito(respuesta.mensaje, accion === "mover" ? `${actividad.nombre} ahora empieza a las ${hora}.` : `Se quitó ${actividad.nombre} del día ${dia.dia}.`);
      onActualizado(respuesta.dia);
      cerrar();
      return;
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      if (e.codigo === "3.a") {
        setConflicto(e);
      } else if (e.codigo === "2.a" || e.codigo === "precondicion") {
        avisar("No se puede modificar", e.mensaje);
        cerrar();
        return;
      } else {
        setError(e.mensaje);
      }
    }
    setGuardando(false);
  }

  function cerrar() {
    setAccion("mover");
    setHora("");
    setConflicto(null);
    setError(null);
    setGuardando(false);
    onCerrar();
  }

  return (
    <Modal transparent animationType="slide" visible onRequestClose={cerrar}>
      <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={cerrar} />
      <View style={estilos.hoja}>
        <View style={estilos.manija} />
        <Text style={estilos.titulo} accessibilityRole="header">{actividad.nombre}</Text>
        <Text style={estilos.subtitulo}>Día {dia.dia} · {actividad.hora_inicio_prevista} – {actividad.hora_fin_prevista}</Text>

        <View style={estilos.chips}>
          {[["mover", "Mover de horario"], ["eliminar", "Eliminar"]].map(([valor, texto]) => (
            <Pressable accessibilityRole="button"
              key={valor}
              style={[estilos.chip, accion === valor && estilos.chipActivo]}
              onPress={() => { setAccion(valor); setConflicto(null); setError(null); }}
            >
              <Text style={[estilos.textoChip, accion === valor && estilos.textoChipActivo]}>{texto}</Text>
            </Pressable>
          ))}
        </View>

        {accion === "mover" ? (
          <>
            <Text style={estilos.etiqueta}>Nuevo horario de inicio</Text>
            <View style={estilos.campo}>
              <Feather name="clock" size={18} color={colores.textoSuave} />
              <TextInput accessibilityLabel="Nuevo horario de inicio"
                style={estilos.entrada}
                value={hora}
                onChangeText={cambiarHora}
                placeholder={actividad.hora_inicio_prevista}
                placeholderTextColor={colores.textoClaro}
                keyboardType="number-pad"
                maxLength={5}
              />
            </View>

            {conflicto && (
              <View style={estilos.conflicto}>
                <View style={estilos.filaConflicto}>
                  <Feather name="alert-triangle" size={18} color={colores.error} />
                  <View style={{ flex: 1 }}>
                    <Text style={estilos.textoConflicto}>{conflicto.mensaje}</Text>
                    {!!conflicto.detalle && <Text style={estilos.detalleConflicto}>{conflicto.detalle}</Text>}
                  </View>
                </View>
                {conflicto.opciones?.length > 0 && (
                  <>
                    <Text style={estilos.etiquetaAlternativas}>Horarios alternativos disponibles</Text>
                    <View style={estilos.alternativas}>
                      {conflicto.opciones.map((opcion) => (
                        <Pressable accessibilityRole="button" key={opcion} style={[estilos.alternativa, hora === opcion && estilos.chipActivo]} onPress={() => setHora(opcion)}>
                          <Text style={[estilos.textoChip, hora === opcion && estilos.textoChipActivo]}>{opcion}</Text>
                        </Pressable>
                      ))}
                    </View>
                  </>
                )}
              </View>
            )}
          </>
        ) : (
          <View style={estilos.aviso}>
            <Feather name="info" size={18} color={colores.bordo} />
            <Text style={estilos.textoAviso}>Se quita la actividad del día y se recalculan los traslados, sin cambiar el orden del resto.</Text>
          </View>
        )}

        {!!error && <Text style={estilos.error}>{error}</Text>}

        <Pressable accessibilityRole="button"
          style={[estilos.boton, accion === "eliminar" && estilos.botonEliminar, guardando && { opacity: 0.7 }]}
          onPress={aplicar}
          disabled={guardando}
        >
          {guardando
            ? <ActivityIndicator color={colores.sobreBordo} />
            : <Text style={estilos.textoBoton}>{accion === "mover" ? "Aplicar cambio" : "Eliminar actividad"}</Text>}
        </Pressable>
      </View>
    </Modal>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: "rgba(40, 20, 15, 0.35)" },
  hoja: {
    width: "100%", maxWidth: 480, alignSelf: "center", backgroundColor: colores.fondo,
    borderTopLeftRadius: 24, borderTopRightRadius: 24, paddingHorizontal: 24, paddingTop: 10, paddingBottom: 32,
  },
  manija: { alignSelf: "center", width: 40, height: 4, borderRadius: 2, backgroundColor: colores.pista, marginBottom: 16 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 4, marginBottom: 16 },
  chips: { flexDirection: "row", gap: 8, marginBottom: 18 },
  chip: { height: 36, paddingHorizontal: 16, borderRadius: 18, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta, justifyContent: "center" },
  chipActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoChip: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  textoChipActivo: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16, marginBottom: 14,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  entrada: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  conflicto: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginBottom: 14, gap: 10 },
  filaConflicto: { flexDirection: "row", gap: 12 },
  textoConflicto: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.error },
  detalleConflicto: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginTop: 2 },
  etiquetaAlternativas: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  alternativas: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  alternativa: { height: 34, paddingHorizontal: 14, borderRadius: 17, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.fondo, justifyContent: "center" },
  aviso: { flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: colores.segmento, borderRadius: 14, padding: 14, marginBottom: 14 },
  textoAviso: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, lineHeight: 19, color: colores.texto },
  error: { fontFamily: fuentes.normal, fontSize: 13, color: colores.error, marginBottom: 10 },
  boton: { height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  botonEliminar: { backgroundColor: colores.error },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
});