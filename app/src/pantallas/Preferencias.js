import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { obtenerPreferencias, registrarPreferencias } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const NIVELES = ["Bajo", "Medio", "Alto", "Muy alto"];
const RITMOS = ["Lento", "Moderado", "Intenso"];
const PRESUPUESTOS = ["Bajo", "Medio", "Alto"];

function Segmentos({ opciones, valor, onCambiar, chico }) {
  return (
    <View style={[estilos.segmentos, chico && { flex: 1 }]}>
      {opciones.map((o) => (
        <Pressable accessibilityRole="button"
          key={o}
          onPress={() => onCambiar(o)}
          style={[estilos.segmento, valor === o && estilos.segmentoActivo]}
        >
          <Text style={[estilos.textoSegmento, chico && { fontSize: 12 }, valor === o && estilos.textoSegmentoActivo]}>{o}</Text>
        </Pressable>
      ))}
    </View>
  );
}

export default function Preferencias({ token, onListo, onVolver }) {
  const [categorias, setCategorias] = useState([]);
  const [niveles, setNiveles] = useState({});
  const [ritmo, setRitmo] = useState("Moderado");
  const [presupuesto, setPresupuesto] = useState("Medio");
  const [edad, setEdad] = useState("");
  const [error, setError] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [guardando, setGuardando] = useState(false);

  useEffect(() => {
    obtenerPreferencias(token)
      .then((datos) => {
        setCategorias(datos.categorias);
        const registrados = {};
        for (const p of datos.preferencias) {
          if (p.tipo_preferencia === "Categoría de interés") {
            registrados[p.id_categoria] = p.valor;
          } else if (p.tipo_preferencia === "Ritmo de viaje") {
            setRitmo(p.valor);
          } else if (p.tipo_preferencia === "Presupuesto") {
            setPresupuesto(p.valor);
          }
        }
        setNiveles(registrados);
        if (datos.edad) {
          setEdad(String(datos.edad));
        }
      })
      .catch((e) => setError(e))
      .finally(() => setCargando(false));
  }, [token]);

  function tocarCategoria(id) {
    const nuevos = { ...niveles };
    if (nuevos[id]) {
      delete nuevos[id];
    } else {
      nuevos[id] = "Medio";
    }
    setNiveles(nuevos);
  }

  async function guardar() {
    const numeroEdad = parseInt(edad, 10);
    if (!numeroEdad || numeroEdad < 1 || numeroEdad > 120) {
      setError({ mensaje: "Ingresá una edad válida" });
      return;
    }
    setError(null);
    setGuardando(true);
    try {
      const respuesta = await registrarPreferencias({
        seleccion_intereses: Object.entries(niveles).map(([id, nivel]) => ({
          id_categoria: Number(id),
          nivel_importancia: nivel,
        })),
        presupuesto_diario: presupuesto,
        ritmo_viaje: ritmo,
        edad: numeroEdad,
      }, token);
      avisarExito("Listo", respuesta.mensaje);
      onListo();
    } catch (e) {
      if (e.codigo === "sesion") {
        avisar("Sesión", e.mensaje);
        onVolver();
        return;
      }
      setError(e);
    }
    setGuardando(false);
  }

  if (cargando) {
    return (
      <View style={{ flex: 1, justifyContent: "center" }}>
        <ActivityIndicator color={colores.bordo} />
      </View>
    );
  }

  const elegidas = categorias.filter((c) => niveles[c.id_categoria]);

  return (
    <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <View>
          <Text style={estilos.tituloEncabezado}>Tus preferencias</Text>
          <Text style={estilos.paso}>Paso 2 de 2</Text>
        </View>
      </View>
      <View style={estilos.progreso} />

      <Text style={estilos.subtitulo}>¿Qué te gusta hacer cuando viajás?</Text>
      <View style={estilos.chips}>
        {categorias.map((c) => {
          const activa = Boolean(niveles[c.id_categoria]);
          return (
            <Pressable accessibilityRole="button"
              key={c.id_categoria}
              onPress={() => tocarCategoria(c.id_categoria)}
              style={[estilos.chip, activa && estilos.chipActivo]}
            >
              {activa && <Feather name="check" size={14} color={colores.sobreBordo} />}
              <Text style={[estilos.textoChip, activa && estilos.textoChipActivo]}>{c.nombre_categoria}</Text>
            </Pressable>
          );
        })}
      </View>
      <Text style={estilos.ayuda}>Elegí al menos 3.</Text>

      {elegidas.length > 0 && (
        <>
          <Text style={estilos.subtitulo}>Importancia de cada interés</Text>
          {elegidas.map((c) => (
            <View key={c.id_categoria} style={estilos.filaNivel}>
              <Text style={estilos.nombreNivel}>{c.nombre_categoria}</Text>
              <Segmentos
                opciones={NIVELES}
                valor={niveles[c.id_categoria]}
                onCambiar={(nivel) => setNiveles({ ...niveles, [c.id_categoria]: nivel })}
                chico
              />
            </View>
          ))}
        </>
      )}

      <Text style={estilos.subtitulo}>Ritmo de caminata</Text>
      <Segmentos opciones={RITMOS} valor={ritmo} onCambiar={setRitmo} />

      <View style={estilos.filaDatos}>
        <View style={{ width: 90 }}>
          <Text style={estilos.etiqueta}>Edad</Text>
          <View style={estilos.campo}>
            <TextInput accessibilityLabel="Edad"
              style={estilos.entrada}
              value={edad}
              onChangeText={(t) => setEdad(t.replace(/[^0-9]/g, ""))}
              keyboardType="number-pad"
              maxLength={3}
            />
          </View>
        </View>
        <View style={{ flex: 1 }}>
          <Text style={estilos.etiqueta}>Presupuesto diario</Text>
          <Segmentos opciones={PRESUPUESTOS} valor={presupuesto} onCambiar={setPresupuesto} />
        </View>
      </View>

      {error && (
        <View style={estilos.error}>
          <Feather name="alert-triangle" size={18} color={colores.error} />
          <Text style={estilos.textoError}>{error.mensaje}</Text>
        </View>
      )}

      <Pressable accessibilityRole="button" style={[estilos.botonPrimario, guardando && { opacity: 0.7 }]} onPress={guardar} disabled={guardando}>
        {guardando ? (
          <ActivityIndicator color={colores.sobreBordo} />
        ) : (
          <Text style={estilos.textoPrimario}>Guardar preferencias</Text>
        )}
      </Pressable>

      <Pressable accessibilityRole="button" style={estilos.omitir} onPress={onListo}>
        <Text style={estilos.textoOmitir}>Omitir por ahora</Text>
      </Pressable>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  tituloEncabezado: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  paso: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  progreso: { height: 4, borderRadius: 2, backgroundColor: colores.bordo, marginTop: 16, marginBottom: 8 },
  subtitulo: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto, marginTop: 18, marginBottom: 10 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  chip: {
    flexDirection: "row", alignItems: "center", gap: 6, paddingHorizontal: 16, paddingVertical: 9,
    borderRadius: 20, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta,
  },
  chipActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoChip: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  textoChipActivo: { color: colores.sobreBordo },
  ayuda: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 8 },
  filaNivel: { flexDirection: "row", alignItems: "center", gap: 10, marginBottom: 10 },
  nombreNivel: { width: 90, fontFamily: fuentes.normal, fontSize: 13, color: colores.texto },
  segmentos: { flexDirection: "row", backgroundColor: colores.segmento, borderRadius: 22, padding: 3 },
  segmento: { flex: 1, paddingVertical: 9, borderRadius: 19, alignItems: "center" },
  segmentoActivo: { backgroundColor: colores.bordo },
  textoSegmento: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  textoSegmentoActivo: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  filaDatos: { flexDirection: "row", gap: 16, marginTop: 18, marginBottom: 24 },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    height: 44, paddingHorizontal: 14, justifyContent: "center",
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  entrada: { fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  error: {
    flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: tono("#f5d9cf"),
    borderRadius: 14, padding: 14, marginBottom: 20,
  },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  botonPrimario: {
    height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.sobreBordo },
  omitir: { alignItems: "center", marginTop: 18 },
  textoOmitir: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
});