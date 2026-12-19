import { Alert, Platform } from "react-native";

// Alert.alert no funciona en el navegador: ahí se usa el cartel del navegador
export function avisar(titulo, mensaje) {
  if (Platform.OS === "web") {
    window.alert(`${titulo}\n\n${mensaje}`);
  } else {
    Alert.alert(titulo, mensaje);
  }
}


let mostrarAviso = null;

export function registrarAviso(funcion) {
  mostrarAviso = funcion;
}

export function avisarExito(titulo, mensaje) {
  if (mostrarAviso) {
    mostrarAviso({ titulo, mensaje, id: Date.now() });
  } else {
    avisar(titulo, mensaje);
  }
}