import { useEffect, useState } from "react";
import { ActivityIndicator, Keyboard, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { buscarCiudades, seleccionarCiudad } from "../api";
import { colores, fuentes } from "../tema";

const LETRAS_MINIMAS = 3;
const ESPERA_MS = 400;

export default function BuscadorCiudad({ ciudad, onElegir }) {
  const [texto, setTexto] = useState("");
  const [resultados, setResultados] = useState([]);
  const [buscando, setBuscando] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (ciudad || texto.trim().length < LETRAS_MINIMAS) {
      setResultados([]);
      return;
    }
    const reloj = setTimeout(() => {
      setBuscando(true);
      setError(null);
      buscarCiudades(texto.trim())
        .then(setResultados)
        .catch((e) => setError(e.mensaje))
        .finally(() => setBuscando(false));
    }, ESPERA_MS);
    return () => clearTimeout(reloj);
  }, [texto, ciudad]);

  function cambiarTexto(nuevo) {
    setTexto(nuevo);
    if (ciudad) onElegir(null);
  }

  async function elegir(resultado) {
    try {
      const elegida = await seleccionarCiudad(resultado);
      setTexto(`${elegida.nombre_ciudad}, ${elegida.pais}`);
      setResultados([]);
      Keyboard.dismiss();
      onElegir(elegida);
    } catch (e) {
      setError(e.mensaje);
    }
  }

  return (
    <View>
      <View style={estilos.campo}>
        <Feather name="map-pin" size={18} color={colores.textoSuave} />
        <TextInput accessibilityLabel="¿A dónde viajás?"
          style={estilos.entrada}
          value={texto}
          onChangeText={cambiarTexto}
          placeholder="¿A dónde viajás?"
          placeholderTextColor={colores.textoClaro}
        />
        {buscando
          ? <ActivityIndicator size="small" color={colores.bordo} />
          : <Feather name={ciudad ? "check" : "search"} size={18} color={ciudad ? colores.bordo : colores.textoSuave} />}
      </View>

      {error && <Text style={estilos.error}>{error}</Text>}

      {resultados.length > 0 && (
        <View style={estilos.lista}>
          {resultados.map((r, i) => (
            <Pressable accessibilityRole="button"
              key={`${r.nombre_ciudad}-${r.latitud}-${i}`}
              style={[estilos.resultado, i > 0 && estilos.separador]}
              onPress={() => elegir(r)}
            >
              <Feather name="map-pin" size={16} color={colores.textoSuave} />
              <View style={{ flex: 1, marginLeft: 10 }}>
                <Text style={estilos.nombre}>{r.nombre_ciudad}</Text>
                <Text style={estilos.detalle}>{[r.provincia, r.pais].filter(Boolean).join(", ")}</Text>
              </View>
            </Pressable>
          ))}
        </View>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  campo: {
    height: 50, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1.5, borderColor: colores.bordo,
    flexDirection: "row", alignItems: "center", paddingHorizontal: 14,
  },
  entrada: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, marginLeft: 10, paddingVertical: 0 },
  lista: {
    marginTop: 6, borderRadius: 14, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, overflow: "hidden",
  },
  resultado: { flexDirection: "row", alignItems: "center", paddingHorizontal: 14, paddingVertical: 10 },
  separador: { borderTopWidth: 1, borderTopColor: colores.borde },
  nombre: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 2 },
  error: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.error, marginTop: 8 },
});