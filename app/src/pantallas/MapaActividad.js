import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import MarcoAdmin from "../componentes/MarcoAdmin";
import MapaCalor from "../componentes/MapaCalor";
import BotonExcel from "../componentes/BotonExcel";
import AyudaPantalla from "../componentes/AyudaPantalla";

import { excelMapa, mapaAdmin } from "../api";
import { avisar } from "../avisar";
import { colores, fuentes, tono } from "../tema";
import { useMedidas } from "../medidas";

const MOSTAZA = colores.mostaza;
const MAX_BOTONES = 5;
const MAX_RESULTADOS = 6;
const PERIODOS = [
  { clave: "30", texto: "30 días" },
  { clave: "90", texto: "90 días" },
  { clave: "anio", texto: "Año" },
  { clave: "todo", texto: "Todo" },
];
const CAPAS = [
  { clave: "ambas", texto: "Todo" },
  { clave: "actividades", texto: "Visitas planificadas" },
  { clave: "canjes", texto: "Canjes" },
];

function plural(cantidad, uno, varios) {
  return `${cantidad.toLocaleString("es-AR")} ${cantidad === 1 ? uno : varios}`;
}
function normalizar(texto) {
  return texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
}
function paraArchivo(texto) {
  return normalizar(texto).replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "") || "ciudad";
}
function Selector({ opciones, activo, onElegir }) {
  return (
    <View style={estilos.selector}>
      {opciones.map((o) => (
        <Pressable accessibilityRole="button" key={o.clave} style={[estilos.opcion, activo === o.clave && estilos.opcionActiva]} onPress={() => onElegir(o.clave)}>
          <Text style={[estilos.textoOpcion, activo === o.clave && estilos.textoOpcionActiva]}>{o.texto}</Text>
        </Pressable>
      ))}
    </View>
  );
}

function Indicador({ titulo, valor, detalle, icono }) {
  return (
    <View style={estilos.indicador}>
      <View style={estilos.filaEntre}>
        <Text style={estilos.tituloIndicador}>{titulo}</Text>
        <Feather name={icono} size={16} color={colores.textoSuave} />
      </View>
      <Text style={estilos.valor}>{valor}</Text>
      <Text style={estilos.detalle}>{detalle}</Text>
    </View>
  );
}

