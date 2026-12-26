import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import MarcoAdmin from "../componentes/MarcoAdmin";
import RespaldoBase from "../componentes/RespaldoBase";
import AyudaPantalla from "../componentes/AyudaPantalla";

import { serviciosExternos } from "../api";
import { avisar } from "../avisar";
import { colores, fuentes, tono } from "../tema";
import { useMedidas } from "../medidas";

const MOSTAZA = colores.mostaza;
const VERDE = colores.verde;
const ESTADOS = {
  Operativo: { color: VERDE, icono: "check-circle" },
  Lento: { color: MOSTAZA, icono: "clock" },
  "Con fallas": { color: colores.bordo, icono: "alert-octagon" },
  "Sin datos": { color: colores.textoClaro, icono: "minus-circle" },
};
const ICONOS = {
  "Inteligencia artificial": "cpu",
  Lugares: "map-pin",
  "Mapas y rutas": "navigation",
  Clima: "cloud",
  "Guía de viaje": "book-open",
  Popularidad: "trending-up",
  Correo: "mail",
};
const ALTO_BARRAS = 44;

function Dato({ valor, texto }) {
  return (
    <View style={estilos.dato}>
      <Text style={estilos.valorDato}>{valor}</Text>
      <Text style={estilos.textoDato}>{texto}</Text>
    </View>
  );
}

function Servicio({ s }) {
  const estado = ESTADOS[s.estado];
  const maximo = Math.max(1, ...s.historial.map((d) => d.llamadas));
  return (
    <View style={estilos.servicio}>
      <View style={estilos.filaEntre}>
        <View style={estilos.filaNombre}>
          <View style={estilos.iconoServicio}>
            <Feather name={ICONOS[s.servicio] || "server"} size={16} color={colores.bordo} />
          </View>
          <View style={{ flexShrink: 1 }}>
            <Text style={estilos.nombre}>{s.servicio}</Text>
            <Text style={estilos.detalle}>{s.proveedor}</Text>
          </View>
        </View>
        <View style={[estilos.estado, { backgroundColor: estado.color }]}>
          <Feather name={estado.icono} size={12} color={tono("#fff")} />
          <Text style={estilos.textoEstado}>{s.estado}</Text>
        </View>
      </View>

      <View style={estilos.datos}>
        <Dato valor={s.exito === null ? "—" : `${s.exito}%`} texto="Éxito" />
        <Dato valor={s.promedio_s === null ? "—" : `${String(s.promedio_s).replace(".", ",")} s`} texto="Promedio" />
        <Dato valor={s.p95_s === null ? "—" : `${String(s.p95_s).replace(".", ",")} s`} texto="El 95% tarda menos de" />
        <Dato valor={s.llamadas.toLocaleString("es-AR")} texto="Llamadas" />
      </View>

      <View style={estilos.barras}>
        {s.historial.map((d) => (
          <View key={d.dia} style={estilos.columna}>
            <View style={[estilos.barra, { height: Math.max(2, (d.llamadas / maximo) * ALTO_BARRAS) }]}>
              {d.fallas > 0 && <View style={{ height: `${(d.fallas / d.llamadas) * 100}%`, backgroundColor: colores.bordo }} />}
            </View>
            <Text style={estilos.dia}>{d.dia}</Text>
          </View>
        ))}
      </View>

      <Text style={estilos.pie}>
        {s.ultima_falla ? `Última falla: ${s.ultima_falla.fecha} · ${s.ultima_falla.detalle}` : "Sin fallas registradas"}
        {s.estado === "Lento" ? ` · más lento que lo esperado (${String(s.limite_s).replace(".", ",")} s)` : ""}
      </Text>
    </View>
  );
}

