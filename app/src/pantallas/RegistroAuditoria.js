import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import MarcoAdmin from "../componentes/MarcoAdmin";
import AyudaPantalla from "../componentes/AyudaPantalla";
import Paginador from "../componentes/Paginador";

import { registroAuditoria } from "../api";
import { avisar } from "../avisar";
import { colores, fuentes } from "../tema";
import { useMedidas } from "../medidas";

const PERIODOS = [{ clave: "hoy", texto: "Hoy" }, { clave: "7d", texto: "7 días" }, { clave: "30d", texto: "30 días" }, { clave: "todo", texto: "Todo" }];
const ICONOS = {
  Accesos: "log-in",
  Solicitudes: "inbox",
  Mantenimiento: "tool",
  Respaldos: "database",
  Descargas: "download",
  Cuenta: "user",
  Sesiones: "monitor",
};

function Chip({ texto, activo, onPress }) {
  return (
    <Pressable accessibilityRole="button" accessibilityState={{ selected: activo }} style={[estilos.chip, activo && estilos.chipActivo]} onPress={onPress}>
      <Text style={[estilos.textoChip, activo && estilos.textoChipActivo]}>{texto}</Text>
    </Pressable>
  );
}

function Registro({ r }) {
  return (
    <View style={estilos.registro}>
      <View style={estilos.icono}>
        <Feather name={ICONOS[r.categoria] || "file-text"} size={16} color={colores.bordo} />
      </View>
      <View style={{ flex: 1 }}>
        <Text style={estilos.detalle}>{r.detalle}</Text>
        <Text style={estilos.pie}>{`${r.administrador} · ${r.fecha} · IP ${r.ip || "desconocida"}`}</Text>
      </View>
      <Text style={estilos.categoria}>{r.categoria}</Text>
    </View>
  );
}

export default function RegistroAuditoria({ token, nombre, pendientes, onIr, onSesionVencida }) {
  const [filtro, setFiltro] = useState({ periodo: "7d", categoria: null, administrador: null, pagina: 1 });
  const [datos, setDatos] = useState(null);
  const [cargando, setCargando] = useState(false);
  const { celular } = useMedidas();

  useEffect(() => {
    setCargando(true);
    registroAuditoria(filtro, token)
      .then(setDatos)
      .catch((e) => {
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else avisar("Registro de auditoría", e.mensaje);
      })
      .finally(() => setCargando(false));
  }, [filtro]);

  function cambiar(cambios) {
    setFiltro({ ...filtro, pagina: 1, ...cambios });
  }

  return (
    <MarcoAdmin nombre={nombre} actual="Registro de auditoría" pendientes={pendientes} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
      <View style={[estilos.cabecera, celular && { flexDirection: "column", alignItems: "flex-start" }]}>
        <View style={{ flexShrink: 1 }}>
          <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Registro de auditoría</Text>
            <AyudaPantalla tema="auditoria" />
          </View>
          <Text style={estilos.subtitulo}>Quién hizo qué y cuándo en la administración de Voyage</Text>
        </View>
        <View style={estilos.selector}>
          {PERIODOS.map((p) => (
            <Pressable key={p.clave} accessibilityRole="button" accessibilityState={{ selected: filtro.periodo === p.clave }}
              style={[estilos.opcion, filtro.periodo === p.clave && estilos.opcionActiva]} onPress={() => cambiar({ periodo: p.clave })}>
              <Text style={[estilos.textoOpcion, filtro.periodo === p.clave && estilos.textoOpcionActiva]}>{p.texto}</Text>
            </Pressable>
          ))}
        </View>
      </View>

      {!datos ? (
        <ActivityIndicator color={colores.bordo} style={{ marginTop: 60 }} />
      ) : (
        <>
          <View style={[estilos.integridad, { borderColor: datos.integro ? colores.verde : colores.error }]}>
            <Feather name={datos.integro ? "shield" : "alert-triangle"} size={18} color={datos.integro ? colores.verde : colores.error} />
            <Text style={[estilos.textoIntegridad, { color: datos.integro ? colores.verde : colores.error }]}>
              {datos.integro
                ? `Registro íntegro · se verificaron ${datos.cantidad.toLocaleString("es-AR")} registros`
                : `Alguien modificó o borró registros a mano en la base, a partir del ${datos.alterado_desde}`}
            </Text>
          </View>

          <View style={estilos.filtros}>
            <Chip texto="Todas" activo={!filtro.categoria} onPress={() => cambiar({ categoria: null })} />
            {datos.categorias.map((c) => (
              <Chip key={c} texto={c} activo={filtro.categoria === c} onPress={() => cambiar({ categoria: c })} />
            ))}
          </View>
          {datos.administradores.length > 1 && (
            <View style={estilos.filtros}>
              <Chip texto="Todos los administradores" activo={!filtro.administrador} onPress={() => cambiar({ administrador: null })} />
              {datos.administradores.map((a) => (
                <Chip key={a.id_usuario} texto={a.nombre} activo={filtro.administrador === a.id_usuario} onPress={() => cambiar({ administrador: a.id_usuario })} />
              ))}
            </View>
          )}

          <View style={[estilos.tarjeta, cargando && { opacity: 0.6 }]}>
            {datos.registros.length === 0 ? (
              <View style={estilos.vacio}>
                <Feather name="file-text" size={28} color={colores.textoClaro} />
                <Text style={estilos.textoVacio}>No hay movimientos con estos filtros</Text>
              </View>
            ) : (
              datos.registros.map((r) => <Registro key={r.id_registro} r={r} />)
            )}
          </View>
          <Paginador pagina={datos.pagina} paginas={datos.paginas} total={datos.total} porPagina={datos.por_pagina}
            onCambiar={(pagina) => setFiltro({ ...filtro, pagina })} />

          <View style={estilos.nota}>
            <Feather name="lock" size={14} color={colores.textoSuave} />
            <Text style={[estilos.pie, { flex: 1, marginTop: 0 }]}>
              Los registros no se pueden editar ni borrar desde Voyage. Cada uno guarda una huella SHA-256 encadenada con el anterior,
              así que si alguien los cambia directamente en la base, esta pantalla lo detecta.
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
  selector: { flexDirection: "row", gap: 4, padding: 4, borderRadius: 14, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  opcion: { paddingHorizontal: 14, height: 38, borderRadius: 10, alignItems: "center", justifyContent: "center" },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcion: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto },
  textoOpcionActiva: { color: colores.sobreBordo },
  integridad: { flexDirection: "row", alignItems: "center", gap: 10, padding: 14, borderRadius: 12, borderWidth: 1.5, backgroundColor: colores.tarjeta, marginBottom: 14 },
  textoIntegridad: { flex: 1, fontFamily: fuentes.negrita, fontSize: 14 },
  filtros: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginBottom: 12 },
  chip: { paddingHorizontal: 12, paddingVertical: 7, borderRadius: 20, borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta },
  chipActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoChip: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto },
  textoChipActivo: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  tarjeta: { borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, overflow: "hidden" },
  registro: { flexDirection: "row", alignItems: "center", gap: 14, paddingHorizontal: 18, paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: colores.borde },
  icono: { width: 36, height: 36, borderRadius: 10, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  detalle: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  pie: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 3 },
  categoria: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.textoSuave },
  vacio: { alignItems: "center", gap: 10, paddingVertical: 40 },
  textoVacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  nota: { flexDirection: "row", alignItems: "center", gap: 10, padding: 14, borderRadius: 12, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginTop: 14, marginBottom: 20 },
});