export default function MapaActividad({ token, nombre, pendientes, onIr, onSesionVencida }) {
  const [filtro, setFiltro] = useState({ periodo: "90", ciudad: null });
  const [capa, setCapa] = useState("ambas");
  const [datos, setDatos] = useState(null);
  const [foco, setFoco] = useState(null);
  const [busqueda, setBusqueda] = useState("");
  const { celular } = useMedidas();

  useEffect(() => {
    setDatos(null);
    setFoco(null);
    mapaAdmin(filtro, token)
      .then(setDatos)
      .catch((e) => {
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else avisar("Mapa de actividad", e.mensaje);
      });
  }, [filtro]);

  const ind = datos?.indicadores;
  const fila = [estilos.fila, celular && { flexDirection: "column" }];
    const elegida = datos?.ciudad?.id_ciudad;
  const botones = datos ? datos.ciudades.slice(0, MAX_BOTONES) : [];
  if (datos?.ciudad && !botones.some((c) => c.id_ciudad === elegida)) {
    botones.push(datos.ciudades.find((c) => c.id_ciudad === elegida));
  }
  const resultados = datos && normalizar(busqueda)
    ? datos.ciudades.filter((c) => normalizar(c.nombre).includes(normalizar(busqueda))).slice(0, MAX_RESULTADOS)
    : [];

  function elegirCiudad(id) {
    setBusqueda("");
    if (id !== elegida) setFiltro({ ...filtro, ciudad: id });
  }
  const maximoZona = datos?.zonas?.length ? Math.max(...datos.zonas.map((z) => z.actividades + z.canjes)) : 1;

  return (
    <MarcoAdmin nombre={nombre} actual="Mapa de actividad" pendientes={pendientes} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
      <View style={[estilos.cabecera, celular && { flexDirection: "column", alignItems: "flex-start", gap: 12 }]}>
        <View style={{ flexShrink: 1 }}>
          <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Mapa de actividad</Text>
            <AyudaPantalla tema="mapa" />
          </View>
          <Text style={estilos.subtitulo}>
            {datos ? (datos.ciudad ? `${datos.ciudad.nombre} · ${datos.texto_periodo}` : datos.texto_periodo) : " "}
          </Text>
        </View>
        <View style={estilos.acciones}>
          <Selector opciones={PERIODOS} activo={filtro.periodo} onElegir={(periodo) => setFiltro({ ...filtro, periodo })} />
          <BotonExcel obtener={() => excelMapa({ periodo: filtro.periodo, ciudad: datos?.ciudad?.id_ciudad }, token)}
            nombre={datos?.ciudad ? `mapa-voyage-${paraArchivo(datos.ciudad.nombre)}.xlsx` : ""}
            deshabilitado={!datos?.ciudad}
            onError={(e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : avisar("Excel", e.mensaje))} />
        </View>
      </View>

      {!datos ? (
        <ActivityIndicator color={colores.bordo} style={{ marginTop: 60 }} />
      ) : !datos.ciudad ? (
        <View style={[estilos.tarjeta, estilos.vacio]}>
          <Feather name="map" size={30} color={colores.textoSuave} />
          <Text style={estilos.tituloTarjeta}>Todavía no hay actividad</Text>
          <Text style={[estilos.detalle, { textAlign: "center" }]}>No hay visitas planificadas ni canjes en este período. Probá con un período más largo.</Text>
        </View>
      ) : (
        <>
          <View style={[estilos.barra, celular && { flexDirection: "column", alignItems: "flex-start" }]}>
            <View style={estilos.ciudades}>
              {botones.length > 1 && botones.map((c) => (
                <Pressable accessibilityRole="button" key={c.id_ciudad} style={[estilos.ciudad, c.id_ciudad === elegida && estilos.ciudadActiva]}
                  onPress={() => elegirCiudad(c.id_ciudad)}>
                  <Feather name="map-pin" size={13} color={c.id_ciudad === elegida ? colores.sobreBordo : colores.textoSuave} />
                  <Text style={[estilos.textoCiudad, c.id_ciudad === elegida && { color: colores.sobreBordo }]}>{c.nombre}</Text>
                </Pressable>
              ))}
              {datos.ciudades.length > MAX_BOTONES && (
                <View style={estilos.buscador}>
                  <View style={estilos.campoBuscar}>
                    <Feather name="search" size={14} color={colores.textoSuave} />
                    <TextInput accessibilityLabel={`Otra ciudad (${datos.ciudades.length})`}
                      style={estilos.entradaBuscar}
                      value={busqueda}
                      onChangeText={(t) => setBusqueda(t.slice(0, 60))}
                      placeholder={`Otra ciudad (${datos.ciudades.length})`}
                      placeholderTextColor={colores.textoClaro}
                    />
                    {!!busqueda && (
                      <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" onPress={() => setBusqueda("")}>
                        <Feather name="x" size={14} color={colores.textoSuave} />
                      </Pressable>
                    )}
                  </View>
                  {!!normalizar(busqueda) && (
                    <View style={estilos.resultados}>
                      {resultados.length ? resultados.map((c) => (
                        <Pressable accessibilityRole="button" key={c.id_ciudad} style={estilos.resultado} onPress={() => elegirCiudad(c.id_ciudad)}>
                          <Text style={estilos.textoCiudad}>{c.nombre}</Text>
                          <Text style={estilos.detalleResultado}>
                            {plural(c.actividades, "visita", "visitas")} · {plural(c.canjes, "canje", "canjes")}
                          </Text>
                        </Pressable>
                      )) : <Text style={[estilos.detalleResultado, { padding: 12 }]}>No hay ciudades con actividad con ese nombre.</Text>}
                    </View>
                  )}
                </View>
              )}
            </View>
            <Selector opciones={CAPAS} activo={capa} onElegir={setCapa} />
          </View>

          <View style={estilos.indicadores}>
            <Indicador titulo="Visitas planificadas" icono="map-pin" valor={ind.actividades.toLocaleString("es-AR")} detalle="Actividades de itinerarios no cancelados" />
            <Indicador titulo="Canjes" icono="tag" valor={ind.canjes.toLocaleString("es-AR")} detalle="Códigos de promociones utilizados" />
            <Indicador titulo="Comercios aliados" icono="shopping-bag" valor={ind.comercios.toLocaleString("es-AR")} detalle={`Aprobados en ${datos.ciudad.nombre}`} />
            <Indicador titulo="Cobertura" icono="target" valor={ind.cobertura === null ? "—" : `${ind.cobertura}%`}
              detalle="De las visitas, en zonas con comercio aliado" />
          </View>

          <View style={fila}>
            <View style={[estilos.tarjeta, { flex: 2 }]}>
              <View style={[estilos.mapa, celular && { height: 360 }]}>
                <MapaCalor centro={datos.ciudad} puntos={datos.puntos} comercios={datos.comercios} oportunidades={datos.oportunidades} capa={capa} foco={foco} />
              </View>
              <View style={estilos.leyenda}>
                <View style={estilos.itemLeyenda}>
                  <Text style={estilos.textoLeyenda}>Menos</Text>
                  <View style={estilos.gradiente}>
                    {[tono("#f0d58c"), MOSTAZA, tono("#9b2c2c"), colores.bordo].map((c) => <View key={c} style={{ flex: 1, backgroundColor: c }} />)}
                  </View>
                  <Text style={estilos.textoLeyenda}>Más actividad</Text>
                </View>
                <View style={estilos.itemLeyenda}>
                  <View style={estilos.cuadradoComercio} />
                  <Text style={estilos.textoLeyenda}>Comercio aliado</Text>
                </View>
                <View style={estilos.itemLeyenda}>
                  <View style={estilos.circuloOportunidad} />
                  <Text style={estilos.textoLeyenda}>Oportunidad</Text>
                </View>
              </View>
            </View>

            <View style={{ flex: 1 }}>
              <View style={estilos.tarjeta}>
                <Text style={estilos.tituloTarjeta}>Zonas más activas</Text>
                <Text style={estilos.detalle}>Tocá una zona para verla en el mapa</Text>
                {datos.zonas.map((z, i) => (
                  <Pressable accessibilityRole="button" key={z.nombre} style={estilos.zona} onPress={() => setFoco({ lat: z.lat, lng: z.lng, n: Date.now() })}>
                    <View style={estilos.filaEntre}>
                      <Text style={estilos.nombreZona} numberOfLines={1}>
                        <Text style={{ color: colores.bordo }}>{i + 1}. </Text>{z.nombre}
                      </Text>
                      <Feather name="crosshair" size={14} color={colores.textoSuave} />
                    </View>
                    <Text style={estilos.detalle}>
                      {plural(z.actividades, "visita", "visitas")} · {plural(z.canjes, "canje", "canjes")} · {z.comercios ? plural(z.comercios, "comercio", "comercios") : "sin comercios"}
                    </Text>
                    <View style={estilos.pista}>
                      <View style={[estilos.relleno, { width: `${((z.actividades + z.canjes) / maximoZona) * 100}%`, backgroundColor: i ? MOSTAZA : colores.bordo }]} />
                    </View>
                  </Pressable>
                ))}
              </View>

              <View style={estilos.tarjeta}>
                <View style={estilos.filaEntre}>
                  <Text style={estilos.tituloTarjeta}>Oportunidades</Text>
                  <View style={estilos.insignia}>
                    <Feather name="trending-up" size={12} color={colores.bordo} />
                    <Text style={estilos.textoInsignia}>Para buscar comercios</Text>
                  </View>
                </View>
                {datos.oportunidades.length ? datos.oportunidades.map((o) => (
                  <Pressable accessibilityRole="button" key={o.nombre} style={estilos.oportunidad} onPress={() => setFoco({ lat: o.lat, lng: o.lng, n: Date.now() })}>
                    <Feather name="alert-circle" size={16} color={MOSTAZA} />
                    <View style={{ flex: 1 }}>
                      <Text style={estilos.nombreZona}>{o.nombre}</Text>
                      <Text style={estilos.detalle}>{o.detalle}</Text>
                    </View>
                    <Feather name="chevron-right" size={16} color={colores.textoSuave} />
                  </Pressable>
                )) : (
                  <Text style={[estilos.detalle, { marginTop: 10 }]}>No hay zonas con muchas visitas y sin comercios aliados. ¡Buena cobertura!</Text>
                )}
              </View>
            </View>
          </View>
          <Text style={estilos.nota}>Las visitas incluyen los viajes próximos ya planificados. Las zonas son cuadrados de unos 500 metros.</Text>
        </>
      )}
    </MarcoAdmin>
  );
}

