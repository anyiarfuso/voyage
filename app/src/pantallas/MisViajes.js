import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { iniciales } from "./Perfil";
import { misViajes, unirseAViaje } from "../api";
import { avisarExito, avisarInfo } from "../avisar";
import { rangoCorto } from "../formato";
import { colores, fuentes, tono } from "../tema";

const COLOR_ESTADO = {
  "Confirmado": { fondo: tono("#dce8d3"), texto: tono("#3f6646") },
  "Votación abierta": { fondo: tono("#f3e3b5"), texto: tono("#7a5a12") },
  "Cancelado": { fondo: tono("#f5d9cf"), texto: colores.error },
};

function Viaje({ viaje, onPress }) {
  const tono = COLOR_ESTADO[viaje.estado] || { fondo: colores.segmento, texto: colores.textoSuave };
  const tipo = viaje.tipo === "Grupal"
    ? `Grupal · ${viaje.cant_integrantes} ${viaje.cant_integrantes === 1 ? "persona" : "personas"}`
    : "Individual";
  const detalle = viaje.tiene_itinerario
    ? `${viaje.cant_actividades} ${viaje.cant_actividades === 1 ? "actividad" : "actividades"} · ${viaje.cant_dias} ${viaje.cant_dias === 1 ? "día" : "días"}`
    : `${viaje.ciudad} · itinerario sin armar`;
  return (
    <Pressable accessibilityRole="button" style={estilos.tarjeta} onPress={onPress}>
      <View style={estilos.imagen}>
        <Feather name={viaje.tipo === "Grupal" ? "users" : "map"} size={22} color={colores.sobreBordo} />
        <View style={[estilos.estado, { backgroundColor: tono.fondo }]}>
          <Text style={[estilos.textoEstado, { color: tono.texto }]}>{viaje.estado}</Text>
        </View>
      </View>
      <View style={estilos.cuerpo}>
        <Text style={estilos.titulo} numberOfLines={1}>{viaje.titulo}</Text>
        <Text style={estilos.subtitulo}>{rangoCorto(viaje.fecha_inicio, viaje.fecha_fin)} · {tipo}</Text>
        <View style={estilos.filaPie}>
          <Text style={estilos.detalle}>{detalle}</Text>
          {viaje.tipo === "Grupal" && (
            <View style={estilos.avatares}>
              {viaje.integrantes.map((nombre, i) => (
                <View key={`${nombre}${i}`} style={[estilos.avatar, i > 0 && { marginLeft: -8 }]}>
                  <Text style={estilos.textoAvatar}>{iniciales(nombre)}</Text>
                </View>
              ))}
            </View>
          )}
        </View>
      </View>
    </Pressable>
  );
}

