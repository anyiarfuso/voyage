import { Component } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import { colores, fuentes } from "../tema";

export default class PantallaError extends Component {
  constructor(props) {
    super(props);
    this.state = { error: null };
  }

  static getDerivedStateFromError(error) {
    return { error };
  }

  componentDidCatch(error, info) {
    console.error("Error en la pantalla", this.props.clave, error, info?.componentStack);
  }

  componentDidUpdate(anteriores) {
    if (this.state.error && anteriores.clave !== this.props.clave) {
      this.setState({ error: null });
    }
  }

  reintentar = () => {
    this.setState({ error: null });
  };

  irAlInicio = () => {
    this.setState({ error: null });
    this.props.onInicio();
  };

  render() {
    if (!this.state.error) return this.props.children;
    return (
      <View style={estilos.fondo}>
        <View style={estilos.tarjeta}>
          <View style={estilos.icono}>
            <Feather name="compass" size={30} color={colores.bordo} />
          </View>
          <Text style={estilos.titulo} accessibilityRole="header">Algo salió mal</Text>
          <Text style={estilos.texto}>Tuvimos un problema al mostrar esta pantalla. Tus datos están a salvo.</Text>
          <Pressable accessibilityRole="button" style={estilos.principal} onPress={this.reintentar}>
            <Feather name="rotate-cw" size={16} color={colores.sobreBordo} />
            <Text style={estilos.textoPrincipal}>Volver a intentar</Text>
          </Pressable>
          <Pressable accessibilityRole="button" style={estilos.secundario} onPress={this.irAlInicio}>
            <Feather name="home" size={16} color={colores.bordo} />
            <Text style={estilos.textoSecundario}>Ir al inicio</Text>
          </Pressable>
        </View>
      </View>
    );
  }
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: colores.fondo, justifyContent: "center", alignItems: "center", padding: 24 },
  tarjeta: { width: "100%", maxWidth: 380, backgroundColor: colores.tarjeta, borderRadius: 20, borderWidth: 1, borderColor: colores.borde, padding: 28, alignItems: "center" },
  icono: { width: 64, height: 64, borderRadius: 32, backgroundColor: colores.segmento, justifyContent: "center", alignItems: "center", marginBottom: 16 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.texto, marginBottom: 8, textAlign: "center" },
  texto: { fontFamily: fuentes.normal, fontSize: 14, lineHeight: 20, color: colores.textoSuave, textAlign: "center", marginBottom: 24 },
  principal: { flexDirection: "row", gap: 8, width: "100%", height: 48, borderRadius: 12, backgroundColor: colores.bordo, justifyContent: "center", alignItems: "center", marginBottom: 10 },
  textoPrincipal: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
  secundario: { flexDirection: "row", gap: 8, width: "100%", height: 48, borderRadius: 12, borderWidth: 1.5, borderColor: colores.bordo, justifyContent: "center", alignItems: "center" },
  textoSecundario: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.bordo },
});