const estilos = StyleSheet.create({
  cabecera: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 16, gap: 16, flexWrap: "wrap" },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  acciones: { flexDirection: "row", alignItems: "center", gap: 10, flexWrap: "wrap" },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave, marginTop: 4 },
  selector: { flexDirection: "row", flexWrap: "wrap", padding: 4, borderRadius: 14, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  opcion: { paddingHorizontal: 14, height: 36, borderRadius: 10, alignItems: "center", justifyContent: "center" },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcion: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  textoOpcionActiva: { color: colores.sobreBordo },
  barra: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 12, marginBottom: 14, flexWrap: "wrap", zIndex: 10 },
  ciudades: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 8, flexShrink: 1, zIndex: 10 },
  buscador: { width: 220, zIndex: 10 },
  campoBuscar: { flexDirection: "row", alignItems: "center", gap: 6, height: 34, paddingHorizontal: 12, borderRadius: 17, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.fondo },
  entradaBuscar: { flex: 1, minWidth: 0, fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, outlineStyle: "none" },
  resultados: { position: "absolute", top: 40, left: 0, right: 0, borderRadius: 12, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta, overflow: "hidden", shadowColor: "#3c1e14", shadowOpacity: 0.15, shadowRadius: 12, shadowOffset: { width: 0, height: 6 } },
  resultado: { paddingHorizontal: 12, paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: colores.borde },
  detalleResultado: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 2 },
  ciudad: { flexDirection: "row", alignItems: "center", gap: 6, height: 34, paddingHorizontal: 12, borderRadius: 17, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta },
  ciudadActiva: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoCiudad: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto },
  indicadores: { flexDirection: "row", flexWrap: "wrap", gap: 14, marginBottom: 14 },
  indicador: { flexGrow: 1, flexBasis: 200, padding: 18, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  filaEntre: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 10 },
  tituloIndicador: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.textoSuave },
  valor: { fontFamily: fuentes.titulo, fontSize: 30, color: colores.texto, marginTop: 8 },
  detalle: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 4 },
  fila: { flexDirection: "row", gap: 14, alignItems: "flex-start" },
  tarjeta: { padding: 18, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 14 },
  tituloTarjeta: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  vacio: { alignItems: "center", gap: 8, paddingVertical: 48 },
  mapa: { height: 520 },
  leyenda: { flexDirection: "row", flexWrap: "wrap", gap: 18, marginTop: 14 },
  itemLeyenda: { flexDirection: "row", alignItems: "center", gap: 8 },
  textoLeyenda: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.texto },
  gradiente: { flexDirection: "row", width: 90, height: 8, borderRadius: 4, overflow: "hidden" },
  cuadradoComercio: { width: 13, height: 13, borderRadius: 4, backgroundColor: colores.bordo, borderWidth: 2, borderColor: colores.tarjeta },
  circuloOportunidad: { width: 14, height: 14, borderRadius: 7, borderWidth: 2, borderStyle: "dashed", borderColor: MOSTAZA },
  zona: { paddingVertical: 11, borderBottomWidth: 1, borderBottomColor: colores.borde },
  nombreZona: { flex: 1, fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto },
  pista: { height: 6, borderRadius: 3, backgroundColor: colores.segmento, marginTop: 7, overflow: "hidden" },
  relleno: { height: 6, borderRadius: 3 },
  insignia: { flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  textoInsignia: { fontFamily: fuentes.negrita, fontSize: 11.5, color: colores.bordo },
  oportunidad: { flexDirection: "row", alignItems: "center", gap: 10, paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: colores.borde },
  nota: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginBottom: 20 },
});