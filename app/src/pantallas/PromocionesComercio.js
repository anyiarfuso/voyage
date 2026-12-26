import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Switch, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import DetallePromocionComercio from "../componentes/DetallePromocionComercio";
import Etiqueta from "../componentes/Etiqueta";
import Paginador from "../componentes/Paginador";
import MarcoComercio from "../componentes/MarcoComercio";
import { cambiarVisibilidad, promocionesDelComercio } from "../api";
import { avisar, avisarExito } from "../avisar";
import { useMedidas } from "../medidas";
import { colores, fuentes, tono } from "../tema";

const PESTANIAS = [
  { filtro: "Activas", texto: "Activas" },
  { filtro: "Pausadas", texto: "Pausadas por Vyntex" },
  { filtro: "Vencidas", texto: "Vencidas" },
];

function fechaCorta(iso) {
  const [anio, mes, dia] = iso.split("-");
  return `${dia}/${mes}/${anio}`;
}

export default function PromocionesComercio({ token, nombre, onSesionVencida, onIr }) {
  const { celular } = useMedidas();
  const [filtro, setFiltro] = useState("Activas");
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);
  const [cambiando, setCambiando] = useState(null);
  const [detalle, setDetalle] = useState(null);

  useEffect(() => {
    setDatos(null);
    promocionesDelComercio(filtro, pagina, token)
      .then((respuesta) => { setDatos(respuesta); setError(null); })
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e)));
  }, [filtro, pagina]);

  async function alternar(p, visible) {
    setCambiando(p.id_promocion);
    try {
      const respuesta = await cambiarVisibilidad(p.id_promocion, visible, token);
      setDatos((actual) => ({
        ...actual,
        promociones: actual.promociones.map((x) => (x.id_promocion === p.id_promocion ? { ...x, visible: respuesta.visible } : x)),
      }));
      avisarExito(p.titulo_promo, respuesta.mensaje);
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      avisar("Visibilidad", e.mensaje);
    }
    setCambiando(null);
  }

  return (
    <MarcoComercio nombre={nombre} actual="Promociones" onIr={onIr} token={token} onSesionVencida={onSesionVencida}>
      <View style={estilos.encabezado}>
        <View style={{ flex: 1, minWidth: 220 }}>
          <Text style={estilos.titulo} accessibilityRole="header">Promociones</Text>
          {datos && <Text style={estilos.subtitulo}>Lo que ven los viajeros de {datos.nombre_local}</Text>}
        </View>
        <Pressable accessibilityRole="button" style={estilos.botonNueva} onPress={() => onIr("Nueva promoción")}>
          <Feather name="plus" size={18} color={colores.sobreBordo} />
          <Text style={estilos.textoBotonNueva}>Nueva promoción</Text>
        </Pressable>
      </View>

      {error ? (
        <View style={[estilos.error, { maxWidth: 520 }]}>
          <Feather name="alert-triangle" size={18} color={colores.error} />
          <Text style={estilos.textoError}>{error.mensaje}</Text>
        </View>
      ) : (
        <>
          <View style={estilos.pestanias}>
            {PESTANIAS.map((p) => {
              const activa = filtro === p.filtro;
              const cantidad = datos?.cantidades[p.filtro];
              return (
                <Pressable accessibilityRole="button" key={p.filtro} style={[estilos.pestania, activa && estilos.pestaniaActiva]} onPress={() => { setFiltro(p.filtro); setPagina(1); }}>
                  <Text style={[estilos.textoPestania, activa && estilos.textoPestaniaActiva]}>
                    {p.texto}{cantidad !== undefined ? ` (${cantidad})` : ""}
                  </Text>
                </Pressable>
              );
            })}
          </View>

          <View style={estilos.tabla}>
            {!celular && (
              <View style={estilos.filaTitulos}>
                <Text style={[estilos.columna, { flex: 1 }]}>PROMOCIÓN</Text>
                <Text style={[estilos.columna, { width: 110 }]}>BENEFICIO</Text>
                <Text style={[estilos.columna, { width: 190 }]}>VIGENCIA</Text>
                <Text style={[estilos.columna, { width: 100 }]}>CANJES</Text>
                <Text style={[estilos.columna, { width: 90 }]}>{filtro === "Activas" ? "VISIBLE" : "ESTADO"}</Text>
                <View style={{ width: 104 }} />
              </View>
            )}
            {!datos && <ActivityIndicator style={{ margin: 24 }} color={colores.bordo} />}
            {datos && datos.promociones.length === 0 && (
              <Text style={estilos.vacio}>
                {filtro === "Activas" ? "No tenés promociones activas. Creá una con “Nueva promoción”." : `No tenés promociones ${filtro.toLowerCase()}.`}
              </Text>
            )}
            {datos?.promociones.map((p) => {
              const canjes = `${p.cantidad_canjes} de ${p.cantidad_max_canjes ?? "∞"}`;
              const vigencia = `${fechaCorta(p.fecha_inicio)} al ${fechaCorta(p.fecha_fin)}`;
              const control = p.puede_cambiar ? (
                <View style={estilos.visible}>
                  {cambiando === p.id_promocion ? (
                    <ActivityIndicator size="small" color={colores.bordo} />
                  ) : (
                    <Switch
                      value={p.visible}
                      onValueChange={(valor) => alternar(p, valor)}
                      disabled={cambiando !== null}
                      trackColor={{ false: colores.pista, true: colores.bordo }}
                      thumbColor={colores.tarjeta}
                      activeThumbColor={colores.tarjeta}
                    />
                  )}
                </View>
              ) : (
                <Etiqueta texto={p.estado === "Pausada" ? "Pausada" : "Finalizada"} />
              );
              return celular ? (
                <View key={p.id_promocion} style={estilos.tarjetaCelular}>
                  <View style={estilos.filaEntre}>
                    <Text style={estilos.beneficio}>{p.beneficio}</Text>
                    {control}
                  </View>
                  <Text style={estilos.nombre}>{p.titulo_promo}</Text>
                  {p.estado === "Programada" && <Text style={estilos.programada}>Programada</Text>}
                  <Text style={estilos.detalle}>{vigencia} · {canjes} canjes</Text>
                  {p.estado === "Pausada" && <Text style={estilos.pausada}>Pausada por Vyntex</Text>}
                  {p.puede_cambiar && !p.visible && <Text style={estilos.oculta}>Oculta para los viajeros</Text>}
                  <Pressable accessibilityRole="button" style={[estilos.botonDetalle, { alignSelf: "flex-end", marginTop: 8 }]} onPress={() => setDetalle(p.id_promocion)}>
                    <Text style={estilos.textoDetalle}>Ver detalle</Text>
                  </Pressable>
                </View>
              ) : (
                <View key={p.id_promocion} style={estilos.fila}>
                  <View style={{ flex: 1 }}>
                    <Text style={estilos.nombre} numberOfLines={1}>{p.titulo_promo}</Text>
                    <Text style={estilos.detalle} numberOfLines={1}>
                      {p.estado === "Programada" ? "Programada" : p.estado === "Pausada" ? "Pausada por Vyntex" : p.descripcion || " "}
                    </Text>
                  </View>
                  <Text style={[estilos.beneficio, { width: 110 }]}>{p.beneficio}</Text>
                  <Text style={[estilos.celda, { width: 190 }]}>{vigencia}</Text>
                  <Text style={[estilos.celda, { width: 100 }]}>{canjes}</Text>
                  <View style={{ width: 90 }}>{control}</View>
                  <Pressable accessibilityRole="button" style={[estilos.botonDetalle, { width: 104 }]} onPress={() => setDetalle(p.id_promocion)}>
                    <Text style={estilos.textoDetalle}>Ver detalle</Text>
                  </Pressable>
                </View>
              );
            })}

            {datos && (
              <Paginador pagina={datos.pagina} paginas={datos.paginas} total={datos.total} porPagina={datos.por_pagina} onCambiar={setPagina} />
            )}
          </View>

          <View style={estilos.aviso}>
            <Feather name="info" size={16} color={colores.textoSuave} />
            <Text style={estilos.textoAviso}>
              Si ocultás una promoción deja de verse, pero los códigos que ya se emitieron se pueden canjear hasta que vencen.
            </Text>
          </View>
        </>
      )}
      <DetallePromocionComercio
        idPromocion={detalle}
        token={token}
        onCerrar={() => setDetalle(null)}
        onSesionVencida={onSesionVencida}
      />
    </MarcoComercio>
  );
}

