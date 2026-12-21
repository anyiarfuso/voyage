import { useMemo } from "react";
import { View } from "react-native";
import QRCode from "qrcode";

export default function CodigoQR({ valor, tamanio = 200 }) {
  const modulos = useMemo(() => QRCode.create(valor, { errorCorrectionLevel: "M" }).modules, [valor]);
  const cantidad = modulos.size;
  const celda = Math.floor(tamanio / cantidad);
  const filas = [];
  for (let fila = 0; fila < cantidad; fila++) {
    const celdas = [];
    for (let columna = 0; columna < cantidad; columna++) {
      celdas.push(
        <View key={columna} style={{ width: celda, height: celda, backgroundColor: modulos.get(fila, columna) ? "#2a1314" : "#ffffff" }} />,
      );
    }
    filas.push(<View key={fila} style={{ flexDirection: "row" }}>{celdas}</View>);
  }
  return (
    <View style={{ alignSelf: "center", padding: celda * 3, backgroundColor: "#ffffff", borderRadius: 12 }}>
      {filas}
    </View>
  );
}