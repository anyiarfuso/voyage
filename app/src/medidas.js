import { useWindowDimensions } from "react-native";

export function useMedidas() {
  const { width } = useWindowDimensions();
  return { ancho: width, celular: width < 600, menuArriba: width < 900 };
}