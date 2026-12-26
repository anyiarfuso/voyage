import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { formularioGasto, registrarGasto } from "../api";
import { avisarExito } from "../avisar";
import { pesos } from "./GastosGrupo";
import { iniciales } from "./Perfil";
import { colores, fuentes, tono } from "../tema";

function aCentavos(texto) {
  const limpio = (texto || "").replace(/\./g, "").replace(",", ".").trim();
  if (!/^\d+(\.\d{1,2})?$/.test(limpio)) return null;
  return Math.round(Number(limpio) * 100);
}

function dividirIgual(centavos, cantidad) {
  const parte = Math.floor(centavos / cantidad);
  const sobrante = centavos - parte * cantidad;
  return Array.from({ length: cantidad }, (_, i) => parte + (i < sobrante ? 1 : 0));
}

function primerNombre(nombre) {
  return (nombre || "").split(" ")[0];
}

export default function AgregarGasto({ token, idGrupo, onVolver, onGuardado, onSesionVencida }) {
  const [formulario, setFormulario] = useState(null);
  const [monto, setMonto] = useState("");
  const [descripcion, setDescripcion] = useState("");
  const [categoria, setCategoria] = useState(null);
  const [pagador, setPagador] = useState(null);
  const [modo, setModo] = useState("Igual");
  const [participantes, setParticipantes] = useState([]);
  const [montos, setMontos] = useState({});
  const [error, setError] = useState(null);
  const [guardando, setGuardando] = useState(false);

  useEffect(() => {
    formularioGasto(idGrupo, token)
      .then((datos) => {
        setFormulario(datos);
        setParticipantes(datos.integrantes.map((i) => i.id_usuario));
      })
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e)));
  }, []);

  function alternar(id) {
    setError(null);
    setParticipantes((actuales) => (actuales.includes(id) ? actuales.filter((p) => p !== id) : [...actuales, id]));
  }

  const totalCentavos = aCentavos(monto);
  const elegidos = formulario ? formulario.integrantes.filter((i) => participantes.includes(i.id_usuario)) : [];
  const partesIguales = totalCentavos && elegidos.length ? dividirIgual(totalCentavos, elegidos.length) : [];
  const sumaMontos = elegidos.reduce((suma, i) => suma + (aCentavos(montos[i.id_usuario]) || 0), 0);
  const diferencia = totalCentavos ? totalCentavos - sumaMontos : 0;

  async function guardar() {
    setError(null);
    setGuardando(true);
    try {
      const resumen = await registrarGasto(idGrupo, {
        monto: monto.trim() === "" ? null : totalCentavos === null ? monto : (totalCentavos / 100).toFixed(2),
        descripcion,
        categoria,
        id_pagador: pagador,
        modo,
        participantes: elegidos.map((i) => ({
          id_usuario: i.id_usuario,
          monto_asignado: modo === "Montos" && aCentavos(montos[i.id_usuario]) !== null
            ? (aCentavos(montos[i.id_usuario]) / 100).toFixed(2)
            : null,
        })),
      }, token);
      avisarExito("Gasto guardado", `${descripcion.trim()} · ${pesos(totalCentavos / 100)}`);
      onGuardado(resumen);
      return;
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      setError(e);
    }
    setGuardando(false);
  }

  if (!formulario) {
    return (
      <View style={[estilos.pantalla, { justifyContent: "center" }]}>
        {error ? <Text style={[estilos.textoError, { textAlign: "center" }]}>{error.mensaje}</Text> : <ActivityIndicator color={colores.bordo} />}
      </View>
    );
  }

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
        <View style={estilos.encabezado}>
          <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
            <Feather name="chevron-left" size={22} color={colores.texto} />
          </Pressable>
          <View style={{ flex: 1 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Agregar gasto</Text>
            <Text style={estilos.subtitulo}>{formulario.nombre_grupo}</Text>
          </View>
        </View>

        <Text style={estilos.etiqueta}>Monto</Text>
        <View style={estilos.campoMonto}>
          <Text style={estilos.signo}>$</Text>
          <TextInput accessibilityLabel="Monto"
            style={estilos.entradaMonto}
            value={monto}
            onChangeText={(t) => { setMonto(t.replace(/[^\d.,]/g, "")); setError(null); }}
            placeholder="0"
            placeholderTextColor={colores.textoClaro}
            keyboardType="decimal-pad"
            maxLength={14}
          />
        </View>

        <Text style={estilos.etiqueta}>Descripción</Text>
        <TextInput accessibilityLabel="Descripción"
          style={estilos.campo}
          value={descripcion}
          onChangeText={(t) => { setDescripcion(t); setError(null); }}
          placeholder="Ej.: Cena en Pichincha"
          placeholderTextColor={colores.textoClaro}
          maxLength={200}
        />

        <Text style={estilos.etiqueta}>Categoría</Text>
        <View style={estilos.chips}>
          {formulario.categorias.map((c) => (
            <Pressable accessibilityRole="button" key={c} style={[estilos.chip, categoria === c && estilos.chipActivo]} onPress={() => { setCategoria(c); setError(null); }}>
              <Text style={[estilos.textoChip, categoria === c && { color: colores.sobreBordo }]}>{c}</Text>
            </Pressable>
          ))}
        </View>

        <Text style={estilos.etiqueta}>¿Quién pagó?</Text>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={estilos.personas}>
          {formulario.integrantes.map((i) => {
            const activo = pagador === i.id_usuario;
            return (
              <Pressable accessibilityRole="button" key={i.id_usuario} style={estilos.persona} onPress={() => { setPagador(i.id_usuario); setError(null); }}>
                <View style={[estilos.avatar, activo && estilos.avatarActivo]}>
                  <Text style={[estilos.textoAvatar, activo && { color: colores.sobreBordo }]}>{iniciales(i.nombre_completo)}</Text>
                </View>
                <Text style={[estilos.nombrePersona, activo && { fontFamily: fuentes.negrita }]} numberOfLines={1}>
                  {primerNombre(i.nombre_completo)}
                </Text>
              </Pressable>
            );
          })}
        </ScrollView>

        <View style={estilos.filaEntre}>
          <Text style={estilos.etiqueta}>Dividir entre</Text>
          <View style={estilos.segmento}>
            {formulario.modos.map((m) => (
              <Pressable accessibilityRole="button" key={m} style={[estilos.opcionSegmento, modo === m && estilos.segmentoActivo]} onPress={() => { setModo(m); setError(null); }}>
                <Text style={[estilos.textoSegmento, modo === m && { color: colores.sobreBordo }]}>{m}</Text>
              </Pressable>
            ))}
          </View>
        </View>

        {formulario.integrantes.map((i) => {
          const elegido = participantes.includes(i.id_usuario);
          const indice = elegidos.findIndex((e) => e.id_usuario === i.id_usuario);
          return (
            <View key={i.id_usuario} style={estilos.participante}>
              <Pressable accessibilityRole="button" style={estilos.filaParticipante} onPress={() => alternar(i.id_usuario)}>
                <View style={[estilos.casilla, elegido && estilos.casillaActiva]}>
                  {elegido && <Feather name="check" size={14} color={colores.sobreBordo} />}
                </View>
                <Text style={[estilos.nombreParticipante, !elegido && { color: colores.textoClaro }]}>{i.nombre_completo}</Text>
              </Pressable>
              {elegido && modo === "Igual" && (
                <Text style={estilos.parte}>{partesIguales.length ? pesos(partesIguales[indice] / 100) : "–"}</Text>
              )}
              {elegido && modo === "Montos" && (
                <View style={estilos.campoParte}>
                  <Text style={estilos.signoParte}>$</Text>
                  <TextInput accessibilityLabel="0"
                    style={estilos.entradaParte}
                    value={montos[i.id_usuario] || ""}
                    onChangeText={(t) => { setMontos({ ...montos, [i.id_usuario]: t.replace(/[^\d.,]/g, "") }); setError(null); }}
                    placeholder="0"
                    placeholderTextColor={colores.textoClaro}
                    keyboardType="decimal-pad"
                    maxLength={14}
                  />
                </View>
              )}
            </View>
          );
        })}

        {modo === "Montos" && totalCentavos > 0 && diferencia !== 0 && (
          <Text style={estilos.diferencia}>
            {diferencia > 0 ? `Faltan asignar ${pesos(diferencia / 100)}` : `Te pasaste por ${pesos(-diferencia / 100)}`}
          </Text>
        )}

        {error && (
          <View style={estilos.error}>
            <View style={estilos.filaError}>
              <Feather name="alert-triangle" size={18} color={colores.error} />
              <Text style={estilos.textoError}>{error.mensaje}</Text>
            </View>
            {Array.isArray(error.opciones) && <Text style={estilos.detalleError}>Falta: {error.opciones.join(", ")}</Text>}
            {error.opciones && error.opciones.diferencia !== undefined && (
              <Text style={estilos.detalleError}>Diferencia: {pesos(error.opciones.diferencia)}</Text>
            )}
          </View>
        )}
      </ScrollView>

      <View style={estilos.pie}>
        <Pressable accessibilityRole="button" style={[estilos.botonPrimario, guardando && { opacity: 0.7 }]} onPress={guardar} disabled={guardando}>
          {guardando ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoPrimario}>Guardar gasto</Text>}
        </Pressable>
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { paddingHorizontal: 24, paddingTop: 20, paddingBottom: 24 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 20 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6, marginTop: 6 },
  campoMonto: {
    flexDirection: "row", alignItems: "center", gap: 8, height: 64, paddingHorizontal: 18, marginBottom: 10,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 16,
  },
  signo: { fontFamily: fuentes.titulo, fontSize: 26, color: colores.textoSuave },
  entradaMonto: { flex: 1, minWidth: 0, fontFamily: fuentes.titulo, fontSize: 28, color: colores.texto, outlineStyle: "none" },
  campo: {
    height: 50, paddingHorizontal: 16, marginBottom: 10, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14, outlineStyle: "none",
  },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginBottom: 10 },
  chip: { paddingHorizontal: 16, paddingVertical: 9, borderRadius: 18, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  chipActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoChip: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto },
  personas: { gap: 14, paddingBottom: 10 },
  persona: { alignItems: "center", width: 58 },
  avatar: {
    width: 46, height: 46, borderRadius: 23, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
    alignItems: "center", justifyContent: "center",
  },
  avatarActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoAvatar: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
  nombrePersona: { fontFamily: fuentes.normal, fontSize: 12, color: colores.texto, marginTop: 5 },
  filaEntre: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginTop: 6, marginBottom: 8 },
  segmento: { flexDirection: "row", padding: 3, borderRadius: 16, backgroundColor: colores.segmento },
  opcionSegmento: { paddingHorizontal: 14, paddingVertical: 6, borderRadius: 13 },
  segmentoActivo: { backgroundColor: colores.bordo },
  textoSegmento: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.texto },
  participante: {
    flexDirection: "row", alignItems: "center", minHeight: 52, paddingHorizontal: 14, marginBottom: 8,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  filaParticipante: { flex: 1, flexDirection: "row", alignItems: "center", gap: 12, paddingVertical: 12 },
  casilla: { width: 22, height: 22, borderRadius: 6, borderWidth: 1.5, borderColor: colores.borde, alignItems: "center", justifyContent: "center" },
  casillaActiva: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  nombreParticipante: { flex: 1, fontFamily: fuentes.normal, fontSize: 14.5, color: colores.texto },
  parte: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  campoParte: {
    flexDirection: "row", alignItems: "center", gap: 4, width: 120, height: 38, paddingHorizontal: 10,
    backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde, borderRadius: 10,
  },
  signoParte: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  entradaParte: { flex: 1, minWidth: 0, fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto, textAlign: "right", outlineStyle: "none" },
  diferencia: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.error, textAlign: "right", marginTop: 2 },
  error: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginTop: 12, gap: 8 },
  filaError: { flexDirection: "row", alignItems: "center", gap: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  detalleError: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginLeft: 30 },
  pie: { paddingHorizontal: 24, paddingTop: 14, paddingBottom: 28, borderTopWidth: 1, borderTopColor: colores.borde },
  botonPrimario: { height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
});