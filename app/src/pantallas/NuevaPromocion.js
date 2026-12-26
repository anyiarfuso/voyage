import { createElement, useEffect, useState } from "react";
import { ActivityIndicator, Platform, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import MarcoComercio from "../componentes/MarcoComercio";
import { obtenerFormularioPromocion, publicarPromocion } from "../api";
import { avisarExito } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const VACIA = {
  titulo: "", descripcion: "", porcentaje: null, otroPorcentaje: "", dias: [],
  monto: "", compraMinima: "", desde: "", hasta: "", cantidad: "",
};

const ABREVIATURAS = { Lunes: "lun", Martes: "mar", "Miércoles": "mié", Jueves: "jue", Viernes: "vie", "Sábado": "sáb", Domingo: "dom" };

function numero(texto) {
  const limpio = String(texto).replace(/\./g, "").replace(",", ".").trim();
  return limpio === "" || isNaN(Number(limpio)) ? null : Number(limpio);
}

function pesos(valor) {
  return `$ ${Number(valor).toLocaleString("es-AR")}`;
}

function diaMes(iso) {
  if (!iso) return "--/--";
  const [, mes, dia] = iso.split("-");
  return `${dia}/${mes}`;
}

function Campo({ etiqueta, ancho, prefijo, ...props }) {
  return (
    <View style={{ width: ancho, maxWidth: "100%", flexShrink: 1, flexGrow: 1 }}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <View style={estilos.campo}>
        {prefijo && <Text style={estilos.prefijo}>{prefijo}</Text>}
        <TextInput accessibilityLabel={etiqueta} style={estilos.entrada} placeholderTextColor={colores.textoClaro} {...props} />
      </View>
    </View>
  );
}

function CampoFecha({ etiqueta, valor, onCambiar }) {
  return (
    <View style={{ width: 300, maxWidth: "100%", flexShrink: 1, flexGrow: 1 }}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <View style={estilos.campo}>
        <Feather name="calendar" size={16} color={colores.textoSuave} />
        {Platform.OS === "web"
          ? createElement("input", {
            type: "date",
            "aria-label": etiqueta,
            value: valor,
            onChange: (e) => onCambiar(e.target.value),
            style: { flex: 1, marginLeft: 10, border: "none", outline: "none", background: "transparent", fontSize: 15, color: colores.texto, fontFamily: "inherit" },
          })
          : <TextInput accessibilityLabel="AAAA-MM-DD" style={estilos.entrada} value={valor} onChangeText={onCambiar} placeholder="AAAA-MM-DD" />}
      </View>
    </View>
  );
}

function Chip({ texto, activo, onPress }) {
  return (
    <Pressable accessibilityRole="button" style={[estilos.chip, activo && estilos.chipActivo]} onPress={onPress}>
      <Text style={[estilos.textoChip, activo && estilos.textoChipActivo]}>{texto}</Text>
    </Pressable>
  );
}

export default function NuevaPromocion({ token, nombre, onSesionVencida, onIr }) {
  const [formulario, setFormulario] = useState(null);
  const [errorInicial, setErrorInicial] = useState(null);
  const [tipo, setTipo] = useState("Porcentaje");
  const [datos, setDatos] = useState(VACIA);
  const [error, setError] = useState(null);
  const [publicando, setPublicando] = useState(false);

  useEffect(() => {
    obtenerFormularioPromocion(token)
      .then(setFormulario)
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setErrorInicial(e)));
  }, []);

  function cambiar(campo) {
    return (valor) => {
      setDatos({ ...datos, [campo]: valor });
      setError(null);
    };
  }

  function alternarDia(dia) {
    setDatos({ ...datos, dias: datos.dias.includes(dia) ? datos.dias.filter((d) => d !== dia) : [...datos.dias, dia] });
  }

  function limpiar() {
    setDatos(VACIA);
    setError(null);
  }

  const porcentaje = datos.porcentaje === "Otro" ? numero(datos.otroPorcentaje) : datos.porcentaje;

  async function publicar() {
    setError(null);
    setPublicando(true);
    try {
      const respuesta = await publicarPromocion({
        tipo_beneficio: tipo,
        titulo_promo: datos.titulo,
        descripcion: datos.descripcion,
        porcentaje_descuento: tipo === "Porcentaje" ? porcentaje : null,
        dias_validos: tipo === "2x1" ? datos.dias : null,
        monto_descuento: tipo === "Monto fijo" ? numero(datos.monto) : null,
        compra_minima: tipo === "Monto fijo" ? numero(datos.compraMinima) : null,
        fecha_inicio: datos.desde || null,
        fecha_fin: datos.hasta || null,
        cantidad_max_canjes: numero(datos.cantidad),
      }, token);
      avisarExito(respuesta.titulo_promo, respuesta.mensaje);
      limpiar();
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      setError(e);
    }
    setPublicando(false);
  }

  if (!formulario) {
    return (
      <MarcoComercio nombre={nombre} actual="Promociones" onIr={onIr} token={token} onSesionVencida={onSesionVencida}>
        <Text style={estilos.migas}>Promociones</Text>
        <Text style={estilos.titulo} accessibilityRole="header">Nueva promoción</Text>
        {errorInicial ? (
          <View style={[estilos.error, { maxWidth: 652, marginTop: 24 }]}>
            <View style={estilos.filaError}>
              <Feather name="alert-triangle" size={18} color={colores.error} />
              <Text style={estilos.textoError}>{errorInicial.mensaje}</Text>
            </View>
            {Array.isArray(errorInicial.opciones) && <Text style={estilos.detalleError}>{errorInicial.opciones.join(". ")}</Text>}
          </View>
        ) : (
          <ActivityIndicator style={{ margin: 40 }} color={colores.bordo} />
        )}
      </MarcoComercio>
    );
  }

  const dias = formulario.dias.filter((d) => datos.dias.includes(d));
  const abreviados = dias.map((d) => ABREVIATURAS[d]);
  const seguidos = dias.every((d, i) => i === 0 || formulario.dias.indexOf(d) === formulario.dias.indexOf(dias[i - 1]) + 1);
  const textoDias = dias.length === 0 ? null
    : dias.length === 1 ? abreviados[0]
      : dias.length === 2 ? abreviados.join(" y ")
        : seguidos ? `${abreviados[0]} a ${abreviados[abreviados.length - 1]}`
          : abreviados.join(", ");
  const insignia = tipo === "Porcentaje" ? (porcentaje ? `${porcentaje}%` : "–%") : tipo === "2x1" ? "2x1" : (numero(datos.monto) ? `$${numero(datos.monto).toLocaleString("es-AR")}` : "$");
  const detalle = tipo === "Monto fijo"
    ? `Compra mín. ${numero(datos.compraMinima) ? pesos(numero(datos.compraMinima)) : "-"}`
    : [formulario.nombre_local, textoDias].filter(Boolean).join(" · ");

  return (
    <MarcoComercio nombre={nombre} actual="Promociones" onIr={onIr}>
      <Text style={estilos.migas}>Promociones</Text>
      <Text style={estilos.titulo} accessibilityRole="header">Nueva promoción</Text>

      <View style={estilos.cuerpo}>
        <View style={estilos.formulario}>
          <Text style={estilos.etiqueta}>Tipo de beneficio</Text>
          <View style={estilos.selector}>
            {formulario.tipos_beneficio.map((t) => (
              <Pressable accessibilityRole="button" key={t} style={[estilos.opcion, tipo === t && estilos.opcionActiva]} onPress={() => { setTipo(t); setError(null); }}>
                <Text style={[estilos.textoOpcion, tipo === t && estilos.textoOpcionActiva]}>{t}</Text>
              </Pressable>
            ))}
          </View>

          <Campo etiqueta="Título" ancho={652} value={datos.titulo} onChangeText={cambiar("titulo")} maxLength={100}
            placeholder={tipo === "2x1" ? "2x1 en chocolate con churros" : tipo === "Monto fijo" ? "$ 5.000 off en tu almuerzo" : "20% off en tu cena"} />

          {tipo === "Monto fijo" && (
            <View style={estilos.fila}>
              <Campo etiqueta="Monto de descuento" ancho={300} prefijo="$" value={datos.monto} onChangeText={cambiar("monto")} keyboardType="numeric" placeholder="5.000" />
              <Campo etiqueta="Compra mínima" ancho={300} prefijo="$" value={datos.compraMinima} onChangeText={cambiar("compraMinima")} keyboardType="numeric" placeholder="20.000" />
            </View>
          )}

          <Campo
            etiqueta={tipo === "2x1" ? "Producto o servicio incluido" : "Descripción"}
            ancho={652}
            value={datos.descripcion}
            onChangeText={cambiar("descripcion")}
            maxLength={500}
            placeholder={tipo === "2x1" ? "Chocolate con 3 churros" : tipo === "Monto fijo" ? "Válido para el menú ejecutivo" : "Válido de lunes a jueves desde las 20 h"}
          />

          {tipo === "Porcentaje" && (
            <>
              <Text style={estilos.etiqueta}>Descuento</Text>
              <View style={estilos.chips}>
                {formulario.porcentajes_sugeridos.map((p) => (
                  <Chip key={p} texto={`${p}%`} activo={datos.porcentaje === p} onPress={() => setDatos({ ...datos, porcentaje: p })} />
                ))}
                <Chip texto="Otro" activo={datos.porcentaje === "Otro"} onPress={() => setDatos({ ...datos, porcentaje: "Otro" })} />
                {datos.porcentaje === "Otro" && (
                  <View style={estilos.otro}>
                    <TextInput accessibilityLabel="35" style={estilos.entrada} value={datos.otroPorcentaje} onChangeText={cambiar("otroPorcentaje")} keyboardType="numeric" placeholder="35" placeholderTextColor={colores.textoClaro} maxLength={5} />
                    <Text style={estilos.prefijo}>%</Text>
                  </View>
                )}
              </View>
            </>
          )}

          {tipo === "2x1" && (
            <>
              <Text style={estilos.etiqueta}>Días válidos</Text>
              <View style={estilos.chips}>
                {formulario.dias.map((d) => (
                  <Chip key={d} texto={d.slice(0, 3)} activo={datos.dias.includes(d)} onPress={() => alternarDia(d)} />
                ))}
              </View>
            </>
          )}

          <View style={estilos.fila}>
            <CampoFecha etiqueta="Desde" valor={datos.desde} onCambiar={cambiar("desde")} />
            <CampoFecha etiqueta="Hasta" valor={datos.hasta} onCambiar={cambiar("hasta")} />
          </View>

          <Campo etiqueta="Cantidad máxima de canjes" ancho={318} value={datos.cantidad} onChangeText={cambiar("cantidad")} keyboardType="numeric" placeholder="200" maxLength={7} />

          <View style={estilos.nota}>
            <Feather name="info" size={16} color={colores.textoSuave} />
            <Text style={estilos.textoNota}>Si la fecha de inicio es posterior a hoy, la promoción queda Programada.</Text>
          </View>

          {error && (
            <View style={estilos.error}>
              <View style={estilos.filaError}>
                <Feather name="alert-triangle" size={18} color={colores.error} />
                <Text style={estilos.textoError}>{error.mensaje}</Text>
              </View>
              {Array.isArray(error.opciones) && error.opciones.length > 0 && (
                <Text style={estilos.detalleError}>{error.codigo === "4.a" ? "Falta: " : ""}{error.opciones.join(", ")}</Text>
              )}
            </View>
          )}

          <View style={estilos.botones}>
            <Pressable accessibilityRole="button" style={estilos.botonSecundario} onPress={limpiar}>
              <Text style={estilos.textoSecundario}>Cancelar</Text>
            </Pressable>
            <Pressable accessibilityRole="button" style={[estilos.botonPrimario, publicando && { opacity: 0.7 }]} onPress={publicar} disabled={publicando}>
              {publicando ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoPrimario}>Publicar promoción</Text>}
            </Pressable>
          </View>
        </View>

        <View style={estilos.lateral}>
          <Text style={estilos.tituloPrevia}>Así la ven los viajeros</Text>
          <View style={estilos.previa}>
            <View style={estilos.insignia}>
              <Text style={[estilos.textoInsignia, insignia.length > 5 && { fontSize: 18 }]} numberOfLines={1}>{insignia}</Text>
            </View>
            <View style={{ flex: 1 }}>
              <Text style={estilos.tituloPromo} numberOfLines={1}>{datos.titulo || "Título de la promoción"}</Text>
              <Text style={estilos.detallePromo} numberOfLines={1}>{detalle}</Text>
              <View style={estilos.vence}>
                <Text style={estilos.textoVence}>Vence {diaMes(datos.hasta)}</Text>
              </View>
            </View>
          </View>
          <Text style={estilos.textoPrevia}>Aparece en el mapa, en tu ficha y en los itinerarios que pasan cerca de tu local.</Text>
        </View>
      </View>
    </MarcoComercio>
  );
}

