import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";

import Etiqueta from "../componentes/Etiqueta";
import { verItinerarioCompartido } from "../api";
import { diaCorto, distancia, rangoCorto } from "../formato";
import { colores, fuentes, tono } from "../tema";

function precioTexto(precio) {
  if (precio === null || precio === undefined) return null;
  if (precio === 0) return "Gratis";
  return `$ ${Math.round(precio).toLocaleString("es-AR")}`;
}

export default function ItinerarioCompartido({ codigo, costos, promociones, onIngresar }) {
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);
  const [indiceDia, setIndiceDia] = useState(0);

  useEffect(() => {
    verItinerarioCompartido(codigo, costos, promociones).then(setDatos).catch((e) => setError(e.mensaje));
  }, [codigo]);

  if (error) {
    return (
      <View style={[estilos.pantalla, estilos.centro]}>
        <Feather name="link-2" size={36} color={colores.textoSuave} />
        <Text style={estilos.tituloError}>No pudimos abrir el itinerario</Text>
        <Text style={estilos.textoError}>{error}</Text>
        <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { alignSelf: "stretch", marginTop: 24 }]} onPress={onIngresar}>
          <Text style={estilos.textoBotonPrimario}>Ir a Voyage</Text>
        </Pressable>
      </View>
    );
  }
  if (!datos) {
    return <View style={[estilos.pantalla, estilos.centro]}><ActivityIndicator color={colores.bordo} /></View>;
  }

  const dia = datos.dias[indiceDia];

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido}>
        <View style={estilos.encabezado}>
          <View style={{ flex: 1 }}>
            <Text style={estilos.titulo} accessibilityRole="header">{datos.nombre_grupo || datos.ciudad}</Text>
            <Text style={estilos.subtitulo}>{datos.ciudad} · {rangoCorto(datos.fecha_inicio, datos.fecha_fin)} · {datos.tipo}</Text>
          </View>
          <View style={estilos.soloLectura}>
            <Feather name="eye" size={13} color={colores.textoSuave} />
            <Text style={estilos.textoSoloLectura}>Solo lectura</Text>
          </View>
        </View>

        {!!dia && (
          <View style={estilos.resumen}>
            {!!datos.presupuesto_maximo && <Dato icono="wallet-outline" valor={datos.presupuesto_maximo} detalle="presupuesto" />}
            <Dato icono="walk" valor={distancia(dia.distancia_total_recorrida)} detalle={`Día ${dia.dia}`} />
            <Dato icono="clock-outline" valor={`${dia.tiempo_total_traslado} min`} detalle="traslados" />
          </View>
        )}

        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={estilos.dias}>
          {datos.dias.map((d, i) => {
            const activo = i === indiceDia;
            return (
              <Pressable accessibilityRole="button" key={d.fecha} onPress={() => setIndiceDia(i)} style={[estilos.pestana, datos.dias.length <= 3 && { flex: 1 }, activo && estilos.pestanaActiva]}>
                <Text style={[estilos.textoPestana, activo && { color: colores.sobreBordo }]}>Día {d.dia}</Text>
                <Text style={[estilos.fechaPestana, activo && { color: tono("#d8c3aa") }]}>{diaCorto(d.fecha)}</Text>
              </Pressable>
            );
          })}
        </ScrollView>

        {!dia && <Text style={estilos.vacio}>Este itinerario todavía no tiene actividades.</Text>}
        {!!dia && dia.actividades.map((a, i) => {
          const precio = precioTexto(a.precio_estimado);
          return (
            <View key={`${dia.fecha}-${a.orden}`}>
              {!!a.traslado && (
                <View style={estilos.traslado}>
                  <MaterialCommunityIcons name={a.traslado.modo === "A pie" ? "walk" : "car"} size={14} color={colores.textoClaro} />
                  <Text style={estilos.textoTraslado}>{a.traslado.minutos} min · {distancia(a.traslado.km)}</Text>
                </View>
              )}
              <View style={estilos.filaActividad}>
                <View style={estilos.riel}>
                  {i < dia.actividades.length - 1 && <View style={estilos.linea} />}
                  <View style={estilos.punto} />
                </View>
                <View style={estilos.tarjeta}>
                  <Text style={estilos.horario}>{a.hora_inicio_prevista} – {a.hora_fin_prevista}</Text>
                  <Text style={estilos.nombre}>{a.nombre}</Text>
                  <Text style={estilos.categoria}>{[a.categoria, precio].filter(Boolean).join(" · ")}</Text>
                  {!!a.estado && <View style={{ alignSelf: "flex-start", marginTop: 6 }}><Etiqueta texto={a.estado} /></View>}
                  {!!a.descripcion && <Text style={estilos.descripcion}>{a.descripcion}</Text>}
                  {(a.promociones || []).map((p, j) => (
                    <View key={j} style={estilos.promo}>
                      <Feather name="tag" size={13} color={colores.sobreBordo} />
                      <Text style={estilos.textoPromo} numberOfLines={1}>{p.beneficio} · {p.titulo_promo}</Text>
                    </View>
                  ))}
                </View>
              </View>
            </View>
          );
        })}
      </ScrollView>

      <View style={estilos.pie}>
        <Text style={estilos.textoPie}>¿Querés armar tu propio viaje?</Text>
        <Pressable accessibilityRole="button" style={estilos.botonPrimario} onPress={onIngresar}>
          <Text style={estilos.textoBotonPrimario}>Planificá con Voyage</Text>
        </Pressable>
      </View>
    </View>
  );
}

