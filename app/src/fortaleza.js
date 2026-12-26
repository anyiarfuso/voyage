const MAS_USADAS = [
  "123456", "1234567", "12345678", "123456789", "1234567890", "111111", "000000", "123123", "654321", "112233",
  "password", "passw0rd", "contraseña", "contrasena", "clave", "secreto", "qwerty", "qwertyuiop", "asdfgh", "asdfghjkl",
  "zxcvbnm", "abc123", "abcdef", "abcd1234", "iloveyou", "teamo", "admin", "administrador", "welcome", "bienvenido",
  "letmein", "monkey", "dragon", "master", "football", "futbol", "baseball", "superman", "batman", "princess",
  "princesa", "sunshine", "shadow", "michael", "charlie", "argentina", "rosario", "buenosaires", "boca", "bocajuniors",
  "river", "riverplate", "newells", "central", "racing", "independiente", "sanlorenzo", "messi", "maradona", "mama",
  "papa", "hola", "holahola", "amor", "familia", "voyage", "viaje", "viajes", "verano", "invierno",
  "mariposa", "estrella", "tequiero", "pokemon", "starwars", "google", "facebook", "instagram", "netflix", "summer",
];

const SECUENCIAS = ["0123456789", "abcdefghijklmnopqrstuvwxyz", "qwertyuiop", "asdfghjkl", "zxcvbnm"];

function sinAcentos(texto) {
  return texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

function tieneSecuencia(texto) {
  const t = sinAcentos(texto);
  for (let i = 0; i + 4 <= t.length; i += 1) {
    const tramo = t.slice(i, i + 4);
    const invertido = tramo.split("").reverse().join("");
    if (SECUENCIAS.some((s) => s.includes(tramo) || s.includes(invertido))) return true;
  }
  return false;
}

export function evaluarContrasenia(contrasenia, datosPersonales = []) {
  if (!contrasenia) return null;
  const base = sinAcentos(contrasenia);
  const nucleo = base.replace(/^[^a-zñ]+|[^a-zñ]+$/g, "");
  if (MAS_USADAS.includes(base) || (nucleo.length >= 4 && MAS_USADAS.includes(nucleo))) {
    return { nivel: 0, texto: "Muy fácil", consejo: "Es una de las contraseñas más usadas: es lo primero que se prueba para entrar a una cuenta." };
  }
  const personales = datosPersonales
    .flatMap((d) => sinAcentos(d || "").split(/[\s@._-]+/))
    .filter((p) => p.length >= 3);
  if (personales.some((p) => base.includes(p))) {
    return { nivel: 1, texto: "Débil", consejo: "Tiene tu nombre o tu mail: es fácil de adivinar para quien te conoce." };
  }
  const tipos = [/[a-zñáéíóú]/, /[A-ZÑÁÉÍÓÚ]/, /[0-9]/, /[^A-Za-z0-9ñÑáéíóúÁÉÍÓÚ]/].filter((r) => r.test(contrasenia)).length;
  const largo = contrasenia.length >= 14 ? 3 : contrasenia.length >= 12 ? 2 : contrasenia.length >= 10 ? 1 : 0;
  const repetidos = /(.)\1\1/.test(contrasenia);
  const secuencia = tieneSecuencia(contrasenia);
  const puntaje = largo + (tipos - 1) - (repetidos ? 1 : 0) - (secuencia ? 1 : 0);
  let consejo = null;
  if (secuencia) consejo = "Evitá secuencias como 1234, abcd o qwer.";
  else if (repetidos) consejo = "Evitá repetir el mismo carácter varias veces seguidas.";
  else if (contrasenia.length < 12) consejo = "Sumale más caracteres: la longitud es lo que más la hace difícil de adivinar.";
  else if (tipos < 4) consejo = "Podés agregar un símbolo como ! # o $ para hacerla todavía más fuerte.";
  if (puntaje <= 1) return { nivel: 1, texto: "Débil", consejo };
  if (puntaje <= 3) return { nivel: 2, texto: "Media", consejo };
  return { nivel: 3, texto: "Fuerte", consejo };
}