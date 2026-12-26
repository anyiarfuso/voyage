import { useRef, useState } from "react";
import { Modal, Platform, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";
import Slider from "@react-native-community/slider";
import DateTimePicker, { DateTimePickerAndroid } from "@react-native-community/datetimepicker";

import BuscadorCiudad from "../componentes/BuscadorCiudad";
import HojaInferior from "../componentes/HojaInferior";
import { avisarInfo } from "../avisar";
import { crearViajeGrupal, puedeCrearViajeGrupal } from "../api";
import { colores, fuentes, tono } from "../tema";
import Campanita from "../componentes/Campanita";

const PRESUPUESTOS = ["Bajo", "Medio", "Alto"];


export default function NuevoViaje({ token, onGenerar, errorCasoDeUso, onCerrarError, onPerfil, onGrupoCreado, onMisViajes, onNotificaciones, visible }) {
  const [ciudad, setCiudad] = useState(null);
  const [fechaInicio, setFechaInicio] = useState(null);
  const [fechaFin, setFechaFin] = useState(null);
  const [presupuesto, setPresupuesto] = useState("Medio");
  const [error, setError] = useState(null);
  const [avisoGrupal, setAvisoGrupal] = useState(false);

  const [tipo, setTipo] = useState("Individual");

  async function tocarGrupal() {
    try {
      const { premium } = await puedeCrearViajeGrupal(token);
      if (premium) {
        setTipo("Grupal");
      } else {
        setAvisoGrupal(true);
      }
    } catch (e) {
      setError(e.mensaje);
    }
  }

  if (tipo === "Grupal") {
    return (
      <FormularioGrupal
        token={token}
        onIndividual={() => setTipo("Individual")}
        onPerfil={onPerfil}
        onNotificaciones={onNotificaciones}
        visible={visible}
        onCreado={(grupo) => { setTipo("Individual"); onGrupoCreado(grupo); }}
      />
    );
  }

  function generar() {
    if (!ciudad || !fechaInicio || !fechaFin) {
      setError("Elegí el destino y las dos fechas");
      return;
    }
    setError(null);
    // solicitud-itinerario (diccionario de datos del CUU01, paso 1)
    onGenerar({
      id_ciudad: ciudad.id_ciudad,
      fecha_inicio: aFormatoIso(fechaInicio),
      fecha_fin: aFormatoIso(fechaFin),
      presupuesto_maximo: presupuesto,
    }, ciudad.nombre_ciudad);
  }

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
        {/* encabezado */}
        <View style={estilos.encabezado}>
          <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onMisViajes}>
            <Feather name="chevron-left" size={22} color={colores.texto} />
          </Pressable>
          <Text style={estilos.titulo} accessibilityRole="header">Nuevo viaje</Text>
          {!!token && <Campanita token={token} onAbrir={onNotificaciones} visible={visible} estilo={{ marginLeft: "auto", marginRight: 8 }} />}
          <Pressable accessibilityRole="button" accessibilityLabel="Mi perfil" style={[estilos.botonRedondo, !token && { marginLeft: "auto" }]} onPress={onPerfil}>
            <Feather name="user" size={20} color={colores.texto} />
          </Pressable>
        </View>

        {/* Individual / Grupal */}
        <View style={estilos.segmento}>
          <View style={[estilos.opcionSegmento, estilos.opcionActiva]}>
            <Text style={estilos.textoOpcionActiva}>Individual</Text>
          </View>
          <Pressable accessibilityRole="button" style={estilos.opcionSegmento} onPress={tocarGrupal}>
            <Text style={estilos.textoOpcion}>Grupal</Text>
            <MaterialCommunityIcons name="crown-outline" size={18} color={tono("#b0874a")} style={{ marginLeft: 8 }} />
          </Pressable>
        </View>

        {/* destino */}
        <Text style={estilos.etiqueta}>Destino</Text>
        <BuscadorCiudad ciudad={ciudad} onElegir={setCiudad} />

        {/* fechas */}
        <View style={estilos.fila}>
          <CampoFecha etiqueta="Fecha de inicio" valor={fechaInicio} onCambiar={setFechaInicio} />
          <CampoFecha etiqueta="Fecha de fin" valor={fechaFin} onCambiar={setFechaFin} sugerida={fechaInicio} />
        </View>

        {/* presupuesto máximo: Bajo | Medio | Alto */}
        <View style={[estilos.filaEntre, { marginTop: 22 }]}>
          <Text style={[estilos.etiqueta, { marginTop: 0, marginBottom: 0 }]}>Presupuesto máximo</Text>
          <Text style={estilos.valorPresupuesto}>{presupuesto}</Text>
        </View>
        <Slider accessibilityLabel="Presupuesto"
          style={estilos.deslizador}
          minimumValue={0}
          maximumValue={2}
          step={1}
          value={PRESUPUESTOS.indexOf(presupuesto)}
          onValueChange={(v) => setPresupuesto(PRESUPUESTOS[Math.round(v)])}
          minimumTrackTintColor={colores.bordo}
          maximumTrackTintColor={colores.pista}
          thumbTintColor={colores.bordo}
        />
        <View style={estilos.filaEntre}>
          <Text style={estilos.extremo}>Bajo</Text>
          <Text style={estilos.extremo}>Alto</Text>
        </View>

        {/* nota de la IA */}
        <View style={estilos.nota}>
          <MaterialCommunityIcons name="star-four-points-outline" size={16} color={tono("#b0874a")} />
          <Text style={estilos.textoNota}>La IA ordena las paradas para que camines y gastes menos.</Text>
        </View>

        {error && <Text style={estilos.error}>{error}</Text>}

        {/* 1.b, 1.c, 2.a.2 y los demás: el sistema informa la situación */}
        {errorCasoDeUso && errorCasoDeUso.codigo !== "1.a" && (
          <View style={estilos.tarjetaError}>
            <Feather name="alert-circle" size={18} color={colores.error} />
            <Text style={estilos.textoTarjetaError}>{errorCasoDeUso.mensaje}</Text>
          </View>
        )}
      </ScrollView>

      {/* botón principal */}
      <View style={estilos.pie}>
        <Pressable accessibilityRole="button" style={estilos.botonPrimario} onPress={generar}>
          <MaterialCommunityIcons name="star-four-points-outline" size={18} color={colores.sobreBordo} />
          <Text style={estilos.textoBotonPrimario}>Generar itinerario</Text>
        </Pressable>
      </View>

      {/* 1.a: plan Básico con más de 3 días (RN5) */}
      <HojaInferior visible={!!errorCasoDeUso && errorCasoDeUso.codigo === "1.a"} onCerrar={onCerrarError}>
        <View style={estilos.filaEntre}>
          <Text style={estilos.tituloHoja}>Tu viaje dura {cantidadDeDias(fechaInicio, fechaFin)} días</Text>
          <View style={estilos.corona}>
            <MaterialCommunityIcons name="crown-outline" size={20} color={tono("#8a5a22")} />
          </View>
        </View>
        <Text style={estilos.textoHoja}>
          {errorCasoDeUso && errorCasoDeUso.mensaje}. Con Premium no tenés límite.
        </Text>
        <View style={estilos.beneficios}>
          {["Itinerarios de cualquier duración", "Viajes grupales y exportar a PDF", "Sin publicidad"].map((b) => (
            <View key={b} style={estilos.beneficio}>
              <Feather name="check" size={16} color={tono("#4f7a4a")} />
              <Text style={estilos.textoBeneficio}>{b}</Text>
            </View>
          ))}
        </View>
        {/* las opciones que manda el backend: prueba gratuita o Plan Premium (otros casos de uso) */}
        <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { marginTop: 18 }]} onPress={() => otroCasoDeUso("La prueba gratuita")}>
          <MaterialCommunityIcons name="crown-outline" size={18} color={colores.sobreBordo} />
          <Text style={estilos.textoBotonPrimario}>Probar 7 días gratis</Text>
        </Pressable>
        <Pressable accessibilityRole="button" style={[estilos.botonContorno, { marginTop: 10 }]} onPress={() => otroCasoDeUso("Contratar el Plan Premium")}>
          <Text style={estilos.textoBotonContorno}>Ver planes</Text>
        </Pressable>
        <Pressable accessibilityRole="button" style={{ marginTop: 14, alignItems: "center" }} onPress={onCerrarError}>
          <Text style={estilos.textoEnlace}>Cambiar las fechas</Text>
        </Pressable>
      </HojaInferior>

      {/* el viaje grupal es Premium */}
      <HojaInferior visible={avisoGrupal} onCerrar={() => setAvisoGrupal(false)}>
        <View style={estilos.filaEntre}>
          <Text style={estilos.tituloHoja}>Viajes grupales</Text>
          <View style={estilos.corona}>
            <MaterialCommunityIcons name="crown-outline" size={20} color={tono("#8a5a22")} />
          </View>
        </View>
        <Text style={estilos.textoHoja}>
          Con el plan Básico podés planificar viajes individuales. Los viajes grupales son del Plan Premium.
        </Text>
        <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { marginTop: 24 }]} onPress={() => setAvisoGrupal(false)}>
          <Text style={estilos.textoBotonPrimario}>Entendido</Text>
        </Pressable>
      </HojaInferior>
    </View>
  );
}

