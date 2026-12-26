import { useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import FortalezaContrasenia from "../componentes/FortalezaContrasenia";
import { registrarUsuario } from "../api";
import { avisarInfo } from "../avisar";
import { colores, fuentes, tono } from "../tema";

const VERDE = tono("#3f6646");

function requisitosCumplidos(contrasenia) {
  return [
    contrasenia.length >= 8,
    /[A-ZÁÉÍÓÚÑ]/.test(contrasenia),
    /[0-9]/.test(contrasenia),
  ].filter(Boolean).length;
}

export default function RegistrarUsuario({ onVolver }) {
  const [esComercio, setEsComercio] = useState(false);
  const [nombre, setNombre] = useState("");
  const [apellido, setApellido] = useState("");
  const [mail, setMail] = useState("");
  const [telefono, setTelefono] = useState("");
  const [contrasenia, setContrasenia] = useState("");
  const [verContrasenia, setVerContrasenia] = useState(false);
  const [aceptaTerminos, setAceptaTerminos] = useState(false);
  const [error, setError] = useState(null);
  const [cargando, setCargando] = useState(false);
  const [mailEnviado, setMailEnviado] = useState(null);

  const cumplidos = requisitosCumplidos(contrasenia);

  async function continuar() {
    if (!nombre.trim() || !apellido.trim() || !mail.trim() || (esComercio && !telefono.trim())) {
      setError({ mensaje: "Completá todos los datos" });
      return;
    }
    setError(null);
    setCargando(true);
    try {
      const datos = {
        nombre_completo: `${nombre.trim()} ${apellido.trim()}`,
        mail,
        contrasenia,
        acepta_terminos: aceptaTerminos,
      };
      if (esComercio) {
        datos.telefono = telefono.trim();
      }
      const respuesta = await registrarUsuario(datos, esComercio);
      setContrasenia("");
      setMailEnviado(respuesta.mail);
    } catch (e) {
      setError(e);
    }
    setCargando(false);
  }

  if (mailEnviado) {
    return (
      <View style={estilos.enviado}>
        <View style={estilos.iconoEnviado}>
          <Feather name="mail" size={36} color={colores.bordo} />
        </View>
        <Text style={[estilos.titulo, { textAlign: "center" }]} accessibilityRole="header">Revisá tu correo</Text>
        <Text style={estilos.textoEnviado}>
          Te enviamos un enlace a <Text style={estilos.negrita}>{mailEnviado}</Text> para verificar tu cuenta. Vence en 24 horas.
        </Text>
        <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { alignSelf: "stretch", marginTop: 32 }]} onPress={onVolver}>
          <Text style={estilos.textoPrimario}>Volver a iniciar sesión</Text>
        </Pressable>
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <View>
          <Text style={estilos.tituloEncabezado}>{esComercio ? "Sumá tu comercio" : "Crear cuenta"}</Text>
          <Text style={estilos.paso}>Paso 1 de 2</Text>
        </View>
      </View>
      <View style={estilos.progreso}>
        <View style={estilos.progresoLleno} />
      </View>

      <View style={estilos.fila}>
        <View style={{ flex: 1 }}>
          <Text style={estilos.etiqueta}>Nombre</Text>
          <View style={estilos.campo}>
            <TextInput accessibilityLabel="Nombre" style={estilos.entrada} value={nombre} onChangeText={setNombre} maxLength={50} />
          </View>
        </View>
        <View style={{ flex: 1 }}>
          <Text style={estilos.etiqueta}>Apellido</Text>
          <View style={estilos.campo}>
            <TextInput accessibilityLabel="Apellido" style={estilos.entrada} value={apellido} onChangeText={setApellido} maxLength={49} />
          </View>
        </View>
      </View>

      <Text style={estilos.etiqueta}>Correo electrónico</Text>
      <View style={estilos.campo}>
        <Feather name="mail" size={18} color={colores.textoSuave} />
        <TextInput accessibilityLabel="Correo electrónico"
          style={estilos.entrada}
          value={mail}
          onChangeText={setMail}
          placeholder="tu@correo.com"
          placeholderTextColor={colores.textoClaro}
          keyboardType="email-address"
          autoCapitalize="none"
          autoCorrect={false}
          maxLength={100}
        />
      </View>

      {esComercio && (
        <>
          <Text style={estilos.etiqueta}>Teléfono</Text>
          <View style={estilos.campo}>
            <Feather name="phone" size={18} color={colores.textoSuave} />
            <TextInput accessibilityLabel="Teléfono"
              style={estilos.entrada}
              value={telefono}
              onChangeText={setTelefono}
              placeholder="341 555 1234"
              placeholderTextColor={colores.textoClaro}
              keyboardType="phone-pad"
              maxLength={30}
            />
          </View>
        </>
      )}

      <Text style={estilos.etiqueta}>Contraseña</Text>
      <View style={[estilos.campo, { marginBottom: 10 }]}>
        <Feather name="lock" size={18} color={colores.textoSuave} />
        <TextInput accessibilityLabel="Contraseña"
          style={estilos.entrada}
          value={contrasenia}
          onChangeText={setContrasenia}
          secureTextEntry={!verContrasenia}
          autoCapitalize="none"
          autoCorrect={false}
          maxLength={72}
        />
        <Pressable accessibilityRole="button" accessibilityLabel={verContrasenia ? "Ocultar contraseña" : "Mostrar contraseña"} onPress={() => setVerContrasenia(!verContrasenia)} hitSlop={10}>
          <Feather name={verContrasenia ? "eye-off" : "eye"} size={18} color={colores.textoSuave} />
        </Pressable>
      </View>
      <View style={estilos.barras}>
        {[0, 1, 2].map((i) => (
          <View key={i} style={[estilos.barra, i < cumplidos && { backgroundColor: cumplidos === 3 ? VERDE : colores.bordo }]} />
        ))}
      </View>
      <Text style={[estilos.fortaleza, cumplidos === 3 && { color: VERDE }]}>
        {cumplidos === 3 ? "Cumple los requisitos" : "Mínimo 8 caracteres, una mayúscula y un número"}
      <FortalezaContrasenia contrasenia={contrasenia} datosPersonales={[nombre, apellido, mail]} />
      </Text>

      <Pressable accessibilityRole="button" style={estilos.terminos} onPress={() => setAceptaTerminos(!aceptaTerminos)}>
        <View style={[estilos.casilla, aceptaTerminos && estilos.casillaMarcada]}>
          {aceptaTerminos && <Feather name="check" size={14} color={colores.sobreBordo} />}
        </View>
        <Text style={estilos.textoTerminos}>
          Acepto los Términos y Condiciones y la Política de Privacidad de Voyage.
        </Text>
      </Pressable>

      <View style={estilos.aviso}>
        <Feather name="info" size={18} color={colores.bordo} />
        <Text style={estilos.textoAviso}>Te enviaremos un correo para verificar tu cuenta.</Text>
      </View>

      {error && (
        <View style={estilos.error}>
          <View style={estilos.filaError}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={estilos.textoError}>{error.mensaje}</Text>
          </View>
          {error.codigo === "1.b" && (
            <Pressable accessibilityRole="button" onPress={() => avisarInfo("Recuperar contraseña", "Es otro caso de uso y todavía no está programado.")}>
              <Text style={estilos.accionError}>Recuperar contraseña</Text>
            </Pressable>
          )}
        </View>
      )}

      <Pressable accessibilityRole="button" style={[estilos.botonPrimario, cargando && { opacity: 0.7 }]} onPress={continuar} disabled={cargando}>
        {cargando ? (
          <ActivityIndicator color={colores.sobreBordo} />
        ) : (
          <Text style={estilos.textoPrimario}>Continuar</Text>
        )}
      </Pressable>

      <Pressable accessibilityRole="button" style={estilos.enlaceCentro} onPress={() => { setEsComercio(!esComercio); setError(null); }}>
        <Text style={estilos.enlace}>{esComercio ? "Soy viajero" : "Sumá tu comercio"}</Text>
      </Pressable>

      <Pressable accessibilityRole="button" style={estilos.enlaceCentro} onPress={onVolver}>
        <Text style={estilos.textoPie}>¿Ya tenés cuenta? <Text style={estilos.enlace}>Ingresá</Text></Text>
      </Pressable>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  tituloEncabezado: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  paso: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  progreso: { height: 4, borderRadius: 2, backgroundColor: colores.pista, marginTop: 16, marginBottom: 20 },
  progresoLleno: { width: "50%", height: 4, borderRadius: 2, backgroundColor: colores.bordo },
  fila: { flexDirection: "row", gap: 16 },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14, marginBottom: 16,
  },
  entrada: { flex: 1, minWidth: 0, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  barras: { flexDirection: "row", gap: 6 },
  barra: { flex: 1, height: 4, borderRadius: 2, backgroundColor: colores.pista },
  fortaleza: { fontFamily: fuentes.negrita, fontSize: 12, color: colores.textoSuave, marginTop: 6, marginBottom: 20 },
  terminos: { flexDirection: "row", gap: 12, marginBottom: 20 },
  casilla: {
    width: 22, height: 22, borderRadius: 5, borderWidth: 1.5, borderColor: colores.bordo,
    alignItems: "center", justifyContent: "center",
  },
  casillaMarcada: { backgroundColor: colores.bordo },
  textoTerminos: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, lineHeight: 19, color: colores.textoSuave },
  aviso: {
    flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: colores.segmento,
    borderRadius: 14, padding: 16, marginBottom: 20,
  },
  textoAviso: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, color: colores.texto },
  error: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginBottom: 20, gap: 8 },
  filaError: { flexDirection: "row", alignItems: "center", gap: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  accionError: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo, marginLeft: 30 },
  botonPrimario: {
    height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.sobreBordo },
  enlaceCentro: { alignItems: "center", marginTop: 18 },
  enlace: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
  textoPie: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  titulo: { fontFamily: fuentes.titulo, fontSize: 28, color: colores.texto },
  enviado: { flex: 1, paddingHorizontal: 24, alignItems: "center", justifyContent: "center" },
  iconoEnviado: {
    width: 80, height: 80, borderRadius: 40, backgroundColor: colores.tarjeta,
    alignItems: "center", justifyContent: "center", marginBottom: 24,
  },
  textoEnviado: {
    fontFamily: fuentes.normal, fontSize: 15, lineHeight: 22, color: colores.textoSuave, textAlign: "center", marginTop: 12,
  },
  negrita: { fontFamily: fuentes.negrita, color: colores.texto },
});