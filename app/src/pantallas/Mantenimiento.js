import { createElement, useEffect, useState } from "react";
import { ActivityIndicator, Platform, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import MarcoAdmin from "../componentes/MarcoAdmin";
import AyudaPantalla from "../componentes/AyudaPantalla";

import { publicarMantenimiento, quitarMantenimiento, verMantenimiento } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes } from "../tema";
import { useMedidas } from "../medidas";

const LARGO = 200;
const COLOR_ESTADO = { Publicado: colores.verde, Quitado: colores.error, Terminado: colores.textoSuave };

function Franja({ mensaje, hasta }) {
  return (
    <View style={estilos.franja}>
      <Feather name="tool" size={16} color={colores.fondo} />
      <Text style={estilos.textoFranja}>
        {mensaje || "Así lo van a ver los usuarios"}
        {!!hasta && <Text style={{ fontFamily: fuentes.normal }}>{`  ·  Aviso vigente hasta el ${hasta}`}</Text>}
      </Text>
      <Feather name="x" size={18} color={colores.fondo} />
    </View>
  );
}

function CampoFechaHora({ valor, minimo, maximo, onCambiar }) {
  return (
    <View style={estilos.campo}>
      <Feather name="calendar" size={15} color={colores.textoSuave} />
      {Platform.OS === "web"
        ? createElement("input", {
          type: "datetime-local",
          "aria-label": "Mostrar hasta",
          value: valor,
          min: minimo,
          max: maximo,
          onChange: (e) => onCambiar(e.target.value),
          style: { flex: 1, marginLeft: 8, border: "none", outline: "none", background: "transparent", fontSize: 14, color: colores.texto, fontFamily: "inherit" },
        })
        : <TextInput accessibilityLabel="Mostrar hasta" style={estilos.entradaFecha} value={valor} onChangeText={onCambiar} placeholder="AAAA-MM-DDTHH:MM" />}
    </View>
  );
}

const DIAS = ["dom", "lun", "mar", "mié", "jue", "vie", "sáb"];

function textoFecha(valor) {
  if (!valor) return "";
  const fecha = new Date(valor);
  if (isNaN(fecha)) return "";
  const dos = (n) => String(n).padStart(2, "0");
  return `${DIAS[fecha.getDay()]} ${dos(fecha.getDate())}/${dos(fecha.getMonth() + 1)} a las ${dos(fecha.getHours())}:${dos(fecha.getMinutes())}`;
}

