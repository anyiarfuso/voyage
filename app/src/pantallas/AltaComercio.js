import { useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import BarraComercio from "../componentes/BarraComercio";
import { solicitarAltaComercial } from "../api";
import { avisarInfo } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const CONDICIONES_IVA = ["Responsable inscripto", "Monotributista", "Exento"];
const INCLUYE = [
  "Ficha del local en el mapa",
  "Sugerencia en itinerarios compatibles",
  "Promociones con códigos de descuento",
  "Panel de métricas: vistas, clics y canjes",
];

function periodo(duracion) {
  if (duracion === 30) return { nombre: "Mensual", detalle: "por mes", renovacion: "cada mes" };
  if (duracion === 365) return { nombre: "Anual", detalle: "por año", renovacion: "cada año" };
  return { nombre: `${duracion} días`, detalle: `cada ${duracion} días`, renovacion: `cada ${duracion} días` };
}

function direccionCompleta(local) {
  const direccion = local.direccion_fisica || "";
  if (!local.nombre_ciudad || direccion.includes(local.nombre_ciudad)) {
    return direccion;
  }
  return [direccion, local.nombre_ciudad].filter(Boolean).join(", ");
}

function precio(valor) {
  return `US$ ${Number(valor).toLocaleString("es-AR", { maximumFractionDigits: 2 })}`;
}

function Campo({ etiqueta, ancho, icono, ...props }) {
  return (
    <View style={{ width: ancho, maxWidth: "100%", flexShrink: 1, flexGrow: 1 }}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <View style={estilos.campo}>
        {icono && <Feather name={icono} size={16} color={colores.textoSuave} />}
        <TextInput accessibilityLabel={etiqueta} style={estilos.entrada} placeholderTextColor={colores.textoClaro} autoCorrect={false} {...props} />
      </View>
    </View>
  );
}

function Desplegable({ etiqueta, ancho, valor, opciones, abierto, onAbrir, onElegir, placeholder }) {
  return (
    <View style={[{ width: ancho, maxWidth: "100%", flexShrink: 1, flexGrow: 1 }, abierto && { zIndex: 10 }]}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <Pressable accessibilityRole="button" style={[estilos.campo, abierto && estilos.campoAbierto]} onPress={onAbrir}>
        <Text style={[estilos.entrada, !valor && { color: colores.textoClaro }]} numberOfLines={1}>
          {valor ? valor.texto : placeholder}
        </Text>
        <Feather name={abierto ? "chevron-up" : "chevron-down"} size={18} color={colores.textoSuave} />
      </Pressable>
      {abierto && (
        <View style={estilos.lista}>
          {opciones.map((opcion) => {
            const elegida = valor?.id === opcion.id;
            return (
              <Pressable accessibilityRole="button" key={opcion.id} style={[estilos.opcion, elegida && estilos.opcionElegida]} onPress={() => onElegir(opcion)}>
                <Text style={[estilos.textoOpcion, elegida && estilos.textoOpcionElegida]}>{opcion.texto}</Text>
                {elegida && <Feather name="check" size={16} color={colores.bordo} />}
              </Pressable>
            );
          })}
        </View>
      )}
    </View>
  );
}

export default function AltaComercio({ token, nombre, formulario, onCambiarLocal, onEnviada, onSesionVencida }) {
  const { local, categorias_comerciales: categorias, planes_comerciales: planes } = formulario;
  const [datos, setDatos] = useState({
    razon_social: "", cuit: "", domicilio_fiscal: "", mail_facturacion: "", telefono: "",
  });
  const [categoria, setCategoria] = useState(null);
  const [condicionIva, setCondicionIva] = useState(null);
  const [plan, setPlan] = useState(planes[0] || null);
  const [acepta, setAcepta] = useState(false);
  const [abierto, setAbierto] = useState(null);
  const [error, setError] = useState(null);
  const [enviando, setEnviando] = useState(false);

  function cambiar(campo) {
    return (valor) => setDatos({ ...datos, [campo]: valor });
  }

  async function pagar() {
    setAbierto(null);
    const faltantes = [];
    if (!categoria) faltantes.push("Categoría comercial");
    if (!condicionIva) faltantes.push("Condición frente al IVA");
    if (!plan) faltantes.push("Plan");
    if (faltantes.length) {
      setError({ codigo: "2.c", mensaje: "Datos obligatorios incompletos", opciones: faltantes });
      return;
    }
    setError(null);
    setEnviando(true);
    try {
      const respuesta = await solicitarAltaComercial({
        id_poi: local.id_poi,
        ...datos,
        condicion_iva: condicionIva.id,
        id_categoria_com: categoria.id,
        id_plan: plan.id_plan,
        acepta_contrato: acepta,
      }, token);
      onEnviada(respuesta);
      return;
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      setError(e);
    }
    setEnviando(false);
  }

  const datosPlan = plan ? periodo(plan.duracion) : null;

  return (
    <ScrollView contentContainerStyle={estilos.pagina} keyboardShouldPersistTaps="handled">
      <BarraComercio nombre={nombre} paso={2} />
      <View style={estilos.cuerpo}>
        <View style={estilos.izquierda}>
          <Text style={estilos.tituloSeccion}>Datos del comercio</Text>

          <View style={estilos.localElegido}>
            <Feather name="map-pin" size={20} color={colores.bordo} />
            <View style={{ flex: 1 }}>
              <Text style={estilos.nombreLocal}>{local.nombre}</Text>
              <Text style={estilos.direccion}>{direccionCompleta(local)}</Text>
            </View>
            <Pressable accessibilityRole="button" onPress={onCambiarLocal} hitSlop={10}>
              <Text style={estilos.enlace}>Cambiar</Text>
            </Pressable>
          </View>

          <Campo etiqueta="Razón social" ancho={552} value={datos.razon_social} onChangeText={cambiar("razon_social")} maxLength={150} />

          <View style={[estilos.fila, { zIndex: 3 }]}>
            <Campo etiqueta="CUIT" ancho={268} value={datos.cuit} onChangeText={cambiar("cuit")} maxLength={13} placeholder="30-12345678-9" keyboardType="numeric" />
            <Desplegable
              etiqueta="Categoría comercial"
              ancho={268}
              valor={categoria}
              placeholder="Elegí una categoría"
              opciones={categorias.map((c) => ({ id: c.id_categoria_com, texto: c.nombre_categoria_com }))}
              abierto={abierto === "categoria"}
              onAbrir={() => setAbierto(abierto === "categoria" ? null : "categoria")}
              onElegir={(opcion) => { setCategoria(opcion); setAbierto(null); }}
            />
          </View>

          <View style={[estilos.fila, { zIndex: 2 }]}>
            <Desplegable
              etiqueta="Condición frente al IVA"
              ancho={268}
              valor={condicionIva}
              placeholder="Elegí una opción"
              opciones={CONDICIONES_IVA.map((c) => ({ id: c, texto: c }))}
              abierto={abierto === "iva"}
              onAbrir={() => setAbierto(abierto === "iva" ? null : "iva")}
              onElegir={(opcion) => { setCondicionIva(opcion); setAbierto(null); }}
            />
            <Campo
              etiqueta="Correo para facturas"
              ancho={268}
              icono="mail"
              value={datos.mail_facturacion}
              onChangeText={cambiar("mail_facturacion")}
              maxLength={100}
              keyboardType="email-address"
              autoCapitalize="none"
            />
          </View>

          <View style={estilos.fila}>
            <Campo etiqueta="Teléfono" ancho={268} icono="phone" value={datos.telefono} onChangeText={cambiar("telefono")} maxLength={30} keyboardType="phone-pad" />
          </View>

          <Campo etiqueta="Domicilio fiscal" ancho={552} icono="home" value={datos.domicilio_fiscal} onChangeText={cambiar("domicilio_fiscal")} maxLength={200} />

          <View style={estilos.filaContrato}>
            <Pressable accessibilityRole="button" style={estilos.contrato} onPress={() => setAcepta(!acepta)}>
              <View style={[estilos.casilla, acepta && estilos.casillaMarcada]}>
                {acepta && <Feather name="check" size={14} color={colores.sobreBordo} />}
              </View>
              <Text style={estilos.textoContrato}>Acepto el contrato comercial de Vyntex</Text>
            </Pressable>
            <Pressable accessibilityRole="button" onPress={() => avisarInfo("Contrato comercial", "Ver el contrato es otra pantalla y todavía no está programada.")} hitSlop={10}>
              <Text style={estilos.enlace}>Leer contrato</Text>
            </Pressable>
          </View>

          <View style={estilos.nota}>
            <Feather name="info" size={16} color={colores.textoSuave} />
            <Text style={estilos.textoNota}>
              Un administrador de Vyntex revisa los datos antes de habilitar tu panel. Si la solicitud se rechaza, te reintegramos el pago.
            </Text>
          </View>

          {error && (
            <View style={estilos.error}>
              <View style={estilos.filaError}>
                <Feather name="alert-triangle" size={18} color={colores.error} />
                <Text style={estilos.textoError}>{error.mensaje}</Text>
              </View>
              {Array.isArray(error.opciones) && error.opciones.length > 0 && (
                <Text style={estilos.detalleError}>Falta: {error.opciones.join(", ")}</Text>
              )}
            </View>
          )}
        </View>

        <View style={estilos.derecha}>
          <Text style={estilos.tituloSeccion}>{plan ? plan.nombre : "Plan"}</Text>
          {planes.map((p) => {
            const elegido = plan?.id_plan === p.id_plan;
            const datosP = periodo(p.duracion);
            return (
              <Pressable accessibilityRole="button" key={p.id_plan} style={[estilos.plan, elegido && estilos.planElegido]} onPress={() => setPlan(p)}>
                <View style={[estilos.radio, elegido && estilos.radioElegido]}>
                  {elegido && <View style={estilos.puntoRadio} />}
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={estilos.nombrePlan}>{datosP.nombre}</Text>
                  <Text style={estilos.detallePlan}>{datosP.detalle}</Text>
                </View>
                <Text style={estilos.precioPlan}>{precio(p.precio)}</Text>
              </Pressable>
            );
          })}

          <Text style={[estilos.etiqueta, { marginTop: 18 }]}>Incluye</Text>
          {INCLUYE.map((item) => (
            <View key={item} style={estilos.itemIncluye}>
              <Feather name="check" size={16} color={colores.bordo} />
              <Text style={estilos.textoIncluye}>{item}</Text>
            </View>
          ))}

          <View style={estilos.separador} />
          <View style={estilos.total}>
            <Text style={estilos.textoTotal}>Total hoy</Text>
            <Text style={estilos.importeTotal}>{plan ? precio(plan.precio) : "-"}</Text>
          </View>

          <Pressable accessibilityRole="button" style={[estilos.botonPrimario, enviando && { opacity: 0.7 }]} onPress={pagar} disabled={enviando}>
            {enviando ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoPrimario}>Pagar con Mercado Pago</Text>}
          </Pressable>
          {datosPlan && <Text style={estilos.renovacion}>Se renueva {datosPlan.renovacion} hasta que lo canceles.</Text>}
        </View>
      </View>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  pagina: { flexGrow: 1, backgroundColor: colores.fondo, paddingBottom: 48 },
  cuerpo: { flexDirection: "row", flexWrap: "wrap", justifyContent: "center", alignItems: "flex-start", gap: 68, rowGap: 32, paddingHorizontal: 16 },
  izquierda: { width: 552, maxWidth: "100%" },
  derecha: {
    width: 372, maxWidth: "100%", padding: 24, backgroundColor: colores.tarjeta, borderRadius: 20, borderWidth: 1, borderColor: colores.borde,
  },
  tituloSeccion: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto, marginBottom: 14 },
  localElegido: {
    flexDirection: "row", alignItems: "center", gap: 14, height: 62, paddingHorizontal: 16, marginBottom: 18,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  nombreLocal: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  direccion: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 2 },
  enlace: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo, textDecorationLine: "underline" },
  fila: { flexDirection: "row", flexWrap: "wrap", columnGap: 16 },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 10, height: 46, paddingHorizontal: 14, marginBottom: 14,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 12,
  },
  campoAbierto: { borderColor: colores.bordo },
  entrada: { flex: 1, minWidth: 0, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  lista: {
    position: "absolute", top: 72, left: 0, right: 0, paddingVertical: 6, borderRadius: 14,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
    shadowColor: "#000", shadowOpacity: 0.15, shadowRadius: 12, shadowOffset: { width: 0, height: 4 }, elevation: 6,
  },
  opcion: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", height: 44, paddingHorizontal: 16 },
  opcionElegida: { backgroundColor: colores.segmento },
  textoOpcion: { fontFamily: fuentes.normal, fontSize: 15, color: colores.texto },
  textoOpcionElegida: { fontFamily: fuentes.negrita, color: colores.bordo },
  filaContrato: { flexDirection: "row", flexWrap: "wrap", gap: 12, alignItems: "center", justifyContent: "space-between", marginTop: 4, marginBottom: 14 },
  contrato: { flexDirection: "row", alignItems: "center", gap: 12 },
  casilla: {
    width: 22, height: 22, borderRadius: 6, borderWidth: 2, borderColor: colores.bordo,
    alignItems: "center", justifyContent: "center",
  },
  casillaMarcada: { backgroundColor: colores.bordo },
  textoContrato: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  nota: {
    flexDirection: "row", gap: 10, padding: 14, borderRadius: 14, backgroundColor: colores.segmento, marginBottom: 14,
  },
  textoNota: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, lineHeight: 18, color: colores.textoSuave },
  error: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, gap: 8 },
  filaError: { flexDirection: "row", alignItems: "center", gap: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  detalleError: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginLeft: 30 },
  plan: {
    flexDirection: "row", alignItems: "center", gap: 14, height: 72, paddingHorizontal: 16, marginBottom: 10,
    backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  planElegido: { borderColor: colores.bordo, borderWidth: 2 },
  radio: {
    width: 20, height: 20, borderRadius: 10, borderWidth: 2, borderColor: colores.borde,
    alignItems: "center", justifyContent: "center",
  },
  radioElegido: { borderColor: colores.bordo },
  puntoRadio: { width: 10, height: 10, borderRadius: 5, backgroundColor: colores.bordo },
  nombrePlan: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.texto },
  detallePlan: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 2 },
  precioPlan: { fontFamily: fuentes.titulo, fontSize: 18, color: colores.texto },
  itemIncluye: { flexDirection: "row", alignItems: "center", gap: 10, marginBottom: 10 },
  textoIncluye: { fontFamily: fuentes.normal, fontSize: 14, color: colores.texto },
  separador: { height: 1, backgroundColor: colores.borde, marginVertical: 16 },
  total: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 18 },
  textoTotal: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  importeTotal: { fontFamily: fuentes.titulo, fontSize: 24, color: colores.texto },
  botonPrimario: { height: 50, borderRadius: 25, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  renovacion: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, textAlign: "center", marginTop: 10 },
});