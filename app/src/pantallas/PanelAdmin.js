import { createElement, useEffect, useState } from "react";
import { ActivityIndicator, Platform, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import MarcoAdmin from "../componentes/MarcoAdmin";
import PerfilesViajeros from "../componentes/PerfilesViajeros";
import RiesgoSuscriptores from "../componentes/RiesgoSuscriptores";
import BotonExcel from "../componentes/BotonExcel";
import DetalleAnomalia from "../componentes/DetalleAnomalia";
import AyudaPantalla from "../componentes/AyudaPantalla";

import {excelAdmin, informeAdmin, panelAdmin } from "../api";
import { avisar, avisarExito, avisarInfo } from "../avisar";
import { colores, fuentes, tono } from "../tema";
import { useMedidas } from "../medidas";

const PERIODOS = [
  { clave: "hoy", texto: "Hoy" },
  { clave: "semana", texto: "Semana" },
  { clave: "mes", texto: "Mes" },
  { clave: "rango", texto: "Personalizado" },
];
const MOSTAZA = colores.mostaza;
const SERIES = [
  { clave: "suscripciones", texto: "Suscripciones", color: colores.bordo },
  { clave: "comercios", texto: "Comercios", color: MOSTAZA },
  { clave: "publicidad", texto: "Publicidad", color: tono("#9c8f7a") },
];
const ICONOS = { "Usuarios activos": "users", "Suscriptores Premium": "award", "Comercios activos": "shopping-bag", Canjes: "tag" };
const ALTO_GRAFICO = 150;

function dinero(valor) {
  return `US$ ${Math.round(valor).toLocaleString("es-AR")}`;
}

function iso(fecha) {
  const local = new Date(fecha.getTime() - fecha.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

function haceDias(dias) {
  const fecha = new Date();
  fecha.setDate(fecha.getDate() - dias);
  return iso(fecha);
}

function CampoFecha({ etiqueta, valor, maximo, onCambiar }) {
  return (
    <View style={estilos.campoFecha}>
      <Text style={estilos.etiquetaCampo}>{etiqueta}</Text>
      <View style={estilos.campo}>
        <Feather name="calendar" size={15} color={colores.textoSuave} />
        {Platform.OS === "web"
          ? createElement("input", {
            type: "date",
            "aria-label": etiqueta,
            value: valor,
            max: maximo,
            onChange: (e) => onCambiar(e.target.value),
            style: { flex: 1, marginLeft: 8, border: "none", outline: "none", background: "transparent", fontSize: 14, color: colores.texto, fontFamily: "inherit" },
          })
          : <TextInput accessibilityLabel="AAAA-MM-DD" style={estilos.entrada} value={valor} onChangeText={onCambiar} placeholder="AAAA-MM-DD" />}
      </View>
    </View>
  );
}

function Tarjeta({ titulo, bajada, estilo, children, accion }) {
  return (
    <View style={[estilos.tarjeta, estilo]}>
      <View style={estilos.filaEntre}>
        <Text style={estilos.tituloTarjeta}>{titulo}</Text>
        {accion}
      </View>
      {!!bajada && <Text style={estilos.detalle}>{bajada}</Text>}
      {children}
    </View>
  );
}

function Variacion({ valor, contra }) {
  if (valor === null || valor === undefined) {
    return <Text style={estilos.detalle}>Sin datos de {contra} para comparar</Text>;
  }
  const sube = valor >= 0;
  return (
    <View style={[estilos.pastilla, { backgroundColor: sube ? tono("#3f6b3a") : tono("#9b2c2c") }]}>
      <Feather name={sube ? "trending-up" : "trending-down"} size={12} color={tono("#fff")} />
      <Text style={estilos.textoPastilla}>{valor > 0 ? "+" : ""}{valor}% vs. {contra}</Text>
    </View>
  );
}

function Ranking({ filas, unidad, vacio }) {
  if (!filas.length) return <Text style={[estilos.detalle, { marginTop: 14 }]}>{vacio}</Text>;
  const maximo = Math.max(...filas.map((f) => f.cantidad));
  return filas.map((f, i) => (
    <View key={f.nombre} style={estilos.filaRanking}>
      <View style={estilos.filaEntre}>
        <Text style={estilos.nombreRanking} numberOfLines={1}>
          <Text style={{ color: colores.bordo }}>{i + 1}. </Text>{f.nombre}
        </Text>
        <Text style={estilos.cantidadRanking}>{f.cantidad} {f.cantidad === 1 ? unidad : `${unidad}s`}</Text>
      </View>
      <View style={estilos.pistaRanking}>
        <View style={[estilos.barraRanking, { width: `${(f.cantidad / maximo) * 100}%`, backgroundColor: i ? MOSTAZA : colores.bordo }]} />
      </View>
    </View>
  ));
}

export default function PanelAdmin({ token, nombre, pendientes, onIr, onSesionVencida }) {
  const [filtro, setFiltro] = useState({ periodo: "mes" });
  const [desde, setDesde] = useState(haceDias(29));
  const [hasta, setHasta] = useState(haceDias(0));
  const [datos, setDatos] = useState(null);
  const [anomalia, setAnomalia] = useState(null);
  const [descargando, setDescargando] = useState(false);
  const { celular } = useMedidas();
  const [personalizado, setPersonalizado] = useState(false);

  function fallo(e, titulo) {
    if (e.codigo === "sesion") onSesionVencida(e.mensaje);
    else avisar(titulo, e.mensaje);
  }

  useEffect(() => {
    setDatos(null);
    panelAdmin(filtro, token)
      .then(setDatos)
      .catch((e) => fallo(e, "Panel"));
  }, [filtro]);

  function elegir(clave) {
    if (clave === "rango") {
      setPersonalizado(true);
      return;
    }
    setPersonalizado(false);
    setFiltro({ periodo: clave });
  }

  function aplicarRango() {
    if (!desde || !hasta) {
      avisar("Rango de fechas", "Completá las dos fechas.");
      return;
    }
    if (desde > hasta) {
      avisar("Rango de fechas", "La fecha desde tiene que ser anterior o igual a la fecha hasta.");
      return;
    }
    setFiltro({ periodo: "rango", desde, hasta });
  }

  async function descargar() {
    if (Platform.OS !== "web") {
      avisarInfo("Informe", "Por ahora el informe se descarga desde la versión web.");
      return;
    }
    setDescargando(true);
    try {
      const blob = await informeAdmin(filtro, token);
      const nombreArchivo = `informe-voyage-${datos.desde}_a_${datos.hasta}.pdf`;
      const url = URL.createObjectURL(blob);
      const enlace = document.createElement("a");
      enlace.href = url;
      enlace.download = nombreArchivo;
      document.body.appendChild(enlace);
      enlace.click();
      enlace.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      avisarExito("Informe descargado", nombreArchivo);
    } catch (e) {
      fallo(e, "Informe");
    } finally {
      setDescargando(false);
    }
  }

  function revisar(fila) {
    if (fila.tipo === "altas") onIr("Solicitudes");
    else if (fila.tipo === "anomalia" && fila.anomalia) setAnomalia(fila);
    else if (fila.tipo === "locales") avisarInfo("Locales para el mapa", "Gestionar solicitudes de locales es el CU24 y todavía no está programado.");
    else avisarInfo("Promoción reportada", "Moderar una promoción reportada es el CU25 y todavía no está programado.");
  }

  const activo = personalizado ? "rango" : filtro.periodo;
  const proy = datos?.proyeccion;
  const columnas = datos ? [...datos.ingresos] : [];
  if (proy && !columnas.some((m) => m.clave === proy.clave)) {
    columnas.push({ mes: proy.mes, clave: proy.clave, suscripciones: 0, comercios: 0, publicidad: 0 });
  }
  const totalDe = (m) => m.suscripciones + m.comercios + m.publicidad;
  const maximo = Math.max(1, ...columnas.map(totalDe), proy ? proy.valor : 0);
  const fila = [estilos.fila, celular && { flexDirection: "column" }];

  return (
    <MarcoAdmin nombre={nombre} actual="Panel" pendientes={pendientes} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
      <View style={[estilos.cabecera, celular && { flexDirection: "column", alignItems: "flex-start", gap: 12 }]}>
        <View style={{ flexShrink: 1 }}>
          <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Panel general</Text>
            <AyudaPantalla tema="panel" />
          </View>
          <Text style={estilos.subtitulo}>{datos ? datos.texto_periodo : " "}</Text>
        </View>
        <View style={estilos.acciones}>
          <View style={estilos.selector}>
            {PERIODOS.map((p) => (
              <Pressable accessibilityRole="button" key={p.clave} style={[estilos.opcion, activo === p.clave && estilos.opcionActiva]} onPress={() => elegir(p.clave)}>
                <Text style={[estilos.textoOpcion, activo === p.clave && estilos.textoOpcionActiva]}>{p.texto}</Text>
              </Pressable>
            ))}
          </View>
          <Pressable accessibilityRole="button" style={[estilos.botonInforme, (!datos || descargando) && { opacity: 0.6 }]} disabled={!datos || descargando} onPress={descargar}>
            {descargando ? <ActivityIndicator size="small" color={colores.sobreBordo} /> : <Feather name="download" size={16} color={colores.sobreBordo} />}
            <Text style={estilos.textoBotonInforme}>Descargar informe</Text>
          </Pressable>
          <BotonExcel obtener={() => excelAdmin(filtro, token)} nombre={datos ? `panel-voyage-${datos.desde}_a_${datos.hasta}.xlsx` : ""}
            deshabilitado={!datos} onError={(e) => fallo(e, "Excel")} />
        </View>
      </View>

      {personalizado && (
        <View style={[estilos.barraRango, celular && { flexDirection: "column", alignItems: "stretch" }]}>
          <CampoFecha etiqueta="Desde" valor={desde} maximo={hasta || haceDias(0)} onCambiar={setDesde} />
          <CampoFecha etiqueta="Hasta" valor={hasta} maximo={haceDias(0)} onCambiar={setHasta} />
          <Pressable accessibilityRole="button" style={estilos.botonAplicar} onPress={aplicarRango}>
            <Feather name="check" size={16} color={colores.sobreBordo} />
            <Text style={estilos.textoBotonInforme}>Aplicar</Text>
          </Pressable>
          <Text style={[estilos.detalle, { flexBasis: 160, flexGrow: 1 }]}>Hasta un año. El gráfico muestra los meses del rango.</Text>
        </View>
      )}

      {!datos ? (
        <ActivityIndicator color={colores.bordo} style={{ marginTop: 60 }} />
      ) : (
        <>
          <View style={estilos.indicadores}>
            {datos.indicadores.map((i) => (
              <View key={i.titulo} style={estilos.indicador}>
                <View style={estilos.filaEntre}>
                  <Text style={estilos.tituloIndicador}>{i.titulo}</Text>
                  <Feather name={ICONOS[i.titulo] || "activity"} size={16} color={colores.textoSuave} />
                </View>
                <Text style={estilos.valor}>{i.valor.toLocaleString("es-AR")}</Text>
                <Text style={estilos.detalle}>{i.detalle}</Text>
              </View>
            ))}
          </View>

          <View style={fila}>
            <Tarjeta titulo="Ingresos por mes" estilo={{ flex: 2 }}
              bajada={`${dinero(datos.total_mes)} en ${datos.ingresos[datos.ingresos.length - 1].mes.toLowerCase()}`}>
              <View style={estilos.grafico}>
                {columnas.map((m) => {
                  const esProyeccion = proy && m.clave === proy.clave;
                  const total = totalDe(m);
                  return (
                    <View key={m.clave} style={estilos.columna}>
                      <Text style={[estilos.valorBarra, esProyeccion && { color: colores.bordo }]} numberOfLines={1}>
                        {esProyeccion ? `${dinero(proy.valor)} proy.` : total > 0 ? dinero(total) : ""}
                      </Text>
                      <View style={[estilos.contenedorBarra, { height: esProyeccion ? Math.max((proy.valor / maximo) * ALTO_GRAFICO, (total / maximo) * ALTO_GRAFICO) : (total / maximo) * ALTO_GRAFICO }]}>
                        {esProyeccion && <View style={[estilos.marcoProyeccion, { height: (proy.valor / maximo) * ALTO_GRAFICO }]} />}
                        <View style={estilos.barra}>
                          {SERIES.map((s) => m[s.clave] > 0 && (
                            <View key={s.clave} style={{ height: (m[s.clave] / maximo) * ALTO_GRAFICO, backgroundColor: s.color }} />
                          ))}
                        </View>
                      </View>
                      {total === 0 && !esProyeccion && <View style={estilos.barraVacia} />}
                      <Text style={estilos.mes}>{m.mes}</Text>
                    </View>
                  );
                })}
              </View>
              <View style={estilos.leyenda}>
                {SERIES.map((s) => (
                  <View key={s.clave} style={estilos.itemLeyenda}>
                    <View style={[estilos.punto, { backgroundColor: s.color }]} />
                    <Text style={estilos.textoLeyenda}>{s.texto}</Text>
                  </View>
                ))}
                {!!proy && (
                  <View style={estilos.itemLeyenda}>
                    <View style={estilos.puntoProyeccion} />
                    <Text style={estilos.textoLeyenda}>Proyección</Text>
                  </View>
                )}
              </View>
            </Tarjeta>

            <Tarjeta titulo="Para revisar" estilo={{ flex: 1 }}>
              {datos.para_revisar.map((f, i) => (
                <Pressable accessibilityRole="button" key={`${f.tipo}-${i}`} style={estilos.revisar} onPress={() => revisar(f)}>
                  <View style={{ flex: 1 }}>
                    <View style={estilos.filaAlerta}>
                      {f.tipo === "anomalia" && <Feather name="alert-triangle" size={14} color={MOSTAZA} />}
                      <Text style={estilos.tituloRevisar}>{f.titulo}</Text>
                    </View>
                    <Text style={estilos.detalle} numberOfLines={f.tipo === "anomalia" ? 2 : 1}>{f.detalle}</Text>
                  </View>
                  <View style={[estilos.cantidad, !f.cantidad && estilos.cantidadCero, f.tipo === "anomalia" && { backgroundColor: MOSTAZA }]}>
                    <Text style={[estilos.textoCantidad, !f.cantidad && { color: colores.textoSuave }, f.tipo === "anomalia" && { color: tono("#ffffff") }]}>{f.cantidad}</Text>
                  </View>
                  <Feather name="chevron-right" size={18} color={colores.textoSuave} />
                </Pressable>
              ))}
            </Tarjeta>
          </View>

          <View style={fila}>
            <Tarjeta titulo="Ingresos del período" bajada="Pagos aprobados, en dólares" estilo={{ flex: 1 }}>
              <Text style={estilos.grande}>{dinero(datos.ingresos_periodo.total)}</Text>
              <Variacion valor={datos.ingresos_periodo.variacion} contra={datos.ingresos_periodo.anterior} />
              <View style={{ marginTop: 14, gap: 10 }}>
                {SERIES.map((s) => {
                  const valor = datos.ingresos_periodo[s.clave];
                  const parte = datos.ingresos_periodo.total ? (valor * 100) / datos.ingresos_periodo.total : 0;
                  return (
                    <View key={s.clave}>
                      <View style={estilos.filaEntre}>
                        <Text style={estilos.textoLeyenda}>{s.texto}</Text>
                        <Text style={estilos.tituloRevisar}>{dinero(valor)} · {Math.round(parte)}%</Text>
                      </View>
                      <View style={estilos.pistaRanking}>
                        <View style={[estilos.barraRanking, { width: `${parte}%`, backgroundColor: s.color }]} />
                      </View>
                    </View>
                  );
                })}
              </View>
              <Text style={[estilos.subtituloTarjeta, { marginTop: 18 }]}>Planes Premium vendidos</Text>
              {datos.planes_vendidos.length ? datos.planes_vendidos.map((p) => (
                <View key={p.nombre} style={[estilos.filaEntre, estilos.filaPlan]}>
                  <Text style={estilos.textoLeyenda}>{p.nombre}</Text>
                  <Text style={estilos.detalleFuerte}>{p.cantidad} · {dinero(p.total)}</Text>
                </View>
              )) : <Text style={estilos.detalle}>No se vendieron planes en el período.</Text>}
            </Tarjeta>

            <Tarjeta titulo="Proyección de ingresos" estilo={{ flex: 1 }}
              accion={<View style={estilos.insignia}><Feather name="cpu" size={12} color={colores.bordo} /><Text style={estilos.textoInsignia}>Ciencia de datos</Text></View>}>
              {!proy ? (
                <Text style={[estilos.detalle, { marginTop: 14 }]}>Hacen falta al menos 3 meses completos con ingresos para proyectar el próximo mes.</Text>
              ) : (
                <>
                  <Text style={[estilos.detalle, { marginTop: 4 }]}>Ingresos esperados para {proy.mes_largo}</Text>
                  <Text style={[estilos.grande, { color: colores.bordo }]}>{dinero(proy.valor)}</Text>
                  <Text style={estilos.detalle}>Entre {dinero(proy.minimo)} y {dinero(proy.maximo)} (intervalo aproximado del 95%)</Text>
                  {proy.acumulado !== null && (
                    <View style={{ marginTop: 14 }}>
                      <View style={estilos.filaEntre}>
                        <Text style={estilos.textoLeyenda}>Llevás {dinero(proy.acumulado)}</Text>
                        <Text style={estilos.tituloRevisar}>{proy.avance ?? 0}% de lo proyectado</Text>
                      </View>
                      <View style={estilos.pistaRanking}>
                        <View style={[estilos.barraRanking, { width: `${Math.min(100, proy.avance ?? 0)}%`, backgroundColor: colores.bordo }]} />
                      </View>
                    </View>
                  )}
                  <View style={estilos.modelo}>
                    {[
                      [`${proy.tendencia > 0 ? "+" : ""}${proy.tendencia}%`, "Tendencia mensual"],
                      [String(proy.r2).replace(".", ","), "Ajuste (R²)"],
                      [proy.meses_usados, "Meses usados"],
                    ].map(([valor, etiqueta]) => (
                      <View key={etiqueta} style={estilos.datoModelo}>
                        <Text style={estilos.valorModelo}>{valor}</Text>
                        <Text style={estilos.detalle}>{etiqueta}</Text>
                      </View>
                    ))}
                  </View>
                  <Text style={[estilos.detalle, { marginTop: 12, fontSize: 12 }]}>Regresión lineal por mínimos cuadrados sobre los meses completos del gráfico. Es orientativa.</Text>
                </>
              )}
            </Tarjeta>
          </View>

          <View style={fila}>
            <Tarjeta titulo="Destinos más elegidos" bajada="Viajes que empiezan en el período" estilo={{ flex: 1 }}>
              <Ranking filas={datos.destinos_top} unidad="viaje" vacio="No hay viajes que empiecen en el período." />
            </Tarjeta>
            <Tarjeta titulo="Comercios con más canjes" bajada="Canjes utilizados en el período" estilo={{ flex: 1 }}>
              <Ranking filas={datos.comercios_top} unidad="canje" vacio="No hubo canjes en el período." />
            </Tarjeta>
            <Tarjeta titulo="Actividad" bajada="Moderación y soporte" estilo={{ flex: 1 }}>
              {[
                ["Promociones activas", datos.actividad.promociones_activas, "percent"],
                ["Reportes recibidos", datos.actividad.reportes, "flag"],
                ["Consultas de soporte", datos.actividad.consultas, "message-circle"],
              ].map(([texto, valor, icono]) => (
                <View key={texto} style={estilos.filaActividad}>
                  <View style={estilos.iconoActividad}><Feather name={icono} size={15} color={colores.bordo} /></View>
                  <Text style={[estilos.textoLeyenda, { flex: 1 }]}>{texto}</Text>
                  <Text style={estilos.valorModelo}>{valor}</Text>
                </View>
              ))}
            </Tarjeta>
          </View>
        <PerfilesViajeros perfiles={datos.perfiles} />
        <RiesgoSuscriptores token={token} onSesionVencida={onSesionVencida} />
        </>
      )}
      {anomalia && <DetalleAnomalia fila={anomalia} token={token} onCerrar={() => setAnomalia(null)} onSesionVencida={onSesionVencida} />}
    </MarcoAdmin>
  );
}

const estilos = StyleSheet.create({
  cabecera: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 20, gap: 16, flexWrap: "wrap" },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave, marginTop: 4 },
  acciones: { flexDirection: "row", alignItems: "center", gap: 10, flexWrap: "wrap" },
  selector: { flexDirection: "row", padding: 4, borderRadius: 14, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  opcion: { paddingHorizontal: 14, height: 36, borderRadius: 10, alignItems: "center", justifyContent: "center" },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcion: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  textoOpcionActiva: { color: colores.sobreBordo },
  botonInforme: { flexDirection: "row", alignItems: "center", gap: 8, height: 46, paddingHorizontal: 18, borderRadius: 14, backgroundColor: colores.bordo },
  textoBotonInforme: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.sobreBordo },
  barraRango: { flexDirection: "row", alignItems: "flex-end", flexWrap: "wrap", gap: 14, padding: 16, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 16 },
  campoFecha: { width: 200, maxWidth: "100%" },
  etiquetaCampo: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto, marginBottom: 6 },
  campo: { flexDirection: "row", alignItems: "center", height: 44, paddingHorizontal: 12, borderRadius: 12, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.fondo },
  entrada: { flex: 1, marginLeft: 8, fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  botonAplicar: { flexDirection: "row", alignItems: "center", gap: 8, height: 44, paddingHorizontal: 18, borderRadius: 12, backgroundColor: colores.bordo },
  indicadores: { flexDirection: "row", flexWrap: "wrap", gap: 14, marginBottom: 14 },
  indicador: { flexGrow: 1, flexBasis: 200, padding: 18, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  filaEntre: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 10 },
  tituloIndicador: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.textoSuave },
  valor: { fontFamily: fuentes.titulo, fontSize: 30, color: colores.texto, marginTop: 8 },
  detalle: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 4 },
  detalleFuerte: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.texto },
  fila: { flexDirection: "row", gap: 14, alignItems: "stretch" },
  tarjeta: { padding: 20, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 14 },
  tituloTarjeta: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  subtituloTarjeta: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto, marginBottom: 4 },
  grande: { fontFamily: fuentes.titulo, fontSize: 30, color: colores.texto, marginTop: 10, marginBottom: 6 },
  pastilla: { flexDirection: "row", alignSelf: "flex-start", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20 },
  textoPastilla: { fontFamily: fuentes.negrita, fontSize: 12, color: tono("#fff") },
  grafico: { flexDirection: "row", alignItems: "flex-end", justifyContent: "space-between", height: ALTO_GRAFICO + 48, marginTop: 14 },
  columna: { flex: 1, alignItems: "center", justifyContent: "flex-end" },
  valorBarra: { fontFamily: fuentes.negrita, fontSize: 11, color: colores.texto, marginBottom: 4 },
  contenedorBarra: { width: "55%", maxWidth: 44, justifyContent: "flex-end" },
  barra: { width: "100%", borderTopLeftRadius: 6, borderTopRightRadius: 6, overflow: "hidden", flexDirection: "column-reverse" },
  marcoProyeccion: { position: "absolute", left: -3, right: -3, bottom: 0, borderWidth: 1.5, borderStyle: "dashed", borderColor: colores.bordo, borderTopLeftRadius: 8, borderTopRightRadius: 8 },
  barraVacia: { width: "55%", maxWidth: 44, height: 2, backgroundColor: colores.pista },
  mes: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 8 },
  leyenda: { flexDirection: "row", flexWrap: "wrap", gap: 16, marginTop: 14 },
  itemLeyenda: { flexDirection: "row", alignItems: "center", gap: 6 },
  punto: { width: 10, height: 10, borderRadius: 5 },
  puntoProyeccion: { width: 14, height: 10, borderRadius: 3, borderWidth: 1.5, borderStyle: "dashed", borderColor: colores.bordo },
  textoLeyenda: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto },
  revisar: { flexDirection: "row", alignItems: "center", gap: 10, paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: colores.borde },
  tituloRevisar: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto },
  filaAlerta: { flexDirection: "row", alignItems: "center", gap: 6 },
  cantidad: { minWidth: 28, height: 28, borderRadius: 14, paddingHorizontal: 8, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  cantidadCero: { backgroundColor: colores.segmento },
  textoCantidad: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.sobreBordo },
  filaPlan: { paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: colores.borde },
  insignia: { flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  textoInsignia: { fontFamily: fuentes.negrita, fontSize: 11.5, color: colores.bordo },
  modelo: { flexDirection: "row", gap: 10, marginTop: 16 },
  datoModelo: { flex: 1, padding: 12, borderRadius: 12, backgroundColor: colores.segmento },
  valorModelo: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  filaRanking: { marginTop: 12 },
  nombreRanking: { flex: 1, fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto },
  cantidadRanking: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.texto },
  pistaRanking: { height: 6, borderRadius: 3, backgroundColor: colores.segmento, marginTop: 6, overflow: "hidden" },
  barraRanking: { height: 6, borderRadius: 3 },
  filaActividad: { flexDirection: "row", alignItems: "center", gap: 12, paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: colores.borde },
  iconoActividad: { width: 32, height: 32, borderRadius: 10, alignItems: "center", justifyContent: "center", backgroundColor: colores.segmento },
});