import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import DetallePromocionComercio from "./DetallePromocionComercio";
import Etiqueta from "./Etiqueta";
import { buscarEnComercio } from "../api";
import { colores, fuentes } from "../tema";

export default function BuscadorComercio({ token, onSesionVencida, estilo }) {
  const [texto, setTexto] = useState("");
  const [resultado, setResultado] = useState(null);
  const [buscando, setBuscando] = useState(false);
  const [elegida, setElegida] = useState(null);

  useEffect(() => {
    const limpio = texto.trim();
    if (limpio.length < 2) {
      setResultado(null);
      return;
    }
    let vigente = true;
    setBuscando(true);
    const espera = setTimeout(() => {
      buscarEnComercio(limpio, token)
        .then((datos) => vigente && setResultado(datos))
        .catch((e) => {
          if (!vigente) return;
          if (e.codigo === "sesion") onSesionVencida(e.mensaje);
          else setResultado({ promociones: [], canjes: [], error: e.mensaje });
        })
        .finally(() => vigente && setBuscando(false));
    }, 300);
    return () => {
      vigente = false;
      clearTimeout(espera);
    };
  }, [texto]);

  function abrir(idPromocion) {
    setElegida(idPromocion);
    setTexto("");
    setResultado(null);
  }

  const vacio = resultado && !resultado.error && resultado.promociones.length === 0 && resultado.canjes.length === 0;

  return (
    <View style={[estilos.contenedor, estilo]}>
      <View style={estilos.campo}>
        <Feather name="search" size={16} color={colores.textoSuave} />
        <TextInput accessibilityLabel="Buscar promociones o códigos"
          style={estilos.entrada}
          value={texto}
          onChangeText={setTexto}
          placeholder="Buscar promociones o códigos"
          placeholderTextColor={colores.textoClaro}
          maxLength={50}
          autoCorrect={false}
        />
        {buscando && <ActivityIndicator size="small" color={colores.bordo} />}
        {!!texto && !buscando && (
          <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={() => setTexto("")} hitSlop={8}>
            <Feather name="x" size={16} color={colores.textoSuave} />
          </Pressable>
        )}
      </View>

      {resultado && (
        <View style={estilos.resultados}>
          {!!resultado.error && <Text style={estilos.vacio}>{resultado.error}</Text>}
          {vacio && <Text style={estilos.vacio}>No encontramos promociones ni códigos.</Text>}
          {resultado.promociones.length > 0 && <Text style={estilos.seccion}>PROMOCIONES</Text>}
          {resultado.promociones.map((p) => (
            <Pressable accessibilityRole="button" key={`p${p.id_promocion}`} style={estilos.fila} onPress={() => abrir(p.id_promocion)}>
              <Text style={estilos.beneficio}>{p.beneficio}</Text>
              <Text style={estilos.nombre} numberOfLines={1}>{p.titulo_promo}</Text>
              <Text style={estilos.estado}>{p.estado}</Text>
            </Pressable>
          ))}
          {resultado.canjes.length > 0 && <Text style={estilos.seccion}>CÓDIGOS</Text>}
          {resultado.canjes.map((c) => (
            <Pressable accessibilityRole="button" key={c.codigo_temporal} style={estilos.fila} onPress={() => abrir(c.id_promocion)}>
              <Text style={estilos.codigo}>{c.codigo_temporal}</Text>
              <Text style={estilos.nombre} numberOfLines={1}>{c.titulo_promo}</Text>
              <Etiqueta texto={c.estado} />
            </Pressable>
          ))}
        </View>
      )}

      <DetallePromocionComercio
        idPromocion={elegida}
        token={token}
        onCerrar={() => setElegida(null)}
        onSesionVencida={onSesionVencida}
      />
    </View>
  );
}

const estilos = StyleSheet.create({
  contenedor: { flex: 1, maxWidth: 420, zIndex: 30 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 10, height: 42, paddingHorizontal: 14, borderRadius: 21,
    backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde,
  },
  entrada: { flex: 1, minWidth: 0, fontFamily: fuentes.normal, fontSize: 14, color: colores.texto, outlineStyle: "none" },
  resultados: {
    position: "absolute", top: 48, left: 0, right: 0, padding: 8, borderRadius: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
    shadowColor: "#000", shadowOpacity: 0.12, shadowRadius: 16, shadowOffset: { width: 0, height: 6 },
  },
  seccion: { fontFamily: fuentes.negrita, fontSize: 10.5, letterSpacing: 0.8, color: colores.textoSuave, paddingHorizontal: 8, paddingTop: 6, paddingBottom: 4 },
  fila: { flexDirection: "row", alignItems: "center", gap: 10, minHeight: 40, paddingHorizontal: 8, borderRadius: 10 },
  beneficio: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo, width: 64 },
  codigo: { fontFamily: fuentes.negrita, fontSize: 13, letterSpacing: 0.5, color: colores.texto, width: 96 },
  nombre: { flex: 1, fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto },
  estado: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  vacio: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.textoSuave, padding: 8 },
});