function otroCasoDeUso(nombre) {
  avisarInfo(nombre, "Es otro caso de uso y todavía no está programado.");
}

function cantidadDeDias(inicio, fin) {
  if (!inicio || !fin) return "";
  const unDia = 24 * 60 * 60 * 1000;
  return Math.round((fin - inicio) / unDia) + 1;
}

// Campo de fecha que abre el calendario del celular
function CampoFecha({ etiqueta, valor, onCambiar, sugerida }) {
  const [abiertoIos, setAbiertoIos] = useState(false);
  const inicial = valor || sugerida || new Date();

  function abrir() {
    if (Platform.OS === "android") {
      DateTimePickerAndroid.open({
        value: inicial,
        mode: "date",
        onChange: (evento, fecha) => {
          if (evento.type === "set") onCambiar(fecha);   // "set" = tocó Aceptar
        },
      });
    } else {
      setAbiertoIos(true);
    }
  }

  // en la compu (navegador) se usa el calendario del navegador
  if (Platform.OS === "web") {
    return (
      <View style={estilos.columna}>
        <Text style={estilos.etiqueta}>{etiqueta}</Text>
        <View style={estilos.campo}>
          <Feather name="calendar" size={17} color={colores.textoSuave} />
          <input
            type="date"
            aria-label={etiqueta}
            defaultValue={valor ? aFormatoIso(valor) : ""}
            onChange={(e) => {
              const [anio, mes, dia] = e.target.value.split("-").map(Number);
              if (anio >= 1000) onCambiar(new Date(anio, mes - 1, dia));
            }}
            style={{
              flex: 1, marginLeft: 10, border: "none", outline: "none", background: "transparent",
              fontSize: 15, color: colores.texto, fontFamily: "inherit",
            }}
          />
        </View>
      </View>
    );
  }

  return (
    <View style={estilos.columna}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <Pressable accessibilityRole="button" style={estilos.campo} onPress={abrir}>
        <Feather name="calendar" size={17} color={colores.textoSuave} />
        <Text style={[estilos.textoCampo, !valor && estilos.textoVacio]}>
          {valor ? aTextoCorto(valor) : "Elegir"}
        </Text>
      </Pressable>

      {/* en iPhone el calendario se muestra en un panel */}
      {abiertoIos && (
        <Modal transparent animationType="fade" onRequestClose={() => setAbiertoIos(false)}>
          <View style={estilos.centrado}>
            <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={StyleSheet.absoluteFillObject} onPress={() => setAbiertoIos(false)} />
            <View style={estilos.panelCalendario}>
              <DateTimePicker
                value={inicial}
                mode="date"
                display="inline"
                accentColor={colores.bordo}
                themeVariant="light"
                onChange={(evento, fecha) => {
                  if (fecha) onCambiar(fecha);
                  setAbiertoIos(false);
                }}
              />
            </View>
          </View>
        </Modal>
      )}
    </View>
  );
}