const estilos = StyleSheet.create({
  migas: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto, marginTop: 4, marginBottom: 26 },
  cuerpo: { flexDirection: "row", flexWrap: "wrap", columnGap: 48, rowGap: 32, alignItems: "flex-start" },
  formulario: { width: 700, maxWidth: "100%", padding: 24, backgroundColor: colores.tarjeta, borderRadius: 20, borderWidth: 1, borderColor: colores.borde },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  selector: { flexDirection: "row", width: 420, maxWidth: "100%", padding: 3, borderRadius: 20, backgroundColor: colores.segmento, marginBottom: 16 },
  opcion: { flex: 1, height: 34, borderRadius: 17, alignItems: "center", justifyContent: "center" },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcion: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  textoOpcionActiva: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 8, height: 46, paddingHorizontal: 14, marginBottom: 14,
    backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde, borderRadius: 12,
  },
  prefijo: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.textoSuave },
  entrada: { flex: 1, minWidth: 0, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  fila: { flexDirection: "row", flexWrap: "wrap", columnGap: 16 },
  chips: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 8, marginBottom: 16 },
  chip: { minWidth: 62, height: 34, paddingHorizontal: 14, borderRadius: 17, borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center", backgroundColor: colores.fondo },
  chipActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  textoChip: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  textoChipActivo: { fontFamily: fuentes.negrita, color: colores.sobreBordo },
  otro: { flexDirection: "row", alignItems: "center", width: 90, height: 34, paddingHorizontal: 12, borderRadius: 17, borderWidth: 1, borderColor: colores.bordo, backgroundColor: colores.fondo },
  nota: { flexDirection: "row", alignItems: "center", gap: 10, marginBottom: 14 },
  textoNota: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  error: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, gap: 8, marginBottom: 14 },
  filaError: { flexDirection: "row", alignItems: "center", gap: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  detalleError: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginLeft: 30 },
  botones: { flexDirection: "row", justifyContent: "space-between", gap: 12, marginTop: 8 },
  botonSecundario: { width: 148, height: 44, borderRadius: 22, borderWidth: 1.5, borderColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoSecundario: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.bordo },
  botonPrimario: { width: 240, flexShrink: 1, height: 46, borderRadius: 23, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  lateral: { width: 344, maxWidth: "100%" },
  tituloPrevia: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto, marginBottom: 10 },
  previa: {
    flexDirection: "row", gap: 16, alignItems: "center", padding: 18, borderRadius: 20,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  insignia: { width: 96, height: 96, borderRadius: 16, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center", paddingHorizontal: 6 },
  textoInsignia: { fontFamily: fuentes.titulo, fontSize: 26, color: colores.sobreBordo },
  tituloPromo: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  detallePromo: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 4 },
  vence: { alignSelf: "flex-start", marginTop: 10, paddingHorizontal: 10, paddingVertical: 3, borderRadius: 10, backgroundColor: colores.segmento },
  textoVence: { fontFamily: fuentes.negrita, fontSize: 11.5, color: colores.textoSuave },
  textoPrevia: { fontFamily: fuentes.normal, fontSize: 13, lineHeight: 19, color: colores.textoSuave, marginTop: 14 },
});