export default function ServiciosExternos({ token, nombre, pendientes, onIr, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [cargando, setCargando] = useState(false);
  const { celular } = useMedidas();

  function actualizar() {
    setCargando(true);
    serviciosExternos(token)
      .then(setDatos)
      .catch((e) => {
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else avisar("Servicios externos", e.mensaje);
      })
      .finally(() => setCargando(false));
  }

  useEffect(actualizar, []);

  return (
    <MarcoAdmin nombre={nombre} actual="Servicios externos" pendientes={pendientes} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
      <View style={[estilos.cabecera, celular && { flexDirection: "column", alignItems: "flex-start", gap: 12 }]}>
        <View style={{ flexShrink: 1 }}>
          <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Servicios externos</Text>
            <AyudaPantalla tema="servicios" />
          </View>
          <Text style={estilos.subtitulo}>{datos ? `Últimas 24 horas · actualizado el ${datos.actualizado}` : " "}</Text>
        </View>
        <Pressable accessibilityRole="button" style={[estilos.boton, cargando && { opacity: 0.6 }]} disabled={cargando} onPress={actualizar}>
          {cargando ? <ActivityIndicator size="small" color={colores.sobreBordo} /> : <Feather name="refresh-cw" size={16} color={colores.sobreBordo} />}
          <Text style={estilos.textoBoton}>Actualizar</Text>
        </Pressable>
      </View>

      {!datos ? (
        <ActivityIndicator color={colores.bordo} style={{ marginTop: 60 }} />
      ) : (
        <>
          <View style={estilos.indicadores}>
            {[
              [`${datos.operativos} de ${datos.total_servicios}`, "Servicios operativos", "check-circle"],
              [datos.con_problemas, "Con problemas", "alert-triangle"],
              [datos.llamadas.toLocaleString("es-AR"), "Llamadas en 24 h", "activity"],
              [datos.exito === null ? "—" : `${datos.exito}%`, "Éxito general", "percent"],
            ].map(([valor, texto, icono]) => (
              <View key={texto} style={estilos.indicador}>
                <View style={estilos.filaEntre}>
                  <Text style={estilos.tituloIndicador}>{texto}</Text>
                  <Feather name={icono} size={16} color={colores.textoSuave} />
                </View>
                <Text style={estilos.valor}>{valor}</Text>
              </View>
            ))}
          </View>

          <View style={estilos.grilla}>
            {datos.servicios.map((s) => <Servicio key={s.servicio} s={s} />)}
          </View>
          <RespaldoBase token={token} onSesionVencida={onSesionVencida} />

          <View style={estilos.nota}>
            <Feather name="lock" size={14} color={colores.textoSuave} />
            <Text style={[estilos.detalle, { flex: 1, marginTop: 0 }]}>
              Solo se guarda el servicio, la duración y el resultado de cada llamada. Las direcciones y las claves de las APIs no se registran.
              Si un servicio falla seguido, los administradores reciben una notificación.
            </Text>
          </View>
        </>
      )}
    </MarcoAdmin>
  );
}

const estilos = StyleSheet.create({
  cabecera: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 20, gap: 16, flexWrap: "wrap" },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave, marginTop: 4 },
  boton: { flexDirection: "row", alignItems: "center", gap: 8, height: 46, paddingHorizontal: 18, borderRadius: 14, backgroundColor: colores.bordo },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.sobreBordo },
  indicadores: { flexDirection: "row", flexWrap: "wrap", gap: 14, marginBottom: 14 },
  indicador: { flexGrow: 1, flexBasis: 200, padding: 18, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  filaEntre: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 10 },
  tituloIndicador: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.textoSuave },
  valor: { fontFamily: fuentes.titulo, fontSize: 30, color: colores.texto, marginTop: 8 },
  grilla: { flexDirection: "row", flexWrap: "wrap", gap: 14 },
  servicio: { flexGrow: 1, flexBasis: 380, padding: 18, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  filaNombre: { flexDirection: "row", alignItems: "center", gap: 12, flexShrink: 1 },
  iconoServicio: { width: 36, height: 36, borderRadius: 10, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  nombre: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  estado: { flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20 },
  textoEstado: { fontFamily: fuentes.negrita, fontSize: 12, color: tono("#fff") },
  datos: { flexDirection: "row", gap: 8, marginTop: 14 },
  dato: { flex: 1, padding: 10, borderRadius: 12, backgroundColor: colores.fondo },
  valorDato: { fontFamily: fuentes.titulo, fontSize: 18, color: colores.texto },
  textoDato: { fontFamily: fuentes.normal, fontSize: 11, color: colores.textoSuave, marginTop: 2 },
  barras: { flexDirection: "row", alignItems: "flex-end", gap: 6, height: ALTO_BARRAS + 20, marginTop: 14 },
  columna: { flex: 1, alignItems: "center", justifyContent: "flex-end" },
  barra: { width: "70%", maxWidth: 26, borderTopLeftRadius: 4, borderTopRightRadius: 4, backgroundColor: colores.pista, overflow: "hidden", justifyContent: "flex-end" },
  dia: { fontFamily: fuentes.normal, fontSize: 10, color: colores.textoSuave, marginTop: 4 },
  pie: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 10 },
  nota: { flexDirection: "row", alignItems: "center", gap: 10, padding: 14, borderRadius: 12, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginTop: 14, marginBottom: 20 },
});