// fecha -> "14/11/2026" (lo que se ve en el campo)
function aTextoCorto(fecha) {
  const dd = String(fecha.getDate()).padStart(2, "0");
  const mm = String(fecha.getMonth() + 1).padStart(2, "0");
  return `${dd}/${mm}/${fecha.getFullYear()}`;
}

// fecha -> "2026-11-14" (el formato que espera el backend)
function aFormatoIso(fecha) {
  const dd = String(fecha.getDate()).padStart(2, "0");
  const mm = String(fecha.getMonth() + 1).padStart(2, "0");
  return `${fecha.getFullYear()}-${mm}-${dd}`;
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { paddingHorizontal: 24, paddingTop: 12, paddingBottom: 24 },
  encabezado: { flexDirection: "row", alignItems: "center", marginBottom: 24 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto, marginLeft: 12 },

  segmento: { flexDirection: "row", backgroundColor: colores.segmento, borderRadius: 22, padding: 3 },
  opcionSegmento: { flex: 1, height: 36, borderRadius: 18, flexDirection: "row", alignItems: "center", justifyContent: "center" },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcionActiva: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.sobreBordo },
  textoOpcion: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto },

  etiqueta: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 22, marginBottom: 8 },
  campo: {
    height: 50, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
    flexDirection: "row", alignItems: "center", paddingHorizontal: 14,
  },
  textoCampo: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, marginLeft: 10 },
  textoVacio: { color: colores.textoClaro },

  fila: { flexDirection: "row", gap: 12 },
  columna: { flex: 1 },
  filaEntre: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },

  valorPresupuesto: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.bordo },
  deslizador: { marginHorizontal: -10, height: 36, marginTop: 4 },
  extremo: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoClaro },

  nota: { flexDirection: "row", alignItems: "flex-start", marginTop: 28, gap: 8 },
  textoNota: { flex: 1, fontFamily: fuentes.normal, fontSize: 13.5, lineHeight: 20, color: colores.textoSuave },

  chip: {
    paddingHorizontal: 14, height: 32, borderRadius: 16, borderWidth: 1, borderColor: colores.borde,
    backgroundColor: colores.tarjeta, justifyContent: "center",
  },
  chipActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoChip: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.texto },
  textoChipActivo: { color: colores.sobreBordo },

  error: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.error, marginTop: 16 },

  pie: { paddingHorizontal: 24, paddingBottom: 28, paddingTop: 8 },
  botonPrimario: {
    height: 52, borderRadius: 26, backgroundColor: colores.bordo,
    flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8,
  },
  textoBotonPrimario: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },

  tituloHoja: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto, marginBottom: 12 },
  textoHoja: { fontFamily: fuentes.normal, fontSize: 15, lineHeight: 22, color: colores.textoSuave },
  corona: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: tono("#ecd9b3"),
    alignItems: "center", justifyContent: "center", marginBottom: 12,
  },

  tarjetaError: {
    flexDirection: "row", alignItems: "center", gap: 10, marginTop: 18, padding: 14, borderRadius: 14,
    backgroundColor: tono("#f3dcd5"), borderWidth: 1, borderColor: tono("#e0b3a8"),
  },
  textoTarjetaError: { flex: 1, fontFamily: fuentes.negrita, fontSize: 14, color: colores.error },
  beneficios: {
    marginTop: 16, padding: 14, gap: 10, borderRadius: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  beneficio: { flexDirection: "row", alignItems: "center", gap: 10 },
  textoBeneficio: { fontFamily: fuentes.normal, fontSize: 14.5, color: colores.texto },
  botonContorno: {
    height: 52, borderRadius: 26, borderWidth: 1.5, borderColor: colores.bordo,
    alignItems: "center", justifyContent: "center",
  },
  textoBotonContorno: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.bordo },
  textoEnlace: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.textoSuave },

  centrado: { flex: 1, justifyContent: "center", padding: 24, backgroundColor: "rgba(42,19,20,0.45)" },
  panelCalendario: { backgroundColor: colores.tarjeta, borderRadius: 20, padding: 8 },
});