function Dato({ icono, valor, detalle }) {
  return (
    <View style={estilos.dato}>
      <View style={estilos.filaDato}>
        <MaterialCommunityIcons name={icono} size={18} color={colores.texto} />
        <Text style={estilos.valorDato}>{valor}</Text>
      </View>
      <Text style={estilos.detalleDato}>{detalle}</Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  centro: { alignItems: "center", justifyContent: "center", padding: 32 },
  contenido: { paddingHorizontal: 24, paddingTop: 16, paddingBottom: 24 },
  encabezado: { flexDirection: "row", alignItems: "flex-start", gap: 12, marginBottom: 18 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  soloLectura: {
    flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, height: 28, borderRadius: 14,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  textoSoloLectura: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.textoSuave },
  resumen: { flexDirection: "row", gap: 8 },
  dato: { flex: 1, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, paddingHorizontal: 12, paddingVertical: 10 },
  filaDato: { flexDirection: "row", alignItems: "center", gap: 6 },
  valorDato: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  detalleDato: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 6 },
  dias: { gap: 8, marginTop: 12, marginBottom: 16, flexGrow: 1 },
  pestana: { minWidth: 100, height: 48, borderRadius: 14, alignItems: "center", justifyContent: "center", backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  pestanaActiva: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoPestana: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  fechaPestana: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.textoSuave, marginTop: 2 },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, textAlign: "center", marginTop: 24 },
  traslado: { flexDirection: "row", alignItems: "center", gap: 6, marginLeft: 30, marginVertical: 8 },
  textoTraslado: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoClaro },
  filaActividad: { flexDirection: "row" },
  riel: { width: 24, alignItems: "flex-start" },
  linea: { position: "absolute", left: 4, top: 22, bottom: -40, width: 1.5, backgroundColor: colores.pista },
  punto: { width: 10, height: 10, borderRadius: 5, backgroundColor: colores.bordo, marginTop: 18 },
  tarjeta: { flex: 1, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, paddingHorizontal: 14, paddingVertical: 10 },
  horario: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.textoSuave },
  nombre: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto, marginTop: 3 },
  categoria: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 2 },
  descripcion: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 6, lineHeight: 18 },
  promo: { flexDirection: "row", alignItems: "center", gap: 6, alignSelf: "flex-start", marginTop: 8, paddingHorizontal: 10, height: 26, borderRadius: 13, backgroundColor: colores.bordo },
  textoPromo: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.sobreBordo },
  pie: { paddingHorizontal: 24, paddingBottom: 28, paddingTop: 12, borderTopWidth: 1, borderTopColor: colores.borde },
  textoPie: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, textAlign: "center", marginBottom: 10 },
  botonPrimario: { height: 50, borderRadius: 25, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoBotonPrimario: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
  tituloError: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto, marginTop: 14 },
  textoError: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.textoSuave, textAlign: "center", marginTop: 6 },
});