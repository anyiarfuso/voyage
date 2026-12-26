import { useEffect, useState } from "react";
import { ActivityIndicator, Modal, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { panelVotacion, registrarVoto } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];

function cierreTexto(iso) {
  const [fecha, hora] = iso.split("T");
  const [, mes, dia] = fecha.split("-").map(Number);
  return `${dia} ${MESES[mes - 1]} a las ${hora.slice(0, 5)}`;
}

function iniciales(nombre) {
  return nombre.split(" ").filter(Boolean).slice(0, 2).map((p) => p[0].toUpperCase()).join("");
}

export default function VotacionActividad({ idItinerario, idActividad, token, onCerrar, onVotado, onSesionVencida }) {
  const [panel, setPanel] = useState(null);
  const [valor, setValor] = useState(null);
  const [comentario, setComentario] = useState("");
  const [guardando, setGuardando] = useState(false);

  function manejarError(e, titulo) {
    if (e.codigo === "sesion") {
      onCerrar();
      onSesionVencida(e.mensaje);
    } else {
      avisar(titulo, e.mensaje);
      if (e.codigo === "3.b" || e.codigo === "actividad") {
        onVotado();
        onCerrar();
      }
    }
  }

  async function cargar() {
    try {
      const datos = await panelVotacion(idItinerario, idActividad, token);
      setPanel(datos);
      setValor(datos.mi_voto ? datos.mi_voto.valor_voto : null);
      setComentario(datos.mi_voto?.comentario || "");
    } catch (e) {
      manejarError(e, "Votación");
      onCerrar();
    }
  }

  useEffect(() => {
    if (idActividad) {
      setPanel(null);
      cargar();
    }
  }, [idActividad]);

  async function votar() {
    if (!valor || guardando) return;
    setGuardando(true);
    try {
      const respuesta = await registrarVoto(idItinerario, idActividad, valor, comentario.trim() || null, token);
      const { a_favor, en_contra } = respuesta.recuento;
      avisarExito(respuesta.mensaje, `Van ${a_favor} a favor y ${en_contra} en contra.`);
      onVotado();
      await cargar();
    } catch (e) {
      manejarError(e, "No se pudo votar");
    } finally {
      setGuardando(false);
    }
  }

  const recuento = panel?.recuento;

  return (
    <Modal visible={!!idActividad} animationType="slide" onRequestClose={onCerrar}>
      <View style={estilos.pantalla}>
        {!panel ? (
          <ActivityIndicator color={colores.bordo} style={{ marginTop: 80 }} />
        ) : (
          <>
            <ScrollView contentContainerStyle={estilos.contenido}>
              <View style={estilos.encabezado}>
                <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onCerrar}>
                  <Feather name="chevron-left" size={22} color={colores.texto} />
                </Pressable>
                <View style={{ flex: 1, marginLeft: 12 }}>
                  <Text style={estilos.titulo} accessibilityRole="header">Votación</Text>
                  <Text style={estilos.subtitulo}>{panel.nombre_grupo}</Text>
                </View>
              </View>

              <View style={[estilos.estadoVotacion, !panel.abierta && estilos.estadoCerrada]}>
                <Feather name={panel.abierta ? "clock" : "lock"} size={15} color={panel.abierta ? colores.bordo : colores.textoSuave} />
                <Text style={estilos.textoEstado}>
                  {panel.abierta ? `Abierta · cierra el ${cierreTexto(panel.fecha_cierre_votacion)}` : `Cerrada · ${panel.estado}`}
                </Text>
              </View>

              <View style={estilos.tarjeta}>
                <Text style={estilos.horario}>Día {panel.dia} · {panel.hora_inicio_prevista}</Text>
                <Text style={estilos.nombre}>{panel.nombre}</Text>
                {!!panel.descripcion && <Text style={estilos.descripcion}>{panel.descripcion}</Text>}
                <View style={estilos.filaRecuento}>
                  <View style={estilos.cuenta}>
                    <Feather name="thumbs-up" size={15} color={colores.bordo} />
                    <Text style={estilos.textoCuenta}>{recuento.a_favor} a favor</Text>
                  </View>
                  <View style={estilos.cuenta}>
                    <Feather name="thumbs-down" size={15} color={colores.textoSuave} />
                    <Text style={estilos.textoCuenta}>{recuento.en_contra} en contra</Text>
                  </View>
                </View>
                <View style={estilos.barra}>
                  <View style={[estilos.relleno, { width: `${recuento.porcentaje_aprobacion}%` }]} />
                </View>
                <Text style={estilos.porcentaje}>{recuento.porcentaje_aprobacion}% de aprobación</Text>
              </View>

              {panel.abierta && (
                <>
                  <Text style={estilos.etiqueta}>{panel.mi_voto ? "Tu voto (podés cambiarlo)" : "Tu voto"}</Text>
                  <View style={estilos.chips}>
                    {["A favor", "En contra"].map((opcion) => {
                      const activo = valor === opcion;
                      return (
                        <Pressable accessibilityRole="button" key={opcion} style={[estilos.chip, activo && estilos.chipActivo]} onPress={() => setValor(opcion)}>
                          <Feather name={opcion === "A favor" ? "thumbs-up" : "thumbs-down"} size={16} color={activo ? colores.sobreBordo : colores.texto} />
                          <Text style={[estilos.textoChip, activo && { color: colores.sobreBordo }]}>{opcion}</Text>
                        </Pressable>
                      );
                    })}
                  </View>
                  <Text style={estilos.etiqueta}>Comentario (opcional)</Text>
                  <TextInput accessibilityLabel="Comentario (opcional)"
                    style={estilos.campo}
                    value={comentario}
                    onChangeText={setComentario}
                    maxLength={200}
                    multiline
                    placeholder="Contale al grupo qué te parece"
                    placeholderTextColor={colores.textoClaro}
                  />
                </>
              )}

              <Text style={estilos.seccion}>Votos del grupo</Text>
              {panel.votos.length === 0 && <Text style={estilos.vacio}>Todavía nadie votó.</Text>}
              {panel.votos.map((v, i) => (
                <View key={i} style={estilos.voto}>
                  <View style={estilos.avatar}>
                    <Text style={estilos.iniciales}>{iniciales(v.nombre_completo)}</Text>
                  </View>
                  <View style={{ flex: 1 }}>
                    <Text style={estilos.nombreVoto}>{v.es_mio ? "Vos" : v.nombre_completo.split(" ")[0]}</Text>
                    {!!v.comentario && <Text style={estilos.comentario}>{v.comentario}</Text>}
                  </View>
                  <Feather
                    name={v.valor_voto === "A favor" ? "thumbs-up" : "thumbs-down"}
                    size={18}
                    color={v.valor_voto === "A favor" ? colores.bordo : colores.textoSuave}
                  />
                </View>
              ))}
            </ScrollView>

            {panel.abierta && (
              <View style={estilos.pie}>
                <Pressable accessibilityRole="button" style={[estilos.boton, (!valor || guardando) && { opacity: 0.5 }]} onPress={votar} disabled={!valor || guardando}>
                  {guardando
                    ? <ActivityIndicator color={colores.sobreBordo} />
                    : <Text style={estilos.textoBoton}>{panel.mi_voto ? "Cambiar voto" : "Registrar voto"}</Text>}
                </Pressable>
              </View>
            )}
          </>
        )}
      </View>
    </Modal>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo, width: "100%", maxWidth: 480, alignSelf: "center" },
  contenido: { padding: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", marginBottom: 18 },
  botonRedondo: { width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: colores.borde },
  titulo: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  estadoVotacion: { flexDirection: "row", alignItems: "center", gap: 8, backgroundColor: tono("#f0e0b0"), borderRadius: 12, paddingVertical: 10, paddingHorizontal: 14, marginBottom: 14 },
  estadoCerrada: { backgroundColor: colores.segmento },
  textoEstado: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto, flex: 1 },
  tarjeta: { backgroundColor: colores.tarjeta, borderRadius: 16, padding: 16, borderWidth: 1, borderColor: colores.borde, marginBottom: 18 },
  horario: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.textoSuave },
  nombre: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto, marginTop: 4 },
  descripcion: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 6, lineHeight: 19 },
  filaRecuento: { flexDirection: "row", gap: 18, marginTop: 14 },
  cuenta: { flexDirection: "row", alignItems: "center", gap: 6 },
  textoCuenta: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto },
  barra: { height: 8, borderRadius: 4, backgroundColor: colores.pista, marginTop: 12, overflow: "hidden" },
  relleno: { height: 8, backgroundColor: colores.bordo },
  porcentaje: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 6 },
  etiqueta: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto, marginBottom: 8 },
  chips: { flexDirection: "row", gap: 10, marginBottom: 16 },
  chip: { flex: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, paddingVertical: 12, borderRadius: 14, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta },
  chipActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoChip: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  campo: { minHeight: 70, borderRadius: 14, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta, padding: 12, fontFamily: fuentes.normal, fontSize: 14, color: colores.texto, textAlignVertical: "top", marginBottom: 20 },
  seccion: { fontFamily: fuentes.titulo, fontSize: 17, color: colores.texto, marginBottom: 10 },
  vacio: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  voto: { flexDirection: "row", alignItems: "center", gap: 12, paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: colores.borde },
  avatar: { width: 36, height: 36, borderRadius: 18, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  iniciales: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.sobreBordo },
  nombreVoto: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  comentario: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  pie: { padding: 20, paddingTop: 12, borderTopWidth: 1, borderTopColor: colores.borde },
  boton: { backgroundColor: colores.bordo, borderRadius: 28, paddingVertical: 16, alignItems: "center" },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.sobreBordo },
});