const PRESUPUESTO_MINIMO = 50000;
const PRESUPUESTO_MAXIMO = 2000000;
const PASO_PRESUPUESTO = 50000;

function aPesos(monto) {
  return `$ ${Math.round(monto).toLocaleString("es-AR")}`;
}

function FormularioGrupal({ token, onIndividual, onPerfil, onNotificaciones, onCreado, visible }) {
  const [nombre, setNombre] = useState("");
  const [descripcion, setDescripcion] = useState("");
  const [ciudad, setCiudad] = useState(null);
  const [fechaInicio, setFechaInicio] = useState(null);
  const [fechaFin, setFechaFin] = useState(null);
  const [presupuesto, setPresupuesto] = useState(250000);
  const [error, setError] = useState(null);
  const [creando, setCreando] = useState(false);
  const desplazable = useRef(null);

  async function crear() {
    setError(null);
    setCreando(true);
    try {
      const grupo = await crearViajeGrupal({
        nombre_grupo: nombre,
        descripcion,
        id_ciudad: ciudad ? ciudad.id_ciudad : null,
        fecha_inicio: fechaInicio ? aFormatoIso(fechaInicio) : null,
        fecha_fin: fechaFin ? aFormatoIso(fechaFin) : null,
        presupuesto_medio: presupuesto,
      }, token);
      onCreado(grupo);
      return;
    } catch (e) {
      setError(e);
      setTimeout(() => desplazable.current?.scrollToEnd({ animated: true }), 100);
    }
    setCreando(false);
  }

  return (
    <View style={estilos.pantalla}>
      <ScrollView ref={desplazable} contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
        <View style={estilos.encabezado}>
          <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onIndividual}>
            <Feather name="chevron-left" size={22} color={colores.texto} />
          </Pressable>
          <Text style={estilos.titulo} accessibilityRole="header">Nuevo viaje</Text>
          {!!token && <Campanita token={token} onAbrir={onNotificaciones} visible={visible} estilo={{ marginLeft: "auto", marginRight: 8 }} />}
          <Pressable accessibilityRole="button" accessibilityLabel="Mi perfil" style={[estilos.botonRedondo, !token && { marginLeft: "auto" }]} onPress={onPerfil}>
            <Feather name="user" size={20} color={colores.texto} />
          </Pressable>
        </View>

        <View style={estilos.segmento}>
          <Pressable accessibilityRole="button" style={estilos.opcionSegmento} onPress={onIndividual}>
            <Text style={estilos.textoOpcion}>Individual</Text>
          </Pressable>
          <View style={[estilos.opcionSegmento, estilos.opcionActiva]}>
            <Text style={estilos.textoOpcionActiva}>Grupal</Text>
            <MaterialCommunityIcons name="crown-outline" size={18} color={colores.sobreBordo} style={{ marginLeft: 8 }} />
          </View>
        </View>

        <Text style={estilos.etiqueta}>Nombre del viaje</Text>
        <View style={estilos.campo}>
          <Feather name="users" size={17} color={colores.textoSuave} />
          <TextInput accessibilityLabel="Nombre del viaje"
            style={estilosGrupal.entrada}
            value={nombre}
            onChangeText={setNombre}
            placeholder="Mendoza con amigas"
            placeholderTextColor={colores.textoClaro}
            maxLength={100}
          />
        </View>

        <Text style={estilos.etiqueta}>Descripción (opcional)</Text>
        <View style={estilos.campo}>
          <TextInput accessibilityLabel="Descripción (opcional)"
            style={[estilosGrupal.entrada, { marginLeft: 0 }]}
            value={descripcion}
            onChangeText={setDescripcion}
            placeholder="Vendimia 2027"
            placeholderTextColor={colores.textoClaro}
            maxLength={500}
          />
        </View>

        <Text style={estilos.etiqueta}>Destino</Text>
        <BuscadorCiudad ciudad={ciudad} onElegir={setCiudad} />

        <View style={estilos.fila}>
          <CampoFecha etiqueta="Fecha de inicio" valor={fechaInicio} onCambiar={setFechaInicio} />
          <CampoFecha etiqueta="Fecha de fin" valor={fechaFin} onCambiar={setFechaFin} sugerida={fechaInicio} />
        </View>

        <View style={[estilos.filaEntre, { marginTop: 22 }]}>
          <Text style={[estilos.etiqueta, { marginTop: 0, marginBottom: 0 }]}>Presupuesto por persona</Text>
          <Text style={estilos.valorPresupuesto}>{aPesos(presupuesto)}</Text>
        </View>
        <Slider accessibilityLabel="Presupuesto"
          style={estilos.deslizador}
          minimumValue={PRESUPUESTO_MINIMO}
          maximumValue={PRESUPUESTO_MAXIMO}
          step={PASO_PRESUPUESTO}
          value={presupuesto}
          onValueChange={setPresupuesto}
          minimumTrackTintColor={colores.bordo}
          maximumTrackTintColor={colores.pista}
          thumbTintColor={colores.bordo}
        />

        <View style={estilosGrupal.aviso}>
          <Feather name="key" size={18} color={colores.bordo} />
          <Text style={estilosGrupal.textoAviso}>
            Te damos un código para invitar a tu grupo, sin límite de personas. Vale hasta que termine el viaje.
          </Text>
        </View>

        {error && (
          <View style={estilos.tarjetaError}>
            <Feather name="alert-circle" size={18} color={colores.error} />
            <View style={{ flex: 1 }}>
              <Text style={estilos.textoTarjetaError}>{error.mensaje}</Text>
              {Array.isArray(error.opciones) && error.opciones.length > 0 && (
                <Text style={estilosGrupal.faltan}>Falta: {error.opciones.join(", ")}</Text>
              )}
            </View>
          </View>
        )}
      </ScrollView>

      <View style={estilos.pie}>
        <Pressable accessibilityRole="button" style={[estilos.botonPrimario, creando && { opacity: 0.7 }]} onPress={crear} disabled={creando}>
          <Feather name="users" size={18} color={colores.sobreBordo} />
          <Text style={estilos.textoBotonPrimario}>Crear viaje grupal</Text>
        </Pressable>
        <View style={estilosGrupal.premium}>
          <MaterialCommunityIcons name="crown-outline" size={14} color={tono("#b0874a")} />
          <Text style={estilosGrupal.textoPremium}>Función Premium</Text>
        </View>
      </View>
    </View>
  );
}

const estilosGrupal = StyleSheet.create({
  entrada: { flex: 1, minWidth: 0, marginLeft: 10, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  aviso: {
    flexDirection: "row", gap: 12, marginTop: 22, padding: 16, borderRadius: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  textoAviso: { flex: 1, fontFamily: fuentes.normal, fontSize: 13.5, lineHeight: 20, color: colores.textoSuave },
  faltan: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginTop: 4 },
  premium: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, marginTop: 10 },
  textoPremium: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave },
});