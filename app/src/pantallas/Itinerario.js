import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";

import HojaAgregarActividad from "../componentes/HojaAgregarActividad";
import HojaModificarActividad from "../componentes/HojaModificarActividad";
import HojaProponerActividad from "../componentes/HojaProponerActividad";
import Etiqueta from "../componentes/Etiqueta";
import VotacionActividad from "../componentes/VotacionActividad";
import HojaCompartir from "../componentes/HojaCompartir";
import ExportarPdf from "../componentes/ExportarPdf";
import HojaCancelarViaje from "../componentes/HojaCancelarViaje";

import { promocionesDelItinerario, votacionesDelItinerario } from "../api";
import { diaCorto, distancia, rangoCorto } from "../formato";
import { colores, fuentes, tono } from "../tema";


export default function Itinerario({ propuesta, viaje, confirmado, confirmando, onConfirmar, onEditar, onTerminar, token, idItinerario, onDiaActualizado, onSesionVencida, onPromocion, onGastos, onInvitar, onClima, onCancelado }) {
  const [indiceDia, setIndiceDia] = useState(0);
  const [elegida, setElegida] = useState(null);
  const [agregando, setAgregando] = useState(false);
  const [proponiendo, setProponiendo] = useState(false);
  const editable = confirmado && propuesta.puede_modificar;
  const [promociones, setPromociones] = useState({});
  const [votaciones, setVotaciones] = useState({});
  const [votando, setVotando] = useState(null);
  const [compartiendo, setCompartiendo] = useState(false);
  const [exportando, setExportando] = useState(false);
  const [cancelando, setCancelando] = useState(false);
  const cancelado = propuesta.estado === "Cancelado";

  function cargarVotaciones() {
    if (!confirmado || !idItinerario || !propuesta.es_grupal) {
      setVotaciones({});
      return;
    }
    votacionesDelItinerario(idItinerario, token)
      .then((lista) => setVotaciones(Object.fromEntries(lista.map((v) => [v.id_actividad, v]))))
      .catch(() => setVotaciones({}));
  }

  useEffect(cargarVotaciones, [confirmado, idItinerario]);

  useEffect(() => {
    if (!confirmado || !idItinerario) {
      setPromociones({});
      return;
    }
    promocionesDelItinerario(idItinerario, token).then(setPromociones).catch(() => setPromociones({}));
  }, [confirmado, idItinerario]);
  const dia = propuesta.dias[indiceDia];
  const primerDia = propuesta.dias[0];
  const ultimoDia = propuesta.dias[propuesta.dias.length - 1];

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido}>

        <View style={estilos.encabezado}>
          <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={confirmado ? onTerminar : onEditar}>
            <Feather name="chevron-left" size={22} color={colores.texto} />
          </Pressable>
          <View style={{ flex: 1, marginLeft: 12 }}>
            <Text style={estilos.titulo} accessibilityRole="header">{viaje.ciudad}</Text>
            <Text style={estilos.subtitulo}>{rangoCorto(primerDia.fecha, ultimoDia.fecha)} · {viaje.tipo || "Individual"}</Text>
          </View>
          {confirmado && !!idItinerario && !cancelado && (
            <Pressable accessibilityRole="button" style={[estilos.botonRedondo, { marginRight: 8 }]} onPress={() => setExportando(true)} accessibilityLabel="Exportar PDF">
              <Feather name="file-text" size={18} color={colores.texto} />
            </Pressable>
          )}
          {confirmado && !!idItinerario && !cancelado && (
            <Pressable accessibilityRole="button" style={estilos.botonRedondo} onPress={() => setCompartiendo(true)} accessibilityLabel="Compartir itinerario">
              <Feather name="share-2" size={18} color={colores.texto} />
            </Pressable>
          )}
        </View>

        {propuesta.mensaje_error && (
          <View style={estilos.aviso}>
            <Feather name="wifi-off" size={16} color={tono("#8a5a22")} />
            <Text style={estilos.textoAviso}>{propuesta.mensaje_error}. Los tiempos de traslado son estimados.</Text>
          </View>
        )}

        {cancelado && (
          <View style={estilos.cancelado}>
            <Feather name="x-circle" size={18} color={colores.error} />
            <Text style={estilos.textoCancelado}>Este viaje fue cancelado</Text>
          </View>
        )}

        {confirmado && !cancelado && (
          <View style={estilos.exito}>
            <Feather name="check-circle" size={18} color={colores.sobreBordo} />
            <Text style={estilos.textoExito}>Itinerario confirmado y guardado</Text>
          </View>
        )}

        <View style={estilos.resumen}>
          <Dato icono="wallet-outline" valor={viaje.presupuesto} detalle="presupuesto" />
          <Dato icono="walk" valor={distancia(dia.distancia_total_recorrida)} detalle={`Día ${dia.dia}`} />
          <Dato icono="clock-outline" valor={`${dia.tiempo_total_traslado} min`} detalle="traslados" />
        </View>
        {!!onClima && (
          <Pressable accessibilityRole="button" style={estilos.gastos} onPress={onClima}>
            <MaterialCommunityIcons name="weather-partly-cloudy" size={19} color={colores.bordo} />
            <Text style={estilos.textoGastos}>Clima del viaje</Text>
            <Feather name="chevron-right" size={20} color={colores.textoSuave} />
          </Pressable>
        )}
        {!!onGastos && (
          <Pressable accessibilityRole="button" style={estilos.gastos} onPress={onGastos}>
            <Feather name="dollar-sign" size={18} color={colores.bordo} />
            <Text style={estilos.textoGastos}>Gastos del grupo</Text>
            <Feather name="chevron-right" size={20} color={colores.textoSuave} />
          </Pressable>
        )}

        {!!onInvitar && (
          <Pressable accessibilityRole="button" style={estilos.gastos} onPress={onInvitar}>
            <Feather name="user-plus" size={18} color={colores.bordo} />
            <Text style={estilos.textoGastos}>Integrantes e invitación</Text>
            <Feather name="chevron-right" size={20} color={colores.textoSuave} />
          </Pressable>
        )}
        
        {confirmado && !!idItinerario && propuesta.puede_cancelar && !!onCancelado && (
          <Pressable accessibilityRole="button" style={estilos.gastos} onPress={() => setCancelando(true)}>
            <Feather name="x-circle" size={18} color={colores.error} />
            <Text style={[estilos.textoGastos, { color: colores.error }]}>Cancelar viaje</Text>
            <Feather name="chevron-right" size={20} color={colores.textoSuave} />
          </Pressable>
        )}

        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={estilos.dias}>
          {propuesta.dias.map((d, i) => {
            const activo = i === indiceDia;
            return (
              <Pressable accessibilityRole="button"
                key={d.fecha}
                onPress={() => setIndiceDia(i)}
                style={[estilos.pestana, propuesta.dias.length <= 3 && { flex: 1 }, activo && estilos.pestanaActiva]}
              >
                <Text style={[estilos.textoPestana, activo && { color: colores.sobreBordo }]}>Día {d.dia}</Text>
                <Text style={[estilos.fechaPestana, activo && { color: tono("#d8c3aa") }]}>{diaCorto(d.fecha)}</Text>
              </Pressable>
            );
          })}
        </ScrollView>

        <Text style={estilos.tituloDia}>{dia.titulo}</Text>
        {editable && <Text style={estilos.ayuda}>Tocá una actividad para moverla de horario o eliminarla.</Text>}
        
        {dia.actividades.map((a, i) => (
          <View key={a.orden}>
            {a.traslado && <Traslado traslado={a.traslado} />}
            <View style={estilos.filaActividad}>
              <View style={estilos.riel}>
                {i < dia.actividades.length - 1 && <View style={estilos.linea} />}
                <View style={estilos.punto} />
              </View>
              <Pressable accessibilityRole="button" style={estilos.tarjeta} disabled={!editable && !votaciones[a.id_actividad]} onPress={() => (votaciones[a.id_actividad] ? setVotando(a.id_actividad) : setElegida(a))}>
                <Text style={estilos.horario}>{a.hora_inicio_prevista} – {a.hora_fin_prevista}</Text>
                <Text style={estilos.nombre}>{a.nombre}</Text>
                {!!a.estado && <View style={estilos.estado}><Etiqueta texto={a.estado} /></View>}
                {!!votaciones[a.id_actividad] && (
                  <Text style={estilos.votos}>
                    {votaciones[a.id_actividad].recuento.a_favor} a favor · {votaciones[a.id_actividad].recuento.en_contra} en contra · cierra el {votaciones[a.id_actividad].fecha_cierre_votacion.slice(8, 10)}/{votaciones[a.id_actividad].fecha_cierre_votacion.slice(5, 7)} a las {votaciones[a.id_actividad].fecha_cierre_votacion.slice(11, 16)} · Tocá para votar
                  </Text>
                )}
                {!!a.descripcion && <Text style={estilos.descripcion}>{a.descripcion}</Text>}
                {(promociones[a.id_actividad] || []).map((p) => (
                  <Pressable accessibilityRole="button" key={`${p.cuit}-${p.id_promocion}`} style={estilos.promo} onPress={() => onPromocion(p, `Día ${dia.dia} · ${a.hora_inicio_prevista}`)}>
                    <Feather name="tag" size={13} color={colores.sobreBordo} />
                    <Text style={estilos.textoPromo} numberOfLines={1}>{p.beneficio} · {p.titulo_promo}</Text>
                  </Pressable>
                ))}
              </Pressable>
            </View>
          </View>
        ))}
        {editable && (
          <Pressable accessibilityRole="button" style={estilos.agregar} onPress={() => setAgregando(true)}>
            <Feather name="plus" size={18} color={colores.bordo} />
            <Text style={estilos.textoAgregar}>Agregar actividad</Text>
          </Pressable>
        )}
        {confirmado && propuesta.es_grupal && (
          <Pressable accessibilityRole="button" style={estilos.agregar} onPress={() => setProponiendo(true)}>
            <Feather name="thumbs-up" size={18} color={colores.bordo} />
            <Text style={estilos.textoAgregar}>Proponer actividad</Text>
          </Pressable>
        )}
      </ScrollView>

      <HojaAgregarActividad
        visible={agregando}
        dia={dia}
        idItinerario={idItinerario}
        token={token}
        onCerrar={() => setAgregando(false)}
        onActualizado={onDiaActualizado}
        onSesionVencida={onSesionVencida}
      />
      <HojaProponerActividad
        visible={proponiendo}
        dia={dia}
        idItinerario={idItinerario}
        token={token}
        onCerrar={() => setProponiendo(false)}
        onActualizado={(d) => { onDiaActualizado(d); cargarVotaciones(); }}
        onSesionVencida={onSesionVencida}
      />
      <ExportarPdf
        visible={exportando}
        idItinerario={idItinerario}
        titulo={viaje.ciudad}
        token={token}
        onCerrar={() => setExportando(false)}
        onSesionVencida={onSesionVencida}
      />
      <HojaCancelarViaje
        visible={cancelando}
        idItinerario={idItinerario}
        token={token}
        onCerrar={() => setCancelando(false)}
        onCancelado={onCancelado}
        onSesionVencida={onSesionVencida}
      />
      <HojaCompartir
        visible={compartiendo}
        idItinerario={idItinerario}
        token={token}
        onCerrar={() => setCompartiendo(false)}
        onSesionVencida={onSesionVencida}
      />
      <VotacionActividad
        idItinerario={idItinerario}
        idActividad={votando}
        token={token}
        onCerrar={() => setVotando(null)}
        onVotado={cargarVotaciones}
        onSesionVencida={onSesionVencida}
      />
      <HojaModificarActividad
        actividad={elegida}
        dia={dia}
        idItinerario={idItinerario}
        token={token}
        onCerrar={() => setElegida(null)}
        onActualizado={onDiaActualizado}
        onSesionVencida={onSesionVencida}
      />

      <View style={estilos.pie}>
        {confirmado ? (
          <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { flex: 1 }]} onPress={onTerminar}>
            <Text style={estilos.textoBotonPrimario}>Planificar otro viaje</Text>
          </Pressable>
        ) : (
          <>
            <Pressable accessibilityRole="button" style={estilos.botonContorno} onPress={onEditar} disabled={confirmando}>
              <Text style={estilos.textoBotonContorno}>Editar</Text>
            </Pressable>
            <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { flex: 1 }]} onPress={onConfirmar} disabled={confirmando}>
              {confirmando
                ? <ActivityIndicator color={colores.sobreBordo} />
                : <Text style={estilos.textoBotonPrimario}>Confirmar itinerario</Text>}
            </Pressable>
          </>
        )}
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