export default function MisViajes({ token, codigoInicial, onVolver, onAbrirViaje, onAbrirGrupo, onSesionVencida }) {
  const [viajes, setViajes] = useState(null);
  const [pestana, setPestana] = useState("proximos");
  const [codigo, setCodigo] = useState(codigoInicial || "");
  const [error, setError] = useState(null);
  const [uniendo, setUniendo] = useState(false);

  useEffect(() => {
    misViajes(token)
      .then(setViajes)
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e.mensaje)));
  }, []);

  async function unirme() {
    setError(null);
    if (!codigo.trim()) {
      setError("Ingresá el código de invitación");
      return;
    }
    setUniendo(true);
    try {
      const respuesta = await unirseAViaje(codigo.trim(), token);
      if (respuesta.ya_integrante) {
        avisarInfo(respuesta.mensaje, respuesta.grupo.nombre_grupo);
      } else {
        avisarExito(respuesta.mensaje, `${respuesta.grupo.nombre_ciudad} · ya podés ver el viaje.`);
      }
      setCodigo("");
      onAbrirGrupo(respuesta.grupo);
      return;
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      setError(e.codigo === "2.b" ? "El código ya no está vigente: el viaje finalizó o fue cancelado" : e.mensaje);
    }
    setUniendo(false);
  }

  const lista = viajes ? viajes[pestana] : [];

  return (
    <ScrollView style={estilos.pantalla} contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <Text style={estilos.tituloPantalla}>Mis viajes</Text>
      </View>

      <View style={estilos.selector}>
        {[["proximos", "Próximos"], ["pasados", "Pasados"]].map(([valor, texto]) => (
          <Pressable accessibilityRole="button" key={valor} style={[estilos.opcion, pestana === valor && estilos.opcionActiva]} onPress={() => setPestana(valor)}>
            <Text style={[estilos.textoOpcion, pestana === valor && estilos.textoOpcionActiva]}>{texto}</Text>
          </Pressable>
        ))}
      </View>

      {!viajes && !error && <ActivityIndicator style={{ margin: 24 }} color={colores.bordo} />}
      {viajes && lista.length === 0 && (
        <Text style={estilos.vacio}>{pestana === "proximos" ? "Todavía no tenés viajes planificados." : "No tenés viajes pasados."}</Text>
      )}
      {lista.map((v) => (
        <Viaje key={v.id_itinerario} viaje={v} onPress={() => onAbrirViaje(v)} />
      ))}

      <View style={estilos.unirse}>
        <Text style={estilos.tituloUnirse}>¿Te invitaron a un viaje?</Text>
        <Text style={estilos.etiqueta}>Código de invitación</Text>
        <View style={estilos.filaCodigo}>
          <View style={estilos.campo}>
            <TextInput accessibilityLabel="Código de invitación"
              style={estilos.entrada}
              value={codigo}
              onChangeText={(texto) => { setCodigo(texto.toUpperCase()); setError(null); }}
              placeholder="Ej.: VYG-7K2Q"
              placeholderTextColor={colores.textoClaro}
              autoCapitalize="characters"
              autoCorrect={false}
              maxLength={20}
              onSubmitEditing={unirme}
            />
          </View>
          <Pressable accessibilityRole="button" style={[estilos.botonUnirme, uniendo && { opacity: 0.7 }]} onPress={unirme} disabled={uniendo}>
            {uniendo ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoUnirme}>Unirme</Text>}
          </Pressable>
        </View>
        {!!error && (
          <View style={estilos.error}>
            <Feather name="alert-triangle" size={16} color={colores.error} />
            <Text style={estilos.textoError}>{error}</Text>
          </View>
        )}
      </View>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { paddingHorizontal: 24, paddingTop: 12, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 18 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  tituloPantalla: { fontFamily: fuentes.titulo, fontSize: 24, color: colores.texto },
  selector: { flexDirection: "row", padding: 3, borderRadius: 20, backgroundColor: colores.segmento, marginBottom: 18 },
  opcion: { flex: 1, height: 36, borderRadius: 18, alignItems: "center", justifyContent: "center" },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcion: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  textoOpcionActiva: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, textAlign: "center", marginVertical: 24 },
  tarjeta: {
    borderRadius: 20, overflow: "hidden", marginBottom: 14,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  imagen: { height: 84, backgroundColor: colores.bordo, padding: 14, flexDirection: "row", justifyContent: "space-between", alignItems: "flex-start" },
  estado: { borderRadius: 10, paddingHorizontal: 10, paddingVertical: 3 },
  textoEstado: { fontFamily: fuentes.negrita, fontSize: 11.5 },
  cuerpo: { padding: 14 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 18, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 3 },
  filaPie: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginTop: 8 },
  detalle: { flex: 1, fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.texto },
  avatares: { flexDirection: "row" },
  avatar: {
    width: 26, height: 26, borderRadius: 13, backgroundColor: colores.bordo, borderWidth: 2, borderColor: colores.tarjeta,
    alignItems: "center", justifyContent: "center",
  },
  textoAvatar: { fontFamily: fuentes.negrita, fontSize: 9.5, color: colores.sobreBordo },
  unirse: { marginTop: 8, padding: 18, borderRadius: 20, backgroundColor: colores.segmento },
  tituloUnirse: { fontFamily: fuentes.titulo, fontSize: 17, color: colores.texto, marginBottom: 10 },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  filaCodigo: { flexDirection: "row", gap: 10 },
  campo: {
    flex: 1, height: 48, paddingHorizontal: 14, justifyContent: "center",
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  entrada: { fontFamily: fuentes.negrita, fontSize: 15, letterSpacing: 1, color: colores.texto, outlineStyle: "none" },
  botonUnirme: { height: 48, paddingHorizontal: 22, borderRadius: 24, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoUnirme: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  error: { flexDirection: "row", alignItems: "center", gap: 8, marginTop: 10 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, color: colores.error },
});