export default function Mantenimiento({ token, nombre, pendientes, onIr, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [mensaje, setMensaje] = useState("");
  const [hasta, setHasta] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [confirmarQuitar, setConfirmarQuitar] = useState(false);
  const { celular } = useMedidas();

  function fallo(e) {
    if (e.codigo === "sesion") onSesionVencida(e.mensaje);
    else avisar("Aviso de mantenimiento", e.mensaje);
  }

  useEffect(() => {
    verMantenimiento(token).then(setDatos).catch(fallo);
  }, []);

  async function publicar() {
    if (mensaje.trim().length < 10) {
      avisar("Aviso de mantenimiento", "Escribí un mensaje de al menos 10 caracteres");
      return;
    }
    if (!hasta) {
      avisar("Aviso de mantenimiento", "Elegí hasta cuándo se muestra el aviso");
      return;
    }
    setEnviando(true);
    try {
      setDatos(await publicarMantenimiento(mensaje.trim(), hasta, token));
      setMensaje("");
      setHasta("");
      avisarExito("Aviso publicado", "Todos los usuarios lo van a ver arriba de la pantalla.");
    } catch (e) {
      fallo(e);
    }
    setEnviando(false);
  }

  async function quitar() {
    setEnviando(true);
    try {
      setDatos(await quitarMantenimiento(datos.vigente.id_aviso, token));
      avisarExito("Aviso quitado", "Los usuarios ya no lo ven.");
    } catch (e) {
      fallo(e);
    }
    setConfirmarQuitar(false);
    setEnviando(false);
  }

  return (
    <MarcoAdmin nombre={nombre} actual="Mantenimiento" pendientes={pendientes} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
      <View style={{ marginBottom: 20 }}>
        <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
          <Text style={estilos.titulo} accessibilityRole="header">Aviso de mantenimiento</Text>
          <AyudaPantalla tema="mantenimiento" />
        </View>
        <Text style={estilos.subtitulo}>Un mensaje en una franja arriba de la pantalla para todos los usuarios de Voyage</Text>
      </View>

      {!datos ? (
        <ActivityIndicator color={colores.bordo} style={{ marginTop: 60 }} />
      ) : (
        <View style={[estilos.columnas, celular && { flexDirection: "column" }]}>
          <View style={[estilos.tarjeta, { flex: 3 }]}>
            {datos.vigente ? (
              <>
                <View style={estilos.filaEntre}>
                  <Text style={estilos.tituloTarjeta}>Aviso publicado</Text>
                  <View style={[estilos.estado, { borderColor: colores.verde }]}>
                    <Text style={[estilos.textoEstado, { color: colores.verde }]}>Publicado</Text>
                  </View>
                </View>
                <Franja mensaje={datos.vigente.mensaje} hasta={datos.vigente.hasta_texto} />
                <Text style={estilos.detalle}>{`Lo publicó ${datos.vigente.creado_por} el ${datos.vigente.creado}. Se deja de mostrar solo cuando llega la fecha.`}</Text>
                {confirmarQuitar ? (
                  <View style={estilos.confirmar}>
                    <Text style={[estilos.detalle, { flex: 1, marginTop: 0 }]}>¿Querés quitarlo ahora? Los usuarios dejan de verlo enseguida.</Text>
                    <Pressable accessibilityRole="button" style={estilos.botonSecundario} onPress={() => setConfirmarQuitar(false)}>
                      <Text style={estilos.textoSecundario}>Cancelar</Text>
                    </Pressable>
                    <Pressable accessibilityRole="button" style={[estilos.boton, enviando && { opacity: 0.6 }]} disabled={enviando} onPress={quitar}>
                      <Text style={estilos.textoBoton}>Sí, quitar</Text>
                    </Pressable>
                  </View>
                ) : (
                  <Pressable accessibilityRole="button" style={[estilos.botonSecundario, { alignSelf: "flex-start", marginTop: 16 }]} onPress={() => setConfirmarQuitar(true)}>
                    <Feather name="eye-off" size={16} color={colores.bordo} />
                    <Text style={estilos.textoSecundario}>Quitar aviso</Text>
                  </Pressable>
                )}
              </>
            ) : (
              <>
                <Text style={estilos.tituloTarjeta}>Nuevo aviso</Text>
                <Text style={estilos.etiqueta}>Mensaje</Text>
                <TextInput
                  accessibilityLabel="Mensaje del aviso"
                  style={estilos.entrada}
                  value={mensaje}
                  onChangeText={setMensaje}
                  maxLength={LARGO}
                  multiline
                  placeholder="Ej.: El sábado de 2 a 4 h Voyage va a estar en mantenimiento"
                  placeholderTextColor={colores.textoClaro}
                />
                <Text style={estilos.contador}>{`${mensaje.length}/${LARGO}`}</Text>
                <Text style={estilos.etiqueta}>Mostrar hasta</Text>
                <CampoFechaHora valor={hasta} minimo={datos.minimo} maximo={datos.maximo} onCambiar={setHasta} />
                <Text style={estilos.detalle}>Entre 10 minutos y 30 días desde ahora. Conviene poner el final del mantenimiento.</Text>
                <Text style={estilos.etiqueta}>Vista previa</Text>
                <Franja mensaje={mensaje.trim()} hasta={textoFecha(hasta)} />
                <Pressable accessibilityRole="button" style={[estilos.boton, { alignSelf: "flex-start", marginTop: 18 }, enviando && { opacity: 0.6 }]} disabled={enviando} onPress={publicar}>
                  {enviando ? <ActivityIndicator size="small" color={colores.sobreBordo} /> : <Feather name="send" size={16} color={colores.sobreBordo} />}
                  <Text style={estilos.textoBoton}>Publicar aviso</Text>
                </Pressable>
              </>
            )}
          </View>

          <View style={[estilos.tarjeta, { flex: 2 }]}>
            <Text style={estilos.tituloTarjeta}>Últimos avisos</Text>
            {datos.historial.length === 0 ? (
              <Text style={estilos.detalle}>Todavía no se publicó ninguno.</Text>
            ) : (
              datos.historial.map((a) => (
                <View key={a.id_aviso} style={estilos.anterior}>
                  <View style={estilos.filaEntre}>
                    <Text style={estilos.fechaAnterior}>{`Hasta el ${a.hasta}`}</Text>
                    <Text style={[estilos.textoEstado, { color: COLOR_ESTADO[a.estado] }]}>{a.estado}</Text>
                  </View>
                  <Text style={estilos.mensajeAnterior}>{a.mensaje}</Text>
                  <Text style={estilos.pie}>
                    {`Publicado por ${a.creado_por} el ${a.creado}${a.quitado_por ? ` · quitado por ${a.quitado_por}` : ""}`}
                  </Text>
                </View>
              ))
            )}
          </View>
        </View>
      )}
    </MarcoAdmin>
  );
}

const estilos = StyleSheet.create({
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave, marginTop: 4 },
  columnas: { flexDirection: "row", gap: 14, alignItems: "flex-start" },
  tarjeta: { alignSelf: "stretch", padding: 20, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  filaEntre: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 10 },
  tituloTarjeta: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.texto, marginBottom: 4 },
  etiqueta: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.textoSuave, marginTop: 16, marginBottom: 6 },
  entrada: { minHeight: 84, padding: 12, borderRadius: 12, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.fondo, fontFamily: fuentes.normal, fontSize: 14, color: colores.texto, textAlignVertical: "top" },
  contador: { alignSelf: "flex-end", fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 4 },
  campo: { flexDirection: "row", alignItems: "center", height: 44, paddingHorizontal: 12, borderRadius: 12, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.fondo, maxWidth: 320 },
  entradaFecha: { flex: 1, marginLeft: 8, fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 8 },
  franja: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 16, paddingVertical: 10, borderRadius: 10, backgroundColor: colores.mostaza, marginTop: 10 },
  textoFranja: { flex: 1, fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.fondo },
  estado: { paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, borderWidth: 1.5 },
  textoEstado: { fontFamily: fuentes.negrita, fontSize: 12 },
  confirmar: { flexDirection: "row", alignItems: "center", flexWrap: "wrap", gap: 10, marginTop: 16, padding: 12, borderRadius: 12, backgroundColor: colores.fondo },
  boton: { flexDirection: "row", alignItems: "center", gap: 8, height: 44, paddingHorizontal: 18, borderRadius: 12, backgroundColor: colores.bordo },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.sobreBordo },
  botonSecundario: { flexDirection: "row", alignItems: "center", gap: 8, height: 44, paddingHorizontal: 16, borderRadius: 12, borderWidth: 1.5, borderColor: colores.bordo },
  textoSecundario: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
  anterior: { paddingVertical: 12, borderTopWidth: 1, borderTopColor: colores.borde, marginTop: 8 },
  fechaAnterior: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto },
  mensajeAnterior: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto, marginTop: 4 },
  pie: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 4 },
});