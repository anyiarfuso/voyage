export const AYUDA = {
  panel: {
    titulo: "Panel general",
    secciones: [
      {
        pregunta: "¿Qué muestra esta pantalla?",
        respuesta: "Un resumen de cómo viene Voyage en el período elegido (hoy, semana, mes o fechas personalizadas): usuarios activos, suscriptores Premium, comercios, canjes e ingresos, comparados con el período anterior.",
      },
      {
        pregunta: "¿Cómo se calcula la proyección de ingresos?",
        respuesta: "Con una regresión lineal sobre los meses ya terminados (hacen falta al menos 3). La recta estima el mes siguiente y el rango es el valor estimado más y menos dos errores estándar, que equivale aproximadamente a un 95% de confianza. El R² indica qué tan bien se ajusta la recta: cuanto más cerca de 1, mejor.",
      },
      {
        pregunta: "¿Qué son los perfiles de viajeros?",
        respuesta: "Grupos armados con k-means según los intereses, el presupuesto, el ritmo de viaje y si viajan en grupo. Se prueban entre 2 y 5 grupos y se elige la cantidad con mejor puntaje silhouette, que mide qué tan separados quedan. Hacen falta al menos 6 viajeros con preferencias cargadas.",
      },
      {
        pregunta: "¿Qué es un “Pico de canjes inusual”?",
        respuesta: "Cada día se comparan los canjes de cada promoción con sus 28 días anteriores usando el puntaje z (cuántos desvíos se aleja del promedio). Si hoy o ayer hubo al menos 5 canjes y el puntaje z llega a 3, aparece el aviso. Tocándolo se ve el detalle con el gráfico y la explicación.",
      },
      {
        pregunta: "¿Y un “Aumento de reportes”?",
        respuesta: "Aparece cuando una promoción recibió al menos 2 reportes en la última semana y eso es 3 veces o más de lo habitual por semana en el mes anterior.",
      },
    ],
  },
  mapa: {
    titulo: "Mapa de actividad",
    secciones: [
      {
        pregunta: "¿Qué muestra el mapa?",
        respuesta: "Dónde se concentra la actividad de los viajeros en cada ciudad: las visitas planificadas en itinerarios no cancelados y los canjes de promociones. Cuanto más intenso el color, más movimiento hay.",
      },
      {
        pregunta: "¿Qué es una zona?",
        respuesta: "La ciudad se divide en una grilla de cuadrados de unos 500 metros de lado. Cada cuadrado suma las visitas, los canjes, los lugares y los comercios aliados que tiene adentro.",
      },
      {
        pregunta: "¿Qué es una oportunidad?",
        respuesta: "Una zona con al menos 3 visitas planificadas y ningún comercio aliado. Son buenos lugares para salir a buscar comercios nuevos.",
      },
      {
        pregunta: "¿Qué significa la cobertura?",
        respuesta: "El porcentaje de las visitas que caen en zonas donde hay al menos un comercio aliado.",
      },
    ],
  },
  calidad: {
    titulo: "Calidad de datos",
    secciones: [
      {
        pregunta: "¿Qué es esta pantalla?",
        respuesta: "Revisa la base de datos y busca registros con problemas: suscripciones o promociones activas que ya vencieron, lugares a más de 50 km de su ciudad, lugares repetidos, comercios sin horarios, días de viaje sin actividades y cuentas sin verificar hace más de un mes.",
      },
      {
        pregunta: "¿Cómo se calcula el puntaje?",
        respuesta: "Es un promedio ponderado de la proporción de registros sin problemas en cada chequeo. Los de importancia alta pesan 3, los de media 2 y los de baja 1. Si hay al menos un problema, el puntaje no pasa de 99.",
      },
      {
        pregunta: "¿Cómo se lee?",
        respuesta: "90 o más es Muy buena, de 75 a 89 Buena, de 50 a 74 Regular y menos de 50 Mala.",
      },
      {
        pregunta: "¿Corrige algo sola?",
        respuesta: "No. Solo avisa qué revisar y muestra ejemplos. Si hay problemas de importancia alta, los administradores reciben una notificación como máximo una vez por día.",
      },
    ],
  },
  servicios: {
    titulo: "Servicios externos",
    secciones: [
      {
        pregunta: "¿Qué es esta pantalla?",
        respuesta: "Muestra cómo responden los servicios de afuera que usa Voyage (inteligencia artificial, clima, mapas, lugares, imágenes y correo) en las últimas 24 horas: cuántas llamadas se hicieron, cuántas salieron bien y cuánto tardaron.",
      },
      {
        pregunta: "¿Qué quiere decir cada estado?",
        respuesta: "Operativo: anda bien. Lento: el 95% de las llamadas tarda más que el límite (25 s para la IA, 8 s para el correo y 4 s para el resto). Con fallas: las últimas 3 llamadas fallaron, o con 3 llamadas o más sale bien menos del 80%. Sin datos: no hubo llamadas. Si un servicio queda con fallas, los administradores reciben una notificación.",
      },
      {
        pregunta: "¿Qué es “el 95% tarda menos de”?",
        respuesta: "El percentil 95: el 95% de las llamadas tardó eso o menos. Se usa en vez del promedio porque muestra mejor las demoras que siente el usuario.",
      },
      {
        pregunta: "¿Y el respaldo de la base?",
        respuesta: "Todos los días se guarda una copia completa de la base en backend/respaldos y se conservan las últimas 7. Cada copia tiene una huella SHA-256: si el archivo se modifica o se daña, la verificación lo detecta.",
      },
    ],
  },
  sospechosas: {
    titulo: "Actividad sospechosa",
    secciones: [
      {
        pregunta: "¿Qué es esta pantalla?",
        respuesta: "Busca patrones raros en las cuentas, los canjes, los inicios de sesión y los reportes. Son señales para revisar, no pruebas: no suspende ni bloquea a nadie.",
      },
      {
        pregunta: "¿Qué revisa?",
        respuesta: "Que 4 cuentas o más entren por primera vez desde la misma conexión; que una cuenta canjee en 3 comercios distintos en menos de una hora o 5 veces la misma promoción; que desde una conexión se prueben contraseñas en 5 cuentas o más, o que una cuenta tenga 10 intentos fallidos; y que un viajero haga 5 reportes o más.",
      },
      {
        pregunta: "¿Por qué puede haber falsas alarmas?",
        respuesta: "Varias personas pueden compartir la misma conexión (una facultad, un hotel, un bar con wifi) o alguien puede olvidarse la contraseña. Por eso cada alerta trae un consejo y el detalle para que lo decida una persona.",
      },
      {
        pregunta: "¿Avisa sola?",
        respuesta: "Sí. Se revisa todos los días y, si aparece algo de prioridad alta, los administradores reciben una notificación como máximo una vez por día.",
      },
    ],
  },

  riesgo: {
    titulo: "Suscriptores en riesgo",
    secciones: [
      {
        pregunta: "¿Qué es?",
        respuesta: "Un modelo de ciencia de datos (regresión logística) que estima qué suscriptores probablemente no van a renovar.",
      },
      {
        pregunta: "¿Cómo aprende?",
        respuesta: "Mira las suscripciones que ya vencieron y si esas personas renovaron o no, y busca qué tenían en común: cuántos cupones usaron, si consultaron a soporte, cuántos meses llevaban, etc. Hacen falta al menos 20 suscripciones vencidas, con 4 o más de cada caso.",
      },
      {
        pregunta: "¿Qué significa el porcentaje?",
        respuesta: "La probabilidad de que ese suscriptor no renueve. Desde 60% es riesgo alto y desde 35% es medio. Al lado se muestra el motivo que más pesa en cada caso.",
      },
      {
        pregunta: "¿Qué tan confiable es?",
        respuesta: "Se prueba con validación cruzada de 5 grupos: se entrena con una parte de los datos y se mide con otra que el modelo no vio. El porcentaje de acierto que aparece sale de esa prueba.",
      },
    ],
  },
  metricas: {
    titulo: "Métricas del comercio",
    secciones: [
      {
        pregunta: "¿Qué muestra esta pantalla?",
        respuesta: "Cómo les va a tus promociones en el período elegido: cuántos canjes hubo, cuántos viajeros distintos las usaron y cómo cambió frente al período anterior.",
      },
      {
        pregunta: "¿Qué son las horas pico?",
        respuesta: "Un cuadro que cruza el día de la semana con la franja horaria (mañana de 6 a 12, mediodía de 12 a 16, tarde de 16 a 20, noche de 20 a 24 y madrugada de 0 a 6). Cuanto más oscuro el casillero, más canjes hubo.",
      },
      {
        pregunta: "¿Cómo se calcula la proyección?",
        respuesta: "Con una regresión lineal sobre los meses ya terminados: estima cuántos canjes vas a tener el mes siguiente si se mantiene la tendencia.",
      },
      {
        pregunta: "¿Qué son los perfiles de clientes?",
        respuesta: "Los viajeros que canjearon en tu local, agrupados según sus intereses. Sirven para pensar promociones pensadas para quienes ya te eligen.",
      },
    ],
  },
    auditoria: {
    titulo: "Registro de auditoría",
    secciones: [
      {
        pregunta: "¿Qué se registra?",
        respuesta: "Lo que hacen los administradores: inicios de sesión, altas de comercios aprobadas o rechazadas, respaldos manuales, descargas de informes y Excel, avisos de mantenimiento, cambios en su propia cuenta y cierres de sesión. Lo que hacen viajeros y comercios no se registra acá.",
      },
      {
        pregunta: "¿Se puede borrar o editar?",
        respuesta: "No. Voyage no tiene ninguna opción para hacerlo. Además, cada registro guarda una huella SHA-256 calculada con sus datos y con la huella del anterior, como una cadena: si alguien cambia o borra un registro directamente en la base, la cadena se rompe y aparece el aviso en rojo.",
      },
      {
        pregunta: "¿Por qué la IP aparece con una x?",
        respuesta: "Para cuidar la privacidad se guarda la IP sin el último número. Alcanza para ver desde qué red se hizo algo sin identificar el equipo exacto.",
      },
    ],
  },
  mantenimiento: {
    titulo: "Aviso de mantenimiento",
    secciones: [
      {
        pregunta: "¿Quién lo ve?",
        respuesta: "Todos: viajeros, comercios y administradores, en cualquier pantalla, incluso en la de inicio de sesión. Aparece como una franja arriba y cada persona la puede ocultar tocando la x.",
      },
      {
        pregunta: "¿Hasta cuándo se muestra?",
        respuesta: "Hasta la fecha y hora que elijas (entre 10 minutos y 30 días desde ahora). Después desaparece sola. Si lo querés sacar antes, tocá “Quitar aviso”. Solo puede haber uno publicado a la vez.",
      },
      {
        pregunta: "¿Se borra cuando se quita?",
        respuesta: "No. Queda en “Últimos avisos” con quién lo publicó y quién lo quitó, y también en el Registro de auditoría.",
      },
    ],
  },
};