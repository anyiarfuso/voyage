import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import MarcoAdmin from "../componentes/MarcoAdmin";
import Etiqueta from "../componentes/Etiqueta";
import { listarSolicitudesAlta } from "../api";
import { avisarInfo } from "../avisar";
import { haceCuanto, periodoPlan, precioPlan } from "../formatoAdmin";
import { colores, fuentes } from "../tema";
import { useMedidas } from "../medidas";

const FILTROS = [
  { titulo: "Pendientes", estado: "Pendiente de revisión" },
  { titulo: "Aprobadas", estado: "Aprobada" },
  { titulo: "Rechazadas", estado: "Rechazada" },
];

const ESTADO_CORTO = { "Pendiente de revisión": "Pendiente", "Aprobada": "Aprobada", "Rechazada": "Rechazada" };

export default function SolicitudesAlta({ token, nombre, onPendientes, onRevisar, onSesionVencida, onIr }) {
  const [estado, setEstado] = useState("Pendiente de revisión");
  const [texto, setTexto] = useState("");
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let vigente = true;
    const espera = setTimeout(() => {
      listarSolicitudesAlta(estado, texto.trim(), token)
        .then((respuesta) => {
          if (!vigente) return;
          setError(null);
          setDatos(respuesta);
          onPendientes(respuesta.pendientes);
        })
        .catch((e) => {
          if (!vigente) return;
          if (e.codigo === "sesion") onSesionVencida(e.mensaje);
          else setError(e);
        });
    }, texto ? 300 : 0);
    return () => {
      vigente = false;
      clearTimeout(espera);
    };
  }, [estado, texto]);

  const { ancho, celular } = useMedidas();
  const sinDetalle = ancho < 1100;

  return (
    <MarcoAdmin nombre={nombre} actual="Solicitudes" pendientes={datos?.pendientes || 0} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
      <Text style={estilos.titulo} accessibilityRole="header">Solicitudes</Text>
      <Text style={estilos.subtitulo}>Altas de comercios aliados y locales que no figuran en el mapa</Text>

      <View style={estilos.pestanas}>
        <View style={[estilos.pestana, estilos.pestanaActiva]}>
          <Text style={[estilos.textoPestana, estilos.textoPestanaActiva]}>
            Altas comerciales{datos ? ` (${datos.pendientes})` : ""}
          </Text>
        </View>
        <Pressable accessibilityRole="button"
          style={estilos.pestana}
          onPress={() => avisarInfo("Locales para el mapa", "Gestionar las solicitudes de locales es otro caso de uso (CUU24) y todavía no está programado.")}
        >
          <Text style={estilos.textoPestana}>Locales para el mapa</Text>
        </Pressable>
      </View>

      <View style={estilos.filaFiltros}>
        <View style={estilos.chips}>
          {FILTROS.map((filtro) => {
            const activo = filtro.estado === estado;
            return (
              <Pressable accessibilityRole="button" key={filtro.estado} style={[estilos.chip, activo && estilos.chipActivo]} onPress={() => setEstado(filtro.estado)}>
                <Text style={[estilos.textoChip, activo && estilos.textoChipActivo]}>{filtro.titulo}</Text>
              </Pressable>
            );
          })}
        </View>
        <View style={estilos.buscador}>
          <Feather name="search" size={16} color={colores.textoSuave} />
          <TextInput accessibilityLabel="Buscar por razón social o CUIT"
            style={estilos.entrada}
            value={texto}
            onChangeText={setTexto}
            placeholder="Buscar por razón social o CUIT"
            placeholderTextColor={colores.textoClaro}
            maxLength={100}
            autoCorrect={false}
          />
        </View>
      </View>

      <View style={estilos.tabla}>
        <View style={estilos.encabezado}>
          <Text style={[estilos.columna, estilos.colComercio]}>COMERCIO</Text>
          {!sinDetalle && <Text style={[estilos.columna, estilos.colCategoria]}>CATEGORÍA</Text>}
          {!celular && <Text style={[estilos.columna, estilos.colPlan]}>PLAN</Text>}
          {!celular && <Text style={[estilos.columna, estilos.colPago]}>PAGO</Text>}
          {!sinDetalle && <Text style={[estilos.columna, estilos.colRecibida]}>RECIBIDA</Text>}
          <Text style={[estilos.columna, estilos.colEstado]}>ESTADO</Text>
          <View style={estilos.colAccion} />
        </View>

        {!datos && !error && <ActivityIndicator style={{ margin: 32 }} color={colores.bordo} />}

        {error && (
          <View style={estilos.vacio}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={[estilos.textoVacio, { color: colores.error }]}>{error.mensaje}</Text>
          </View>
        )}

        {datos && datos.solicitudes.length === 0 && (
          <View style={estilos.vacio}>
            <Feather name="inbox" size={18} color={colores.textoSuave} />
            <Text style={estilos.textoVacio}>{datos.mensaje}</Text>
          </View>
        )}

        {datos && datos.solicitudes.map((s) => (
          <Pressable accessibilityRole="button" key={s.cuit} style={estilos.fila} onPress={() => onRevisar(s.cuit)}>
            <View style={[estilos.colComercio, estilos.celdaComercio]}>
              <View style={estilos.iconoComercio}>
                <Feather name="shopping-bag" size={16} color={colores.bordo} />
              </View>
              <View>
                <Text style={estilos.nombre}>{s.nombre_local}</Text>
                <Text style={estilos.cuit}>CUIT {s.cuit}</Text>
              </View>
            </View>
            {!sinDetalle && <Text style={[estilos.celda, estilos.colCategoria]}>{s.nombre_categoria_com}</Text>}
            {!celular && <Text style={[estilos.celda, estilos.colPlan]}>{periodoPlan(s.duracion)} · {precioPlan(s.precio)}</Text>}
            {!celular && <View style={estilos.colPago}><Etiqueta texto={s.estado_pago} /></View>}
            {!sinDetalle && <Text style={[estilos.celda, estilos.colRecibida]}>{haceCuanto(s.fecha_aceptacion_contrato)}</Text>}
            <View style={estilos.colEstado}><Etiqueta texto={ESTADO_CORTO[s.estado_solicitud]} estado={s.estado_solicitud} /></View>
            <View style={estilos.colAccion}>
              <Text style={estilos.revisar}>{s.estado_solicitud === "Pendiente de revisión" ? "Revisar" : "Ver"}</Text>
            </View>
          </Pressable>
        ))}
      </View>

      <View style={estilos.nota}>
        <Feather name="info" size={16} color={colores.textoSuave} />
        <Text style={estilos.textoNota}>
          Solo llegan acá las altas con el pago aprobado. Si rechazás una, Mercado Pago reintegra el importe.
        </Text>
      </View>
    </MarcoAdmin>
  );
}