const estilos = StyleSheet.create({
  encabezado: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 16, marginBottom: 24 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, marginTop: 4 },
  botonNueva: { flexDirection: "row", alignItems: "center", gap: 8, height: 46, paddingHorizontal: 22, borderRadius: 23, backgroundColor: colores.bordo },
  textoBotonNueva: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  pestanias: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginBottom: 16 },
  pestania: { paddingHorizontal: 16, paddingVertical: 9, borderRadius: 18, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta },
  pestaniaActiva: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoPestania: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto },
  textoPestaniaActiva: { color: colores.sobreBordo },
  tabla: { backgroundColor: colores.tarjeta, borderRadius: 20, borderWidth: 1, borderColor: colores.borde, paddingHorizontal: 16, paddingVertical: 8 },
  filaTitulos: { flexDirection: "row", alignItems: "center", gap: 12, height: 40, borderBottomWidth: 1, borderBottomColor: colores.borde },
  columna: { fontFamily: fuentes.negrita, fontSize: 11, letterSpacing: 0.6, color: colores.textoSuave },
  fila: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 64, borderBottomWidth: 1, borderBottomColor: colores.borde },
  tarjetaCelular: { paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: colores.borde, gap: 3 },
  filaEntre: { flexDirection: "row", alignItems: "center", justifyContent: "space-between" },
  nombre: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 2 },
  beneficio: { fontFamily: fuentes.titulo, fontSize: 17, color: colores.bordo },
  celda: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto },
  visible: { alignItems: "flex-start", justifyContent: "center", minHeight: 30 },
  programada: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.textoSuave },
  pausada: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.error },
  oculta: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.textoSuave },
  botonDetalle: {
    height: 32, paddingHorizontal: 14, borderRadius: 16, borderWidth: 1.5, borderColor: colores.bordo,
    alignItems: "center", justifyContent: "center",
  },
  textoDetalle: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.bordo },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, padding: 16 },
  aviso: { flexDirection: "row", alignItems: "center", gap: 10, marginTop: 16, maxWidth: 720 },
  textoAviso: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  error: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderRadius: 14, backgroundColor: tono("#f5d9cf") },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
});