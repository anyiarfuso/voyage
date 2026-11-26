const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
               "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
const DIAS = ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"];

function partes(iso) {
  const [anio, mes, dia] = iso.split("-").map(Number);
  return { anio, mes, dia };
}

export function rangoDeFechas(inicioIso, finIso) {
  const ini = partes(inicioIso);
  const fin = partes(finIso);
  if (ini.mes === fin.mes) {
    return `${ini.dia} al ${fin.dia} de ${MESES[fin.mes - 1]}`;
  }
  return `${ini.dia} de ${MESES[ini.mes - 1]} al ${fin.dia} de ${MESES[fin.mes - 1]}`;
}

export function rangoCorto(inicioIso, finIso) {
  const ini = partes(inicioIso);
  const fin = partes(finIso);
  const mes = (m) => MESES[m - 1].slice(0, 3);
  if (ini.mes === fin.mes) {
    return `${ini.dia} – ${fin.dia} ${mes(fin.mes)}`;
  }
  return `${ini.dia} ${mes(ini.mes)} – ${fin.dia} ${mes(fin.mes)}`;
}


export function diaCorto(iso) {
  const { anio, mes, dia } = partes(iso);
  return `${DIAS[new Date(anio, mes - 1, dia).getDay()]} ${dia}`;
}

export function distancia(km) {
  if (km < 1) {
    return `${Math.round(km * 1000)} m`;
  }
  return `${String(Math.round(km * 10) / 10).replace(".", ",")} km`;
}