export function periodoPlan(duracion) {
  if (duracion === 30) return "Mensual";
  if (duracion === 365) return "Anual";
  return `${duracion} días`;
}

export function precioPlan(valor) {
  return `US$ ${Number(valor).toLocaleString("es-AR", { maximumFractionDigits: 2 })}`;
}

export function hora(fecha) {
  return new Date(fecha).toLocaleTimeString("es-AR", { hour: "2-digit", minute: "2-digit", hour12: false });
}

export function haceCuanto(fecha) {
  const momento = new Date(fecha);
  const minutos = Math.floor((Date.now() - momento.getTime()) / 60000);
  if (minutos < 60) return `Hace ${Math.max(minutos, 1)} min`;
  if (minutos < 24 * 60) return `Hace ${Math.floor(minutos / 60)} h`;
  if (minutos < 48 * 60) return "Ayer";
  return momento.toLocaleDateString("es-AR", { day: "2-digit", month: "2-digit", year: "numeric" });
}

export function cuandoRecibida(fecha) {
  const momento = new Date(fecha);
  const hoy = new Date();
  if (momento.toDateString() === hoy.toDateString()) return `Recibida hoy a las ${hora(fecha)}`;
  return `Recibida el ${momento.toLocaleDateString("es-AR", { day: "2-digit", month: "2-digit", year: "numeric" })} a las ${hora(fecha)}`;
}