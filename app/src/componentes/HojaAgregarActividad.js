import { useEffect, useState } from "react";
import { ActivityIndicator, Modal, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { agregarActividad, lugaresParaAgregar } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const HORA = /^([01]\d|2[0-3]):[0-5]\d$/;

export default function HojaAgregarActividad({ visible, dia, idItinerario, token, onCerrar, onActualizado, onSesionVencida }) {
  const [texto, setTexto] = useState("");
  const [lugares, setLugares] = useState(null);
  const [elegido, setElegido] = useState(null);
  const [hora, setHora] = useState("");
  const [conflicto, setConflicto] = useState(null);
  const [error, setError] = useState(null);
  const [guardando, setGuardando] = useState(false);

  useEffect(() => {
    if (!visible) {
      return;
    }
    let vigente = true;
    const espera = setTimeout(() => {
      lugaresParaAgregar(idItinerario, dia.fecha, texto.trim(), token)
        .then((resultado) => vigente && setLugares(resultado))
        .catch((e) => {
          if (!vigente) return;
          if (e.codigo === "sesion") onSesionVencida(e.mensaje);
          else setError(e.mensaje);
        });
    }, 300);
    return () => {
      vigente = false;
      clearTimeout(espera);
    };
  }, [visible, texto, dia?.fecha]);

  if (!visible) {
    return null;
  }

  function cambiarHora(valor) {
    const numeros = valor.replace(/\D/g, "").slice(0, 4);
    setHora(numeros.length > 2 ? `${numeros.slice(0, 2)}:${numeros.slice(2)}` : numeros);
    setError(null);
  }

  function cerrar() {
    setTexto("");
    setLugares(null);
    setElegido(null);
    setHora("");
    setConflicto(null);
    setError(null);
    setGuardando(false);
    onCerrar();
  }

  async function agregar() {
    setError(null);
    if (!elegido) {
      setError("Elegí un lugar");
      return;
    }
    if (!HORA.test(hora)) {
      setError("Ingresá la hora con el formato HH:MM");
      return;
    }
    setGuardando(true);
    try {
      const respuesta = await agregarActividad(idItinerario, dia.fecha, elegido.id_poi, hora, token);
      avisarExito(respuesta.mensaje, `${elegido.nombre} se sumó al día ${dia.dia} a las ${hora}.`);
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
      } else if (e.codigo === "precondicion") {
        avisar("No se puede modificar", e.mensaje);
        cerrar();
        return;
      } else {
        setError(e.mensaje);
      }
    }
    setGuardando(false);
  }

  return (
    <Modal transparent animationType="slide" visible onRequestClose={cerrar}>
      <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.fondo} onPress={cerrar} />
      <View style={estilos.hoja}>
        <View style={estilos.manija} />
        <Text style={estilos.titulo} accessibilityRole="header">Agregar actividad</Text>
        <Text style={estilos.subtitulo}>Día {dia.dia}</Text>

        {elegido ? (
          <View style={estilos.elegido}>
            <Feather name="map-pin" size={18} color={colores.bordo} />
            <View style={{ flex: 1 }}>
              <Text style={estilos.nombre}>{elegido.nombre}</Text>
              <Text style={estilos.detalle}>{[elegido.categoria, `${elegido.duracion} min`, elegido.horario].filter(Boolean).join(" · ")}</Text>
            </View>
            <Pressable accessibilityRole="button" onPress={() => { setElegido(null); setConflicto(null); }} hitSlop={10}>
              <Text style={estilos.enlace}>Cambiar</Text>
            </Pressable>
          </View>
        ) : (
          <>
            <View style={estilos.campo}>
              <Feather name="search" size={18} color={colores.textoSuave} />
              <TextInput accessibilityLabel="Buscar un lugar de la ciudad"
                style={estilos.entrada}
                value={texto}
                onChangeText={setTexto}
                placeholder="Buscar un lugar de la ciudad"
                placeholderTextColor={colores.textoClaro}
                maxLength={100}
                autoCorrect={false}
              />
            </View>
            <ScrollView style={estilos.lista} keyboardShouldPersistTaps="handled">
              {lugares === null && <ActivityIndicator style={{ margin: 16 }} color={colores.bordo} />}
              {lugares?.length === 0 && <Text style={estilos.vacio}>No encontramos lugares para sumar.</Text>}
              {lugares?.map((l) => (
                <Pressable accessibilityRole="button" key={l.id_poi} style={estilos.lugar} onPress={() => { setElegido(l); setError(null); }}>
                  <Feather name="map-pin" size={16} color={colores.textoSuave} />
                  <View style={{ flex: 1 }}>
                    <Text style={estilos.nombre}>{l.nombre}</Text>
                    <Text style={estilos.detalle}>{[l.categoria, l.horario].filter(Boolean).join(" · ")}</Text>
                  </View>
                </Pressable>
              ))}
            </ScrollView>
          </>
        )}

        {elegido && (
          <>
            <Text style={estilos.etiqueta}>Horario de inicio</Text>
            <View style={estilos.campo}>
              <Feather name="clock" size={18} color={colores.textoSuave} />
              <TextInput accessibilityLabel="Horario de inicio"
                style={estilos.entrada}
                value={hora}
                onChangeText={cambiarHora}
                placeholder="HH:MM"
                placeholderTextColor={colores.textoClaro}
                keyboardType="number-pad"
                maxLength={5}
              />
            </View>
          </>
        )}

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
                <Text style={estilos.etiqueta}>Horarios alternativos disponibles</Text>
                <View style={estilos.alternativas}>
                  {conflicto.opciones.map((opcion) => (
                    <Pressable accessibilityRole="button" key={opcion} style={[estilos.alternativa, hora === opcion && estilos.alternativaActiva]} onPress={() => setHora(opcion)}>
                      <Text style={[estilos.textoAlternativa, hora === opcion && estilos.textoAlternativaActiva]}>{opcion}</Text>
                    </Pressable>
                  ))}
                </View>
              </>
            )}
          </View>
        )}

        {!!error && <Text style={estilos.error}>{error}</Text>}

        <Pressable accessibilityRole="button" style={[estilos.boton, guardando && { opacity: 0.7 }]} onPress={agregar} disabled={guardando}>
          {guardando ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoBoton}>Agregar al día</Text>}
        </Pressable>
      </View>
    </Modal>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: "rgba(40, 20, 15, 0.35)" },
  hoja: {
    width: "100%", maxWidth: 480, alignSelf: "center", maxHeight: "85%", backgroundColor: colores.fondo,
    borderTopLeftRadius: 24, borderTopRightRadius: 24, paddingHorizontal: 24, paddingTop: 10, paddingBottom: 32,
  },
  manija: { alignSelf: "center", width: 40, height: 4, borderRadius: 2, backgroundColor: colores.pista, marginBottom: 16 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 4, marginBottom: 16 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16, marginBottom: 12,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  entrada: { flex: 1, minWidth: 0, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  lista: { maxHeight: 260, marginBottom: 12 },
  lugar: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 12, marginBottom: 8,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  elegido: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 14, marginBottom: 14,
    backgroundColor: colores.tarjeta, borderWidth: 2, borderColor: colores.bordo, borderRadius: 14,
  },
  nombre: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 2 },
  enlace: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo, textDecorationLine: "underline" },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, padding: 12 },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  conflicto: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginBottom: 14, gap: 10 },
  filaConflicto: { flexDirection: "row", gap: 12 },
  textoConflicto: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.error },
  detalleConflicto: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginTop: 2 },
  alternativas: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  alternativa: { height: 34, paddingHorizontal: 14, borderRadius: 17, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.fondo, justifyContent: "center" },
  alternativaActiva: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoAlternativa: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  textoAlternativaActiva: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  error: { fontFamily: fuentes.normal, fontSize: 13, color: colores.error, marginBottom: 10 },
  boton: { height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
});