const estilos = StyleSheet.create({
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave, marginTop: 4, marginBottom: 24 },
  pestanas: { flexDirection: "row", flexWrap: "wrap", columnGap: 32, borderBottomWidth: 1, borderBottomColor: colores.borde, marginBottom: 22 },
  pestana: { paddingBottom: 10 },
  pestanaActiva: { borderBottomWidth: 2, borderBottomColor: colores.bordo, marginBottom: -1 },
  textoPestana: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave },
  textoPestanaActiva: { fontFamily: fuentes.negrita, color: colores.texto },
  filaFiltros: { flexDirection: "row", flexWrap: "wrap", gap: 12, alignItems: "center", justifyContent: "space-between", marginBottom: 18 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  chip: { paddingHorizontal: 16, height: 34, borderRadius: 17, borderWidth: 1, borderColor: colores.borde, justifyContent: "center", backgroundColor: colores.tarjeta },
  chipActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoChip: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  textoChipActivo: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  buscador: {
    width: 300, maxWidth: "100%", height: 40, flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 14,
    borderRadius: 20, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta,
  },
  entrada: { flex: 1, minWidth: 0, fontFamily: fuentes.normal, fontSize: 14, color: colores.texto, outlineStyle: "none" },
  tabla: { backgroundColor: colores.tarjeta, borderRadius: 20, borderWidth: 1, borderColor: colores.borde, paddingHorizontal: 16, paddingVertical: 8 },
  encabezado: { flexDirection: "row", alignItems: "center", height: 40, borderBottomWidth: 1, borderBottomColor: colores.borde },
  columna: { fontFamily: fuentes.negrita, fontSize: 11, letterSpacing: 0.6, color: colores.textoSuave },
  fila: { flexDirection: "row", alignItems: "center", minHeight: 68, borderBottomWidth: 1, borderBottomColor: colores.segmento },
  colComercio: { flex: 2.6 },
  colCategoria: { flex: 1.5 },
  colPlan: { flex: 1.5 },
  colPago: { flex: 1.3 },
  colRecibida: { flex: 1.1 },
  colEstado: { flex: 1.2 },
  colAccion: { width: 70, alignItems: "flex-end" },
  celdaComercio: { flexDirection: "row", alignItems: "center", gap: 12 },
  iconoComercio: { width: 36, height: 36, borderRadius: 18, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  nombre: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  cuit: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 2 },
  celda: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  revisar: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo, textDecorationLine: "underline" },
  vacio: { flexDirection: "row", alignItems: "center", gap: 10, paddingVertical: 28, justifyContent: "center" },
  textoVacio: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave },
  nota: { flexDirection: "row", alignItems: "center", gap: 10, marginTop: 18, marginLeft: 4 },
  textoNota: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
});