function Traslado({ traslado }) {
  const aPie = traslado.modo === "A pie";
  return (
    <View style={estilos.traslado}>
      <MaterialCommunityIcons name={aPie ? "walk" : "car"} size={14} color={colores.textoClaro} />
      <Text style={estilos.textoTraslado}>
        {traslado.minutos} min · {distancia(traslado.km)}{aPie ? "" : ` · ${traslado.modo.toLowerCase()}`}
      </Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  votos: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 6 },
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { paddingHorizontal: 24, paddingTop: 12, paddingBottom: 24 },
  encabezado: { flexDirection: "row", alignItems: "center", marginBottom: 18 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },

  aviso: {
    flexDirection: "row", alignItems: "center", gap: 8, padding: 12, borderRadius: 14, marginBottom: 14,
    backgroundColor: tono("#f1dfb9"), borderWidth: 1, borderColor: tono("#d9bb85"),
  },
  textoAviso: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, color: tono("#6b4a1c") },
  exito: {
    flexDirection: "row", alignItems: "center", gap: 8, padding: 12, borderRadius: 14, marginBottom: 14,
    backgroundColor: colores.bordo,
  },
  textoExito: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.sobreBordo },

  resumen: { flexDirection: "row", gap: 8 },
  dato: {
    flex: 1, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
    paddingHorizontal: 12, paddingVertical: 10,
  },
  filaDato: { flexDirection: "row", alignItems: "center", gap: 6 },
  valorDato: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  detalleDato: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 6 },

  dias: { gap: 8, marginTop: 12, flexGrow: 1 },
  pestana: {
    minWidth: 100, height: 48, borderRadius: 14, alignItems: "center", justifyContent: "center",
    backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde,
  },
  pestanaActiva: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoPestana: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  fechaPestana: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.textoSuave, marginTop: 2 },

  tituloDia: { fontFamily: fuentes.titulo, fontSize: 17, color: colores.texto, marginTop: 20, marginBottom: 12 },
  ayuda: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: -6, marginBottom: 12 },
  agregar: {
    flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, height: 48, marginTop: 16, marginLeft: 24,
    borderRadius: 14, borderWidth: 1.5, borderStyle: "dashed", borderColor: colores.bordo,
  },
  textoAgregar: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.bordo },
  estado: { alignSelf: "flex-start", marginTop: 6 },
  
  filaActividad: { flexDirection: "row" },
  riel: { width: 24, alignItems: "flex-start" },
  linea: { position: "absolute", left: 4, top: 22, bottom: -40, width: 1.5, backgroundColor: colores.pista },
  punto: { width: 10, height: 10, borderRadius: 5, backgroundColor: colores.bordo, marginTop: 18 },
  tarjeta: {
    flex: 1, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
    paddingHorizontal: 14, paddingVertical: 10,
  },
  horario: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.textoSuave },
  nombre: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto, marginTop: 3 },
  descripcion: { fontFamily: fuentes.normal, fontSize: 12.5, lineHeight: 18, color: colores.textoSuave, marginTop: 3 },
  gastos: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 14, marginBottom: 16, borderRadius: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  textoGastos: { flex: 1, fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  cancelado: { flexDirection: "row", alignItems: "center", gap: 8, padding: 14, borderRadius: 16, backgroundColor: tono("#f3dcd6"), marginBottom: 14 },
  textoCancelado: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.error },
  promo: {
    flexDirection: "row", alignItems: "center", gap: 6, alignSelf: "flex-start", maxWidth: "100%",
    marginTop: 8, paddingHorizontal: 10, paddingVertical: 5, borderRadius: 12, backgroundColor: colores.bordo,
  },
  textoPromo: { flexShrink: 1, fontFamily: fuentes.negrita, fontSize: 12, color: colores.sobreBordo },
  traslado: { flexDirection: "row", alignItems: "center", gap: 5, marginLeft: 30, marginVertical: 8 },
  textoTraslado: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.textoClaro },

  pie: {
    flexDirection: "row", gap: 12, paddingHorizontal: 24, paddingTop: 14, paddingBottom: 28,
    borderTopWidth: 1, borderTopColor: colores.borde,
  },
  botonContorno: {
    height: 52, paddingHorizontal: 34, borderRadius: 26, borderWidth: 1.5, borderColor: colores.bordo,
    alignItems: "center", justifyContent: "center",
  },
  textoBotonContorno: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.bordo },
  botonPrimario: {
    height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoBotonPrimario: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
});