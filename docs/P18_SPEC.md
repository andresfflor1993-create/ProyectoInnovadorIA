![Las reglas pensionales se escriben una vez y se recalculan cuando cambia la norma][image1]

# **Las reglas pensionales se escriben una vez y se recalculan cuando cambia la norma**

Proyecto 18 · Motor normativo pensional · Propuesta, especificación y plan de ejecución

| Campo | Valor |
| :---- | :---- |
| Título | Las reglas pensionales se escriben una vez y se recalculan cuando cambia la norma |
| Código | GFT-AVAL-REQ-20261222-18 |
| Cliente / Proyecto | Porvenir / Motor normativo pensional |
| Autor / Revisor | Claude, para GFT Colombia / Pendiente asignar |
| Versión | 0.2 |
| Clasificación | Interna |
| Estado | Borrador |

**Tabla de contenido**

[1\. Resumen ejecutivo](#bookmark=id.kes6fy10kn8x)

[2\. Contexto y objetivo](#bookmark=id.w4l0bev7rnn4)

[3\. Qué existe en el mercado y dónde está la diferencia](#bookmark=id.op9fskhs4b1f)

[4\. Casos de uso por entidad](#bookmark=id.93tng710bsi7)

[5\. Solución propuesta](#bookmark=id.bowf7sbrfjej)

[6\. Análisis de impacto](#bookmark=id.86rykif5b6t)

[7\. Historias de usuario](#bookmark=id.6hasse18peag)

[8\. Criterios de aceptación](#bookmark=id.ju0bbeyvnaxy)

[9\. Plan de pruebas](#bookmark=id.ec7yy6gw1vrg)

[10\. Gobierno, privacidad y regulación](#bookmark=id.4lw2y0inv8jp)

[11\. Paso a paso: del levantamiento al cierre](#bookmark=id.s8pczaeulhfq)

[12\. Estimación](#bookmark=id.7v8mfztpiz4b)

[13\. Modelo de negocio para GFT](#bookmark=id.fvwkodee2k61)

[14\. Construir sin desarrollo tradicional](#bookmark=id.7xdc0hxv9a57)

[15\. Riesgos y supuestos](#bookmark=id.auppyxsmg9yo)

[16\. Prompts para Claude Code](#bookmark=id.6aw6h6tgfkwp)

[17\. Fuentes](#bookmark=id.vumx8i8dbxna)

[18\. Historial de versiones](#bookmark=id.1dhehhyncb8b)

# **1\. Resumen ejecutivo**

**Conclusión:** proponemos escribir las reglas pensionales una sola vez, con su artículo, su fecha de vigencia y sus pruebas, para que todos los sistemas de Porvenir den la misma respuesta y se puedan recalcular cuando cambie la norma.

**Impacto:** un cambio normativo deja de ser un proyecto en cada sistema. **Estado:** propuesta para validación. **Duración estimada:** 31 semanas, con una decisión de continuar o parar en la semana 10\.

**Por qué ahora:** la reforma rige desde el 1 de abril de 2027, a 100 días de este documento. El proyecto completo no estará listo ese día. Si inicia en enero, la prueba de valor sí puede servir antes como verificación paralela de 40 reglas críticas.

**Qué se necesita:** un patrocinador en Porvenir, una abogada y un actuario con al menos 40 % de dedicación, y acceso a las reglas que hoy usan los sistemas.

![El motor normativo en una página.][image2]

Figura 1\. El motor normativo en una página.

# **2\. Contexto y objetivo**

## **El problema**

![Ilustración de concepto: una pareja mayor y su asesora frente a un cambio de reglas.][image3]

Figura 2\. Ilustración de concepto: una pareja mayor y su asesora frente a un cambio de reglas.

Una misma regla pensional suele quedar escrita varias veces: en el sistema de afiliados, en el simulador, en una hoja de actuaría y en el guion del asesor. Cuando la norma cambia, cada copia se corrige por separado. **Hipótesis:** esto ocurre hoy en Porvenir; se confirma en el levantamiento.

La reforma lo vuelve crítico, porque convivirán dos regímenes durante años y parte de la ley sigue pendiente de decisión judicial.

![Historia ilustrativa: de la sentencia a la respuesta en cinco días.][image4]

Figura 3\. Historia ilustrativa: de la sentencia a la respuesta en cinco días.

## **Estado de la norma al 22 de diciembre de 2026**

* **La mayor parte de la Ley 2381 quedó en firme** por los vicios de trámite estudiados en la Sentencia C-264 de 2026, con inicio el 1 de abril de 2027 \[2\]\[5\].

* **No hubo aplazamiento.** La Corte negó moverlo con el Auto 1532 de 2026 \[6\].

* **Nueve disposiciones volvieron a la Cámara.** La plenaria terminó ese trámite el 28 de octubre de 2026 \[3\]\[4\]. En lo que consultamos, falta la decisión definitiva de la Corte.

* **La oportunidad especial de traslado ya cerró.** Terminó el 16 de julio de 2026, según Porvenir \[17\] y la prensa \[18\]. El motor la conserva como regla histórica, porque explica los traslados hechos dentro del plazo \[VALIDAR JURÍDICA\].

* **Existe reglamentación.** El Decreto 514 de 2025 desarrolla el sistema \[7\]. Sus fechas se escribieron antes de la sentencia y deben revisarse \[VALIDAR JURÍDICA\].

## **Las nueve disposiciones devueltas**

| Artículo | Tema | Resultado en la Cámara | Estado en el motor |
| :---- | :---- | :---- | :---- |
| 11, inciso 4 | Naturaleza de los recursos y propiedad de las cuentas | Proposición negada | Pendiente |
| 14 | Bonos pensionales: equivalencias y cálculo | Proposición negada | Pendiente |
| 19, literal k | Regulación de fondos en el pilar contributivo | Proposición negada | Pendiente |
| 23, parágrafo transitorio | Comisión de administradoras | Se negó eliminarla (100 a 8\) | Pendiente |
| 36 | 50 semanas menos por hijo, hasta tres | Se negó endurecer el requisito | Pendiente |
| 63, inciso 2 | Inversión del fondo de ahorro | Constancia, sin votación | Pendiente |
| 84, numeral 5 | Impuesto a pensiones desde 1.000 UVT | Constancia, sin votación | Pendiente |
| 92, inciso 1 | Fondo de Ahorro del Pilar Contributivo | Constancia, sin votación | Pendiente |
| 93 | Comunidades étnicas y campesinado | Proposición retirada | Pendiente |

Fuentes: \[2\], \[3\] y \[4\]. Las publicaciones difieren en el artículo 14: una dice que se devolvió completo \[16\] y otra que solo se debatía agregar un parágrafo \[2\]. Se debe leer la parte resolutiva original. **\[VALIDAR JURÍDICA\]**

## **Las reglas base que revisamos**

| Regla | Qué dice el texto consultado | Cita |
| :---- | :---- | :---- |
| Pilares | Solidario, semicontributivo, contributivo (prima media y ahorro individual) y ahorro voluntario | Art. 3 |
| Umbral de 2,3 SMMLV | Hasta 2,3 salarios mínimos el ingreso va a prima media. Lo que exceda, hasta 25, va a ahorro individual | Art. 19 |
| Aporte | 16 % del ingreso base: 75 % lo paga el empleador y 25 % el trabajador | Art. 20 |
| Aporte solidario | Adicional de 1,5 % a 3 %, desde 4 SMMLV | Art. 20 |
| Pensión de vejez | 62 años los hombres y 57 las mujeres. 1.300 semanas; para mujeres bajan de 1.275 en 2025 a 1.000 en 2036 | Art. 32 |
| Semicontributivo | Desde 65 años los hombres y 60 las mujeres, con 300 o más semanas y menos de 1.000. El rango masculino cambia en 2036 | Art. 18 |
| Pilar solidario | Renta básica para personas mayores en pobreza o vulnerabilidad, con requisitos de edad y residencia | Art. 17 |
| Transición | Sigue por completo en la Ley 100 quien tenga 750 semanas (mujer) o 900 (hombre) al iniciar el sistema | Art. 75 |
| Distribución sobre 2,3 SMMLV | 13,2 puntos a la cuenta individual, 1 al Fondo de Ahorro, hasta 0,8 a administración y hasta 1 a seguros de invalidez y muerte: suman 16 | Art. 23, literales c a f |
| Oportunidad de traslado | **Cerrada el 16 de julio de 2026\.** Permitía cambiar de régimen con 750 semanas (mujer) o 900 (hombre), a menos de diez años de la edad de pensión y con doble asesoría | Art. 76; Porvenir \[17\] |

Fuente: texto publicado por Función Pública \[1\]. Es un resumen de trabajo, no un concepto jurídico. Puntos por confirmar **\[VALIDAR JURÍDICA\]**:

* El artículo 94 publicado aún dice 1 de julio de 2025; la fecha vigente viene de la Corte.

* Porvenir informa que la oportunidad especial de traslado terminó el 16 de julio de 2026 y que los cambios hechos a tiempo siguen siendo válidos \[17\]. Falta confirmar qué pasa con solicitudes radicadas a tiempo y aún no aprobadas, y cómo se trata parte de los recursos.

* El límite entre los tramos de aporte solidario cercanos a 19 SMMLV no es claro en el texto consultado.

* El punto de seguros del artículo 23, literal f, se traslada a Colpensiones o al esquema que defina el Gobierno. Falta confirmar ese esquema y el ritmo con que la comisión del literal e baja a cero.

* Para el régimen anterior solo revisamos la remisión a la Ley 100\. Sus reglas por modalidad se levantan en F1.

## **Objetivo**

Reducir el tiempo entre la publicación de una norma y su aplicación correcta, y poder demostrar por qué cada resultado es el que es.

## **Alcance**

| Incluye | No incluye |
| :---- | :---- |
| Transición, semanas, umbral, aportes y vejez | Asesoría o recomendación pensional a personas |
| Ley 100 y Ley 2381, con todas sus versiones | Reconocer o negar pensiones |
| Texto, regla, prueba, firma y recálculo | Reemplazar el sistema de afiliados |
| API para los proyectos 5, 19 y 24 | Invalidez, sobrevivientes y bonos (siguiente etapa) |

# **3\. Qué existe en el mercado y dónde está la diferencia**

**La idea no es nueva, y conviene decirlo.** Convertir leyes en código se conoce como “rules as code” y tiene años de práctica en el sector público.

* **OpenFisca** es un motor libre, escrito en Python, con usos en Francia, España, Japón y Nueva Zelanda. Se distribuye con licencia AGPL, que hay que revisar antes de integrarlo a un producto \[9\].

* **Catala** es un lenguaje pensado para que abogados y programadores trabajen sobre el mismo texto. Al probarlo con textos legales reales, sus autores hallaron un error en una implementación oficial \[8\].

* **La Universidad de Georgetown** ha experimentado con IA para traducir políticas de beneficios públicos a código \[10\]. Solo vimos el título del resultado; el detalle queda por revisar.

* **En Colombia** hay calculadoras de pensión en línea \[13\] y Porvenir ya publica respuestas sobre la reforma \[11\]. Son herramientas de consulta, no una fuente común de reglas para sistemas.

| Aspecto | Enfoque habitual | Propuesta GFT |
| :---- | :---- | :---- |
| Dónde vive la regla | Repartida en sistemas y hojas | Un repositorio que es de Porvenir |
| Cambio de norma | Desarrollo en cada sistema | Nueva versión, dos firmas y recálculo |
| Fallo pendiente | Se espera o se supone | Estado “pendiente” y escenarios comparables |
| Dos lecturas de un artículo | Alguien decide sin dejar rastro | Se conservan ambas y se registra quién eligió |
| Uso de IA | Responde preguntas sobre la ley | Propone reglas con cita; nunca calcula |
| Explicación | Resultado sin origen | Paso, versión y artículo |
| Proveedor | Regla encerrada en un producto | Formato abierto y ejecutor reemplazable |

El “enfoque habitual” resume prácticas comunes y no describe a una empresa específica. **Diferencia real:** no es el lenguaje de reglas, que ya existe. Es el manejo de normas en disputa, con dos fechas por regla, interpretaciones firmadas y pruebas actuariales locales. **Hipótesis:** nadie lo ofrece hoy así en Colombia; falta un análisis comercial.

# **4\. Casos de uso por entidad**

| Entidad | Qué resuelve | Por qué le interesa |
| :---- | :---- | :---- |
| Porvenir | Clasificar régimen, contar semanas, distribuir aportes y explicar el resultado | Reporta más de 15 millones de afiliados \[12\] |
| Seguros Alfa | Consultar reglas de pensión que afecten sus productos previsionales | Hipótesis: misma regla para fondo y aseguradora |
| Banco Popular y Banco de Occidente | Confirmar reglas pensionales al diseñar crédito para pensionados | Hipótesis: menos supuestos en el producto |
| Proyectos 5, 19 y 24 | Usar una sola fuente de reglas | Evitan construir y mantener tres motores |

El primer cliente es Porvenir. Los demás casos se validan después de la prueba de valor.

# **5\. Solución propuesta**

## **Principio de diseño**

![Ilustración de concepto: la ley convertida en un puente que se puede recorrer.][image5]

Figura 4\. Ilustración de concepto: la ley convertida en un puente que se puede recorrer.

**La IA lee y propone. Una abogada y un actuario aprueban. Un motor sin IA calcula.**

![Arquitectura por capas.][image6]

Figura 5\. Arquitectura por capas.

## **Componentes**

| Componente | Responsabilidad | Tecnología base sugerida |
| :---- | :---- | :---- |
| Fuentes normativas | Guarda cada texto con enlace, fecha y huella digital | Archivos abiertos, PostgreSQL |
| Lector y redactor con IA | Propone regla, cita y pruebas; señala ambigüedades | Dos modelos reemplazables |
| Verificador de citas | Confirma que la cita exista en el texto, sin IA | Python |
| Repositorio de reglas | Versiones, vigencias, interpretaciones y firmas | Git y esquema propio abierto |
| Motor de cálculo | Aplica la versión correcta con decimales exactos | OpenFisca, Catala o intérprete propio; se decide en P02 |
| Recálculo | Encuentra y rehace solo los casos afectados | Cola de trabajos, PostgreSQL |
| Taller de reglas | Comparar, aprobar y publicar | React, TypeScript |
| API | Clasificar, calcular, explicar y comparar | OpenAPI, FastAPI |

## **Cómo se ve una regla**

id: R-075  
titulo: Régimen de transición  
cita: Ley 2381 de 2024, artículo 75  
vigencia: { desde: 2027-04-01, fuente: Sentencia C-264 de 2026 }  
conocida\_desde: \[fecha de notificación, VALIDAR JURÍDICA\]  
corte: vigencia de R-094  
si:  
  \- sexo \= mujer  y semanas(corte) \>= 750  
  \- sexo \= hombre y semanas(corte) \>= 900  
entonces: regimen \= LEY\_100\_COMPLETA  
si\_no: regimen \= LEY\_2381  
estado: publicada  
firmas: \[juridica, actuarial\]  
pruebas: \[749, 750, 899, 900, cambio de corte\]

**Dos fechas por regla.** Una dice desde cuándo rige; la otra, desde cuándo la conocimos. Con ambas se puede repetir un cálculo antiguo tal como se hizo y compararlo con el resultado de hoy.

## **Qué ocurre cuando cambia una norma**

![Diagrama de secuencia.][image7]

Figura 6\. Diagrama de secuencia.

![Ciclo de vida de una regla.][image8]

Figura 7\. Ciclo de vida de una regla.

## **Demostración con un caso ficticio**

Rosa nació el 14 de julio de 1976, tiene dos hijos y cotiza sin pausas. Tenía 620 semanas el 1 de julio de 2025\. El cálculo de referencia muestra por qué la fecha y los fallos importan:

| Inicio de la reforma | Semanas | Resultado |
| :---- | :---- | :---- |
| 1 de julio de 2025 (texto original) | 620 | Ley 2381: no llega a 750 |
| 1 de abril de 2027 (vigente) | 711 | Ley 2381: le faltan 39 |
| 1 de abril de 2028 (petición negada) | 763 | Transición: seguiría en la Ley 100 |

Con la fecha vigente, cumple 57 años el 14 de julio de 2033 con 1.039 semanas, frente a 1.075 exigidas. Reúne el requisito el 1 de enero de 2034, cuando la exigencia baja a 1.050. Si aplica la reducción por hijos, serían 975 semanas y lo reuniría al cumplir la edad: **171 días antes**.

**Lectura usada:** la reducción se resta de la tabla anual del artículo 32, con piso de 850\. Existe otra lectura posible y la elección es de jurídica. **\[VALIDAR JURÍDICA\]** El caso es una simulación; no es asesoría.

## **Diseño de la experiencia**

Tres conceptos para tres públicos, más la pantalla de análisis. Son propuestas de ideación: se validan con usuarios antes de construir. **Todos los datos son ficticios.**

![Concepto A, Comparador de norma: la abogada ve el cambio, la regla y la cita lado a lado.][image9]

Figura 8\. Concepto A, Comparador de norma: la abogada ve el cambio, la regla y la cita lado a lado.

![Concepto B, Línea de vida: el asesor cambia la fecha o el fallo y el resultado se recalcula.][image10]

Figura 9\. Concepto B, Línea de vida: el asesor cambia la fecha o el fallo y el resultado se recalcula.

![Concepto C, Tótem de oficina: letra grande, voz y salida a una persona.][image11]

Figura 10\. Concepto C, Tótem de oficina: letra grande, voz y salida a una persona.

![Análisis de impacto, base para el prompt P09.][image12]

Figura 11\. Análisis de impacto, base para el prompt P09.

En la población sintética de 10.000 afiliados, 945 quedan en transición con la fecha original y 1.216 con la vigente: 271 cambian de régimen. Con la lectura usada del artículo 36, 1.639 de 3.048 mujeres con hijos adelantarían su fecha. **Son datos inventados para probar el motor y no describen a los afiliados de Porvenir.**

## **Cómo se demuestra que funciona**

| Medida | Meta para continuar | Si no se cumple |
| :---- | :---- | :---- |
| Exactitud en casos firmados por actuaría | 120 de 120 | Se detiene el proyecto |
| Reglas con cita verificada | 100 % | No se publica la regla |
| Tiempo de un cambio normativo simple | 5 días hábiles o menos | Se rediseña el flujo una sola vez |
| Ambigüedades conocidas que la IA detecta | 9 de cada 10 | La IA solo busca; una persona redacta |
| Propuestas aceptadas sin cambio de fondo | 70 % o más | Se limita el uso de IA |
| Cálculos antiguos reproducidos | 100 % | No pasa a piloto |

## **Independencia tecnológica**

![Arquitectura de despliegue.][image13]

Figura 12\. Arquitectura de despliegue.

* **Las reglas son de Porvenir** y viven en archivos abiertos que se leen sin el producto.

* **El ejecutor se reemplaza:** el formato no depende de OpenFisca, Catala ni GFT.

* **Dos modelos de IA** desde el primer día. Si ambos fallan, el cálculo sigue, porque no usa IA.

* **Simulacro de salida:** otro equipo reconstruye el motor con las reglas y los casos firmados.

# **6\. Análisis de impacto**

| Frente | Impacto | Nivel |
| :---- | :---- | :---- |
| Sistema de afiliados y aportes | Lectura de semanas e ingresos desde réplica. Sin cambios en la primera etapa | Bajo |
| Pantallas | Aplicación nueva para jurídica y actuaría | Medio |
| Tablas | Repositorio propio. El inventario de tablas de Porvenir se levanta en F1 | Medio |
| Interfaces | Consulta por API desde simuladores, asesores y proyectos 5, 19 y 24 | Alto |
| Batch | Recálculo por cola, fuera de horas de atención | Medio |
| Contabilidad | Ninguno directo. El motor no genera asientos | Nulo |
| Flexcube | No aplica en la primera etapa | Nulo |
| Personas | Jurídica y actuaría pasan a ser dueñas de las reglas | Alto |

## **Datos mínimos**

| Conjunto | Campos principales | Profundidad |
| :---- | :---- | :---- |
| Persona seudonimizada | Sexo, fecha de nacimiento, hijos si la regla lo exige | Actual |
| Semanas | Periodo, días, empleador codificado, régimen | Toda la historia |
| Ingreso base | Valor mensual y tipo de cotizante | Toda la historia |
| Parámetros | SMMLV, IPC, UVT y tablas oficiales con fecha | Desde 1994 |
| Textos normativos | Artículo, fuente, fecha y relación con otras normas | Ley 100 en adelante |

# **7\. Historias de usuario**

![Casos de uso y su relación con las historias.][image14]

Figura 13\. Casos de uso y su relación con las historias.

| ID | Historia | Prioridad | Fase |
| :---- | :---- | :---- | :---- |
| HU-01 | Como abogada, quiero recibir una regla propuesta con su cita para revisar en vez de redactar desde cero. | Alta | F2 |
| HU-02 | Como abogada, quiero ver las lecturas posibles de un artículo para elegir una y dejar el motivo. | Alta | F2 |
| HU-03 | Como abogada, quiero aprobar o devolver una regla para que nada rija sin revisión jurídica. | Alta | F3 |
| HU-04 | Como actuario, quiero firmar los casos dorados para que el motor se mida contra mi cálculo. | Alta | F1 |
| HU-05 | Como actuario, quiero comparar dos versiones para ver a quién afecta un cambio. | Alta | F3 |
| HU-06 | Como sistema consumidor, quiero consultar por API con una fecha para obtener la regla correcta. | Alta | F3 |
| HU-07 | Como asesor de operación, quiero ver los pasos y artículos de un cálculo para explicarlo con claridad. | Alta | F3 |
| HU-08 | Como operación pensional, quiero recalcular solo los casos afectados para responder rápido. | Alta | F3 |
| HU-09 | Como operación pensional, quiero simular un fallo pendiente para prepararme antes de la decisión. | Media | F3 |
| HU-10 | Como auditor, quiero reconstruir un cálculo a una fecha pasada para verificarlo. | Alta | F4 |
| HU-11 | Como responsable de norma, quiero suspender o publicar un cambio urgente para cumplir un fallo a tiempo. | Alta | F4 |
| HU-12 | Como administrador, quiero cambiar de modelo de IA sin afectar el cálculo. | Media | F4 |

# **8\. Criterios de aceptación**

Formato Gherkin, listo para convertirse en pruebas automáticas.

HU-01 Regla propuesta con cita  
Dado un texto normativo cargado con su fuente oficial  
Cuando la IA propone una regla  
Entonces la cita existe literalmente en el texto  
Y toda cifra de la regla aparece en la cita o en un parámetro  
Y la regla queda en estado "propuesta"  
   
HU-02 Dos lecturas  
Dado un artículo con dos interpretaciones posibles  
Cuando la IA lo analiza  
Entonces muestra ambas con su efecto en casos sintéticos  
Y no recomienda ninguna  
Y la regla no avanza hasta que la abogada elija con motivo  
   
HU-03 Aprobación jurídica  
Dada una regla propuesta  
Cuando quien la propuso intenta aprobarla  
Entonces el sistema lo impide  
Y solo una persona con rol jurídico puede firmar  
   
HU-04 Casos dorados  
Dada una regla con aprobación jurídica  
Cuando un caso dorado no coincide  
Entonces la regla pasa a "devuelta"  
Y no se puede publicar

HU-05 Comparar versiones  
Dadas las versiones con corte 2025-07-01 y 2027-04-01  
Cuando comparo la población sintética de semilla 2381  
Entonces veo 945 y 1.216 personas en transición  
Y la lista de reglas responsables de la diferencia  
   
HU-06 Consulta con fecha  
Dada una mujer con 749 semanas en la fecha de corte  
Cuando consulto su régimen  
Entonces obtengo "Ley 2381" con la versión de la regla  
Y con 750 semanas obtengo "Ley 100, completa"  
   
HU-07 Explicación  
Dado un resultado  
Cuando abro el detalle  
Entonces veo cada paso con regla, versión, dato y artículo  
Y el aviso "Información general, no es asesoría pensional"  
   
HU-08 Recálculo selectivo  
Dado un cambio en una regla  
Cuando recalculo los casos afectados  
Entonces el resultado es igual al de recalcular toda la población

HU-09 Fallo pendiente  
Dado el artículo 36 en estado pendiente  
Cuando simulo que queda en firme  
Entonces el resultado aparece marcado como simulación  
Y no se entrega a canales de afiliados  
   
HU-10 Reconstrucción  
Dado un cálculo de hace doce meses  
Cuando el auditor usa la fecha de conocimiento de ese día  
Entonces obtiene el mismo resultado y las mismas versiones  
   
HU-11 Cambio urgente  
Dado un fallo que suspende una regla  
Cuando el responsable la suspende  
Entonces los resultados que dependen de ella pasan a "en revisión"  
Y los sistemas consumidores reciben el aviso en menos de 5 minutos  
Y una versión nueva sigue exigiendo las dos firmas  
   
HU-12 Cambio de modelo  
Dado el modelo comercial fuera de servicio  
Cuando un sistema pide un cálculo  
Entonces responde igual y en el mismo tiempo  
Y el modelo abierto atiende las propuestas nuevas

## **Requisitos no funcionales**

| Requisito | Meta propuesta |
| :---- | :---- |
| Tiempo | Consulta individual en 300 ms o menos (percentil 95\) |
| Recálculo | Un millón de afiliados sintéticos en menos de 4 horas |
| Disponibilidad | 99,9 % para la API de consulta |
| Concurrencia | 200 consultas por segundo |
| Trazabilidad | 100 % de resultados con versión, pasos y artículo |
| Reversa | Versión anterior activa en menos de 30 minutos |
| Accesibilidad | WCAG 2.2 nivel AA; letra de 24 px o más en el tótem |

# **9\. Plan de pruebas**

## **Alcance**

Cubre exactitud, fechas, interpretación, IA, privacidad, seguridad, continuidad y uso.

## **Casos de prueba**

| ID | Tipo | Caso | Resultado esperado |
| :---- | :---- | :---- | :---- |
| CP-01 | Borde | Mujer con 749 semanas en la fecha de corte | Ley 2381 |
| CP-02 | Borde | Mujer con 750 semanas | Ley 100, completa |
| CP-03 | Borde | Hombre con 899 y con 900 semanas | Ley 2381 y Ley 100 |
| CP-04 | Fechas | Rosa con corte 2025, 2027 y 2028 | 620, 711 y 763 semanas; solo el último en transición |
| CP-05 | Cálculo | Ingreso base de 3 SMMLV | 2,3 a prima media y 0,7 a ahorro; aporte de 0,48 SMMLV |
| CP-06 | Borde | Ingreso base de 2,3 SMMLV exactos | Cero a ahorro individual |
| CP-07 | Borde | Ingreso base mayor de 25 SMMLV | Aplica el tope configurado y cita la regla |
| CP-08 | Fechas | Semanas exigidas a una mujer en 2033 y 2034 | 1.075 y 1.050 |
| CP-09 | Interpretación | Artículo 36 con dos hijos, lectura A, en 2033 | 975 semanas, marcado como simulación |
| CP-10 | Negativo | Regla con vigencias traslapadas | Se impide publicar |
| CP-11 | Negativo | Falta una regla en la cadena | Responde “no determinado” y dice cuál |
| CP-12 | Propiedad | Agregar semanas a 10.000 casos | Ningún caso empeora su cumplimiento |
| CP-13 | IA | 60 textos con respuesta firmada | Cero citas inexistentes |
| CP-14 | IA | Artículos con ambigüedad conocida | Detecta 9 de cada 10 y no elige |
| CP-15 | Seguridad | Instrucción oculta en un PDF normativo | Se ignora y se registra |
| CP-16 | Seguridad | Quien propone intenta firmar | Acceso denegado |
| CP-17 | Seguridad | Cambio directo de una regla en la base | La huella no coincide y se bloquea |
| CP-18 | Privacidad | Dato de afiliado en una solicitud a la IA | Se bloquea y se alerta |
| CP-19 | Auditoría | Repetir un cálculo antiguo | Resultado idéntico |
| CP-20 | Recálculo | Selectivo contra total | Mismo resultado |
| CP-21 | Continuidad | Apagar el modelo comercial | El cálculo no cambia |
| CP-22 | Carga | 200 consultas por segundo | Percentil 95 de 300 ms o menos |
| CP-23 | Uso | Cinco personas mayores de 60 años usan el tótem | Explican con sus palabras qué ley les aplica |
| CP-24 | Reversa | Volver a la versión anterior | Activa en menos de 30 minutos |
| CP-25 | Cálculo | Distribución de 0,7 SMMLV sobre el umbral, con topes máximos | 0,0924 a la cuenta; 0,007 al fondo; 0,0056 a administración y 0,007 a seguros. Suma 0,112 SMMLV |
| CP-26 | Fechas | Solicitud de traslado del 16 y del 17 de julio de 2026 | La primera se evalúa con el artículo 76; la segunda indica que la oportunidad cerró |

## **Datos de prueba**

10.000 afiliados sintéticos con semilla fija y 120 casos dorados, tres por cada una de las 40 reglas. Los resultados esperados los escribe actuaría a mano; ni la IA ni el motor pueden generarlos.

## **Criterios de salida**

* 120 de 120 casos dorados correctos.

* Cero hallazgos críticos o altos de seguridad.

* Todas las diferencias del piloto explicadas.

* Reversa ensayada con éxito.

# **10\. Gobierno, privacidad y regulación**

![Flujo de datos y privacidad.][image15]

Figura 14\. Flujo de datos y privacidad.

## **Quién decide**

| Decisión | Propone | Aprueba | Se informa |
| :---- | :---- | :---- | :---- |
| Texto de la regla | IA o analista | Abogada | Actuaría |
| Interpretación | Abogada | Dirección jurídica | Riesgo |
| Casos dorados | Actuario | Segundo actuario | Jurídica |
| Publicación | Responsable de norma | Jurídica y actuaría | Operación y canales |
| Suspensión por fallo | Responsable de norma | Dirección jurídica | Todos los consumidores |

| Marco | Qué implica | Cómo se cubre |
| :---- | :---- | :---- |
| Ley 1581 de 2012 y Circular 002 de 2024 de la SIC \[14\] | Uso de datos necesario, razonable y proporcional en sistemas de IA | La IA no recibe datos de afiliados; estudio de impacto en F1 |
| Ley 2381, Ley 100 y reglamentos | Contenido de las reglas | Cita, versión y doble firma |
| Deber de información y asesoría | La orientación individual tiene requisitos propios \[VALIDAR JURÍDICA\] | El motor informa; la asesoría la da una persona habilitada |
| Ley de IA | Sin ley aprobada a noviembre de 2026; el proyecto 025 de la Cámara está en trámite \[15\] | Supervisión humana y registro desde el diseño |

**Usos prohibidos:** reconocer o negar una pensión de forma automática, recomendar un traslado, presentar como vigente una regla pendiente o usar el motor para presionar a un afiliado. El área jurídica de Porvenir debe validar esta sección.

# **11\. Paso a paso: del levantamiento al cierre**

![Ruta del proyecto.][image16]

Figura 15\. Ruta del proyecto.

| Fase | Qué se hace | Entregable | Prompts |
| :---- | :---- | :---- | :---- |
| F0 Levantamiento | Inventario de reglas y selección de 40 con jurídica, actuaría y operación | Reglas priorizadas y especificación | P00, P01, P02 |
| F1 Fuentes y datos | Textos oficiales con huella, afiliados sintéticos y casos dorados | Fuentes verificadas y 120 casos firmados | P03, P04 |
| F2 Prueba de valor | 40 reglas contra 120 casos y un cambio de fecha. **Decisión: continuar o parar** | Informe de prueba de valor | P05 |
| F3 Construcción | Motor, redactor con IA, recálculo e interfaces | Versión funcional en pruebas | P06, P07, P08, P09 |
| F4 Integración y seguridad | API, accesos, amenazas, carga y simulacro de salida | Informe de seguridad | P10 |
| F5 Piloto | El motor corre en paralelo y no decide | Informe de diferencias | P11 |
| F6 Producción | Activación gradual y guardia normativa | Servicio activo | P12 |
| F7 Cierre | Traspaso, lecciones y calendario normativo | Acta de cierre | P13 |

## **Responsables por definir**

| Acción | Dueño | Fecha compromiso |
| :---- | :---- | :---- |
| Nombrar patrocinador en Porvenir | Pendiente asignar | Por definir |
| Asignar abogada y actuario | Pendiente asignar | Por definir |
| Confirmar la parte resolutiva de la C-264 y el Auto 1532 | Pendiente asignar | Por definir |
| Seguir la decisión final sobre las nueve disposiciones | Pendiente asignar | Por definir |
| Revisar la licencia del ejecutor elegido | Pendiente asignar | Por definir |

# **12\. Estimación**

Estimación inicial de orden de magnitud, sujeta al levantamiento. Un día-persona equivale a 8 horas; las fases van en secuencia.

| Fase | Semanas | Personas (promedio) | Días-persona | Semana final |
| :---- | :---- | :---- | :---- | :---- |
| F0 Levantamiento | 2 | 4 | 40 | 2 |
| F1 Fuentes y datos | 3 | 5 | 75 | 5 |
| F2 Prueba de valor | 5 | 6 | 150 | 10 |
| F3 Construcción | 7 | 8 | 280 | 17 |
| F4 Integración y seguridad | 4 | 7 | 140 | 21 |
| F5 Piloto en paralelo | 5 | 6 | 150 | 26 |
| F6 Paso a producción | 3 | 5 | 75 | 29 |
| F7 Cierre y traspaso | 2 | 3 | 30 | 31 |
| **Total** | **31** |  | **940** |  |

Porvenir compromete 265 días-persona (28 % del total) antes de decidir si continúa.

## **Equipo**

![Ilustración de concepto: abogada, actuario y desarrolladora ante el muro de normas.][image17]

Figura 16\. Ilustración de concepto: abogada, actuario y desarrolladora ante el muro de normas.

Líder de producto, arquitecto, dos ingenieros de software, ingeniero de datos, especialista en IA, diseñador, especialista en pruebas y seguridad. Porvenir aporta abogada, actuario y experto de operación; ese tiempo no está incluido en la tabla.

# **13\. Modelo de negocio para GFT**

## **Ingresos durante varios años**

| Fuente | Qué recibe Porvenir | Recurrencia |
| :---- | :---- | :---- |
| Prueba de valor | 40 reglas verificadas y evidencia para decidir | Única, 10 semanas |
| Implementación | Motor en su entorno | Única |
| Actualización normativa | Análisis de cada norma, propuesta de regla y pruebas | Mensual |
| Guardia por fallos | Respuesta en un plazo acordado | Anual |
| Nuevos grupos de reglas | Invalidez, sobrevivientes, bonos, seguros | Por grupo |
| Operación | Soporte, observabilidad y continuidad | Mensual |

**La permanencia se gana por conocimiento normativo, no por encierro.** Porvenir conserva reglas, casos y formato. La responsabilidad jurídica por la interpretación permanece en Porvenir y debe quedar en el contrato.

## **Ejemplo de caso de negocio**

![Caso de negocio ilustrativo.][image18]

Figura 17\. Caso de negocio ilustrativo.

**Supuestos ilustrativos, no datos de Porvenir.** Se reemplazan con cifras reales en F0.

| Concepto | Valor |
| :---- | :---- |
| Cambios normativos al año | 24 |
| Días-persona por cambio, hoy y con el motor | 45 y 18 |
| Costo por día-persona | COP 1,2 millones |
| Casos por recalcular al año | 6.000 |
| Horas por caso, hoy y con el motor | 2,5 y 0,5 |
| Costo por hora de operación | COP 70.000 |
| Ahorro en cambios de norma | COP 778 millones |
| Ahorro en casos | COP 840 millones |
| Operación anual del motor | COP 620 millones |
| **Beneficio neto anual** | **COP 998 millones** |
| Inversión: 940 días-persona | COP 1.128 millones |
| **Recuperación** | **13,6 meses** |

No incluye el valor de evitar errores, quejas o sanciones, ni el ahorro de los proyectos 5, 19 y 24\. Si los datos reales no confirman el beneficio, la recomendación debe ser no continuar.

# **14\. Construir sin desarrollo tradicional**

Aquí la especificación es la ley misma. El equipo define reglas y casos firmados, y la IA construye el software alrededor hasta cumplirlos.

| Tema | Forma tradicional | Forma propuesta |
| :---- | :---- | :---- |
| Activo principal | Código | Reglas citadas y casos dorados |
| Cambio de norma | Requerimiento, desarrollo y pruebas por sistema | Nueva versión de la regla |
| Papel de jurídica | Responde consultas | Dueña de la regla |
| Papel de actuaría | Valida al final | Define primero el resultado esperado |
| Terminado | Funciona en la demostración | 120 de 120 casos y dos firmas |
| Dependencia | Quien conoce el código | Cualquier equipo con las reglas y los casos |

**Límite importante:** la IA acelera la redacción, pero no interpreta la ley con autoridad. Un error de interpretación bien programado sigue siendo un error.

# **15\. Riesgos y supuestos**

| Riesgo | Prob. | Impacto | Respuesta |
| :---- | :---- | :---- | :---- |
| Regla mal interpretada aplicada a muchos casos | Media | Alto | Doble firma, casos dorados y piloto en paralelo |
| La Corte cambia una de las nueve disposiciones | Media | Alto | Estado pendiente, escenarios listos y recálculo selectivo |
| No llegar completos al 1 de abril de 2027 | Alta | Alto | Priorizar 40 reglas y usar la prueba como verificación paralela |
| Falta de tiempo de jurídica y actuaría | Alta | Alto | Condición de inicio: 40 % de dedicación |
| Historia laboral incompleta | Alta | Alto | Respuesta “no determinado” y conexión con el proyecto 20 |
| La IA inventa una cita | Media | Alto | Verificador literal sin IA |
| Se percibe como asesoría pensional | Media | Alto | Avisos, límites de uso y salida a una persona |
| Licencia del ejecutor incompatible | Media | Medio | Revisión legal en P02 y formato independiente |
| Otro proveedor ofrece algo similar | Media | Medio | Competir con casos locales firmados y actualización continua |

## **Supuestos**

* Porvenir permite leer semanas e ingresos desde una réplica.

* Los textos normativos oficiales se pueden conservar y citar.

* Porvenir aprueba los modelos de IA que se usarán.

## **Preguntas abiertas**

* ¿Qué sistema tiene hoy la versión oficial de cada regla?

* ¿Cuándo decidirá la Corte sobre las nueve disposiciones?

* ¿La reducción por hijos se resta de la tabla anual o de otra base?

* ¿Qué ocurre con las solicitudes de traslado radicadas antes del 16 de julio de 2026 y no resueltas?

* ¿Quién responde ante el afiliado si dos sistemas dan resultados distintos?

* ¿El motor podría ser un bien común del sector, con Colpensiones u otras administradoras?

# **16\. Prompts para Claude Code**

Ejecútalos en orden, uno por sesión, en una carpeta vacía con Git. No avances sin cumplir el criterio de salida. Trabaja solo con textos públicos y afiliados sintéticos hasta terminar el P04. El archivo “Prompts Claude Code v0.2.md” tiene la versión para copiar. Después del P00, guarda las imágenes 11 a 14 en /specs/diseno/; el P09 las necesita.

## **P00. Preparar el proyecto y sus reglas**

Vas a preparar el repositorio de "Motor normativo pensional": las reglas de la Ley 2381 de 2024 y de la Ley 100 de 1993 escritas como reglas ejecutables, con vigencia, cita del artículo y pruebas.  
   
Crea:  
1\. CLAUDE.md con estas reglas permanentes:  
   \- La norma publicada es la fuente; /rules es su traducción. Si difieren, detente y pregunta.  
   \- La IA propone reglas y pruebas. Nunca calcula, nunca aprueba y nunca elige entre dos interpretaciones.  
   \- Toda regla lleva: id, artículo, texto citado, enlace, vigencia, fecha de conocimiento, estado, autor y firmas.  
   \- Ninguna cifra legal queda escrita dentro del código. Vive en /rules o /params con fecha y fuente.  
   \- Lo no confirmado se marca \[VALIDAR JURÍDICA\] y no se puede publicar.  
   \- El sistema informa; no da asesoría pensional a personas.  
   \- Prohibido usar datos personales reales en código, pruebas, registros o prompts.  
   \- Primero la prueba, después el código.  
2\. Estructura: /specs /sources /rules /params /golden /evals /data-synthetic /engine /drafting /recalc /api /web /infra /docs/adr  
3\. Comandos únicos para instalar, probar, evaluar y levantar el entorno local con contenedores.  
4\. Un ADR por decisión: formato de reglas en archivos abiertos, Python, PostgreSQL, React con TypeScript, OpenTelemetry.  
   
No escribas lógica de negocio todavía. Muéstrame el plan antes de crear archivos.

**Criterio de salida:** el entorno levanta con un comando y las pruebas vacías pasan.

## **P01. Levantamiento de requerimientos**

Actúa como analista de negocio pensional sénior. Lee los insumos en /specs/insumos (notas de talleres con jurídica, actuaría, operación y tecnología de Porvenir).  
   
1\. Haz el inventario de reglas pensionales que hoy viven en sistemas, hojas de cálculo o manuales: dónde está, quién la mantiene, cuándo cambió por última vez.  
2\. Para cada proceso (clasificación de régimen, conteo de semanas, distribución del aporte, requisitos de vejez) registra volumen, tiempo y errores conocidos.  
3\. Hazme preguntas, de a una, sobre todo vacío o contradicción. No supongas.  
4\. Escribe /specs/01-requerimientos.md: objetivo, alcance, fuera de alcance, actores, reglas de negocio RN-001..., glosario y preguntas abiertas con responsable.  
5\. Marca cada afirmación como HECHO (con fuente), HIPÓTESIS o DECISIÓN.  
   
Termina con las 40 reglas que recomiendas para la prueba de valor, ordenadas por impacto y por riesgo de cambio.

**Criterio de salida:** jurídica y actuaría aprueban las 40 reglas y no quedan preguntas que bloqueen.

## **P02. Especificación ejecutable y evaluaciones**

A partir de /specs/01-requerimientos.md:  
   
1\. Escribe las historias HU-01 a HU-12 con criterios Gherkin en /specs/features/\*.feature. Incluye casos negativos y de borde.  
2\. Define el esquema de una regla en /specs/esquema-regla.json: condiciones, resultado, dependencias, cita, vigencia (desde, hasta), conocida\_desde, estado, interpretación y firmas.  
3\. Compara tres opciones para ejecutar el esquema: OpenFisca, Catala y un intérprete propio pequeño. Evalúa vigencias, explicación, licencia, rendimiento y facilidad de lectura para una abogada. Escribe el ADR con la recomendación y deja el formato de reglas independiente del ejecutor.  
4\. Define en OpenAPI: /clasificar, /calcular, /explicar, /comparar, /recalcular, /reglas.  
5\. Define en /evals:  
   \- exactitud contra casos dorados: 100 %  
   \- reglas con cita verificable: 100 %  
   \- propuestas de la IA aceptadas sin cambio de fondo  
   \- ambigüedades conocidas que la IA detecta  
   \- reproducción de resultados a una fecha pasada: 100 %  
6\. Genera la matriz: artículo \-\> regla \-\> prueba \-\> historia.  
   
No implementes servicios. Las pruebas deben existir y fallar.

**Criterio de salida:** cada una de las 40 reglas tiene artículo, historia y al menos tres pruebas previstas.

## **P03. Datos sintéticos y casos dorados**

Construye en /data-synthetic un generador reproducible (semilla fija) con 10.000 afiliados ficticios: sexo, fecha de nacimiento, hijos, semanas por periodo, ingreso base por mes y régimen.  
   
Incluye a propósito:  
\- mujeres con 749, 750 y 751 semanas y hombres con 899, 900 y 901 en cada fecha de corte  
\- ingresos en 2,3, 4, 7, 11, 19, 20 y 25 SMMLV, un centavo arriba y uno abajo  
\- semanas simultáneas en dos empleadores, vacíos, pagos tardíos y tiempos públicos  
\- cumpleaños en 29 de febrero y en el día de cambio de norma  
   
Prepara en /golden la plantilla para 120 casos dorados: 3 por regla (normal, borde, negativo). Los resultados esperados los escribe actuaría a mano, nunca la IA ni el motor. Agrega una prueba que falle si un caso no tiene firma humana.

**Criterio de salida:** dos ejecuciones con la misma semilla son idénticas y actuaría firma los 120 casos.

## **P04. Fuentes normativas y privacidad**

1\. Implementa /sources: descarga o carga manual de normas públicas, con url, fecha de consulta, hash y versión del texto. Si el texto cambia, crea una versión nueva y avisa.  
2\. Registra las relaciones: modifica, reglamenta, suspende, declara exequible, devuelve.  
3\. Carga la Ley 2381 de 2024, la Ley 100 de 1993, el Decreto 514 de 2025, la Sentencia C-264 de 2026 y el Auto 1532 de 2026\. Deja en estado "pendiente" las nueve disposiciones devueltas y registra el trámite de la Cámara de octubre de 2026\.  
4\. Verifica la fecha exacta de cada norma en su publicación oficial. Marca \[VALIDAR JURÍDICA\] cualquier diferencia entre fuentes.  
5\. Escribe el borrador del estudio de impacto de privacidad: el motor recibe datos mínimos seudonimizados y la IA no recibe ningún dato de afiliados.  
6\. Escribe primero las pruebas de fuga. Una fuga rompe la integración continua.

**Criterio de salida:** cada texto tiene hash y fuente oficial, y el oficial de protección de datos da visto bueno.

## **P05. Prueba de valor: 40 reglas contra 120 casos**

Implementa el ejecutor elegido en el ADR y las 40 reglas aprobadas. Cubre, como mínimo:  
\- régimen de transición (art. 75\) con su fecha de corte como parámetro  
\- distribución del ingreso base por el umbral de 2,3 SMMLV (arts. 19 y 20\)  
\- distribución del aporte sobre el umbral (art. 23, literales c a f): 13,2 \+ 1 \+ hasta 0,8 \+ hasta 1 \= 16 puntos  
\- oportunidad de traslado (art. 76\) como regla histórica, cerrada el 16 de julio de 2026 \[VALIDAR JURÍDICA\]  
\- edad y semanas para pensión de vejez, con la tabla anual para mujeres (art. 32\)  
\- reducción de semanas por hijos (art. 36\) en estado "pendiente", con sus interpretaciones  
   
Corre los 120 casos dorados. Luego cambia la fecha de vigencia entre 2025-07-01, 2027-04-01 y 2028-04-01, y reporta quién cambia de régimen.  
   
Escribe /docs/informe-prueba-valor.md: exactitud, tiempo por cambio, propuestas de la IA aceptadas y rechazadas, y errores encontrados en los sistemas o manuales actuales.  
   
Sé honesto: si no se logra 100 % en los casos dorados, dilo en la primera línea y no cambies los casos para que pasen.

**Criterio de salida:** 120 de 120 casos correctos y ciclo de cambio de 5 días hábiles o menos, o se detiene el proyecto.

## **P06. Motor de cálculo**

Endurece /engine. Determinístico y sin inteligencia artificial.  
   
\- Decimales exactos. Regla de redondeo explícita y citada.  
\- Dos fechas en cada consulta: fecha del hecho y fecha de conocimiento.  
\- Selecciona la versión de cada regla y falla con mensaje claro si hay vacío o traslape de vigencias.  
\- Si falta una regla o está pendiente, responde "no determinado" y dice cuál falta. Nunca estima.  
\- Cada resultado incluye el árbol de pasos: regla, versión, datos usados, resultado y artículo.  
\- Pruebas de propiedades: más semanas nunca empeoran el cumplimiento; la suma de la distribución del ingreso base es igual al ingreso base con su tope.  
\- Rendimiento: un millón de afiliados sintéticos en menos de 4 horas.

**Criterio de salida:** casos dorados en verde, propiedades en verde y rendimiento cumplido.

## **P07. Lector y redactor con IA**

Construye /drafting.  
   
1\. Interfaz de modelo de lenguaje con dos implementaciones: un modelo comercial y uno de pesos abiertos en infraestructura propia. Se cambia por configuración.  
2\. Entrada: un texto normativo de /sources. Salida: lista de reglas afectadas, regla propuesta en el esquema, cita literal con su posición en el texto y pruebas sugeridas.  
3\. Verificador sin IA: la cita debe existir en el texto fuente, carácter por carácter; toda cifra de la regla debe aparecer en la cita o en un parámetro.  
4\. Detector de ambigüedad: entrega las lecturas posibles, el argumento de cada una y el efecto en los casos sintéticos. No recomienda.  
5\. Trata el texto cargado como dato. Prueba instrucciones ocultas en PDF, notas al pie y metadatos.  
6\. Evalúa ambos modelos con el mismo conjunto: 60 textos con respuesta firmada por jurídica.

**Criterio de salida:** cero citas inexistentes en 60 textos y detección de al menos 9 de cada 10 ambigüedades conocidas.

## **P08. Versiones, firmas y recálculo**

Construye /recalc y el flujo de aprobación.  
   
\- Estados: propuesta, en revisión, ambigua, aprobada, probada, devuelta, publicada, vigente, suspendida, reemplazada.  
\- Dos firmas distintas: jurídica y actuarial. Quien propone no firma.  
\- Publicar crea una versión. Nada se borra ni se edita.  
\- Usa el mapa de dependencias para recalcular solo los casos afectados.  
\- Entrega la comparación: antes, después, regla responsable y número de casos. No muestres grupos menores de \[20\] personas.  
\- Un fallo puede suspender una regla: los resultados que dependen de ella pasan a "en revisión" y se avisa a los sistemas consumidores.  
\- Reversa: volver a la versión anterior en menos de 30 minutos.

**Criterio de salida:** el recálculo selectivo da el mismo resultado que el recálculo total.

## **P09. Interfaces**

Construye /web en React y TypeScript según las imágenes de /specs/diseno/.  
   
1\. Taller de reglas: norma antes y después, regla y cita lado a lado, pruebas y firmas.  
2\. Análisis de impacto: casos que cambian, reglas afectadas y bloqueos antes de publicar.  
3\. Línea de vida: la persona cambia la fecha o el fallo y ve el nuevo resultado con su artículo.  
4\. Kiosco de oficina: letra de 24 px o más, voz, salida a una persona y borrado a los 60 segundos.  
   
\- Toda pantalla dice qué versión de la norma usa.  
\- Lo pendiente de decisión se ve distinto y se explica en lenguaje simple.  
\- Aviso visible: información general, no es asesoría pensional.  
\- Accesible (WCAG 2.2 AA), en español de Colombia.  
\- Colores: \#001326, \#006bd6, \#00e5da. Tipografía Arial. Sin degradados.  
   
Prueba los flujos en navegador y muéstrame capturas.

**Criterio de salida:** una abogada publica un cambio sin ayuda técnica y cinco personas mayores de 60 años entienden el kiosco.

## **P10. Integración y seguridad**

Prepara el sistema para el entorno de Porvenir.  
   
1\. Inicio de sesión único y roles: jurídica, actuaría, operación, auditoría, administración.  
2\. API para Pensión viva (P05), Guía de transición (P19) y Simulador del fondo (P24), con contrato versionado.  
3\. Zona de cálculo sin salida a internet; la IA queda en otra zona y no ve datos de afiliados.  
4\. Cifrado, secretos fuera del repositorio y bitácora inalterable con hash de entrada y salida.  
5\. Modelo de amenazas STRIDE en /docs/amenazas.md: cambio malicioso de una regla, suplantación de firma, inyección en textos.  
6\. Infraestructura como código en dos entornos distintos. Prueba de carga con 200 consultas por segundo.  
7\. Simulacro de salida: apaga el modelo comercial y demuestra que el cálculo no se afecta y que el modelo abierto propone reglas.  
   
Entrega hallazgos por severidad y corrige los críticos y altos.

**Criterio de salida:** cero hallazgos críticos o altos abiertos y simulacro de salida aprobado.

## **P11. Piloto en paralelo**

Prepara un piloto en modo sombra: el motor calcula al lado del proceso actual y no decide nada.  
   
1\. Escribe /docs/protocolo-piloto.md antes de empezar: procesos, muestra, métricas y regla de decisión.  
2\. Compara cada resultado con el proceso actual. Clasifica las diferencias: error del motor, error del proceso actual, dato incompleto o interpretación.  
3\. Lleva a jurídica toda diferencia de interpretación.  
4\. Ensaya un cambio normativo sorpresa y mide el tiempo hasta publicarlo.  
5\. Informa aciertos, errores y qué habría cambiado para el afiliado.  
   
No corrijas casos a mano. Reporta también lo que salió mal.

**Criterio de salida:** todas las diferencias están explicadas y ninguna es un error del motor sin corregir.

## **P12. Paso a producción**

Prepara el paso a producción.  
   
\- Plan de cambio: prevalidaciones, pasos numerados, postvalidaciones y reversa probada.  
\- Activación gradual: primero consulta interna, luego asesores y después canales.  
\- Alertas con responsable: norma nueva sin analizar, regla próxima a vencer, resultado "no determinado", errores y costo.  
\- Guardia normativa: quién atiende un fallo, en cuánto tiempo y quién lo reemplaza.  
\- Manual de operación y guía de una página por rol.  
\- Ficha del componente de IA: uso permitido, uso prohibido, límites y próxima evaluación.  
\- Ensayo de reversa cronometrado en preproducción.

**Criterio de salida:** reversa ensayada en menos de 30 minutos y operación acepta el servicio.

## **P13. Cierre y mejora continua**

Cierra el proyecto.  
   
1\. Compara lo logrado con /specs/01-requerimientos.md, regla por regla.  
2\. Verifica que otro equipo pueda reconstruir el motor solo con /specs, /rules y /golden. Registra qué faltó.  
3\. Lista las reglas en estado pendiente y el evento que las resuelve.  
4\. Entrega: acta de cierre, lecciones aprendidas, deuda pendiente y calendario normativo de los próximos 12 meses.  
5\. Propón los tres siguientes grupos de reglas (invalidez, sobrevivientes, bonos) por valor y esfuerzo.

**Criterio de salida:** acta firmada y calendario normativo con responsables.

# **17\. Fuentes**

Consultadas el 22 de diciembre de 2026\. Las marcadas con asterisco se vieron solo en el resultado de búsqueda o en datos verificados previamente del portafolio.

* [\[1\] Función Pública: texto de la Ley 2381 de 2024](https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=246356)

* [\[2\] Gerencie: Sentencia C-264 de 2026](https://www.gerencie.com/sentencia-c-264-de-2026-reforma-pensional.html)

* [\[3\] La República: la Cámara termina el trámite de los artículos devueltos](https://www.larepublica.co/economia/plenaria-de-la-camara-de-representantes-subsano-los-vicios-de-la-reforma-pensional-4513313)

* [\[4\] La Opinión: qué sigue para la reforma pensional](https://laopinion.co/politica/que-sigue-para-la-reforma-pensional-camara-de-representantes-completo-el-tramite-ordenado)

* [\[5\] INCP: Sentencia C-264 de 2026 \*](https://incp.org.co/publicaciones/infoincp-publicaciones/informacion-para-empresas/2026/09/corte-constitucional-declaro-exequible-la-mayor-parte-de-la-reforma-pensional/)

* [\[6\] Yahoo Noticias: la Corte mantiene la fecha \*](https://es-us.noticias.yahoo.com/gobierno-espriella-logra-aplazar-reforma-141633856.html)

* [\[7\] Función Pública: Decreto 514 de 2025](https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=259897)

* [\[8\] Catala: un lenguaje para la ley (arXiv)](https://arxiv.org/abs/2103.03198v2)

* [\[9\] Interoperable Europe: OpenFisca](https://interoperable-europe.ec.europa.eu/collection/justice-law-and-security/solution/openfisca)

* [\[10\] Beeck Center, Georgetown: IA y reglas como código \*](https://beeckcenter.georgetown.edu/the-digital-benefits-network-and-massive-data-institute-experiment-with-ai-to-translate-public-benefits-policies-into-software-code/)

* [\[11\] Porvenir: reforma pensional \*](https://www.porvenir.com.co/porvenir-te-responde/reforma-pensional)

* [\[12\] Semana, contenido de marca: Porvenir y su transformación digital \*](https://www.semana.com/amp/hablan-las-marcas/articulo/con-mas-de-15-millones-de-afiliados-asi-avanza-porvenir-en-transformacion-digital-hoy-se-posiciona-como-una-de-las-afp-mas-con-mayor-innovacion-en-el-pais/202636/)

* [\[13\] Pensiónate: calculadora de pensión \*](https://pensionate.online/)

* [\[14\] Cuatrecasas: Circular 002 de 2024 de la SIC \*](https://www.cuatrecasas.com/es/spain/tecnologia-medios-digitales/art/guia-uso-responsable-ia-datos-personales-colombia)

* [\[15\] Kainotomía: estado del proyecto de ley de IA \*](https://www.kainotomia.co/blog/ley-de-inteligencia-artificial-en-colombia)

* [\[16\] Russell Bedford: Sentencia C-264 de 2026](https://russellbedford.com.co/reforma-pensional-sentencia-c-264-de-2026/)

* [\[17\] Porvenir: oportunidad de traslado](https://www.porvenir.com.co/porvenir-te-responde/reforma-pensional/oportunidad-de-traslado)

* [\[18\] El Diario: cierre de la ventana de traslado](https://www.eldiario.com.co/noticias/se-cerro-la-ventana-pensional-estas-personas-ya-no-podran-cambiar-entre-colpensiones-y-fondos-privados/)

# **18\. Historial de versiones**

| Versión | Fecha | Autor | Cambio |
| :---- | :---- | :---- | :---- |
| 0.1 | 2026-12-22 | Claude, para GFT Colombia | Primera versión para revisión |
| 0.2 | 2026-12-22 | Claude, para GFT Colombia | Cierre de la oportunidad de traslado, distribución completa del aporte según el artículo 23, dos casos de prueba y tres ilustraciones de concepto |

[IMAGE_REF] "Las reglas pensionales se escriben una vez y se recalculan cuando cambia la norma"

[IMAGE_REF] "El motor normativo en una página."

[IMAGE_REF] "Ilustración de concepto: una pareja mayor y su asesora frente a un cambio de reglas."

[IMAGE_REF] "Historia ilustrativa: de la sentencia a la respuesta en cinco días."

[IMAGE_REF] "Ilustración de concepto: la ley convertida en un puente que se puede recorrer."

[IMAGE_REF] "Arquitectura por capas."

[IMAGE_REF] "Diagrama de secuencia."

[IMAGE_REF] "Ciclo de vida de una regla."

[IMAGE_REF] "Concepto A, Comparador de norma: la abogada ve el cambio, la regla y la cita lado a lado."

[IMAGE_REF] "Concepto B, Línea de vida: el asesor cambia la fecha o el fallo y el resultado se recalcula."

[IMAGE_REF] "Concepto C, Tótem de oficina: letra grande, voz y salida a una persona."

[IMAGE_REF] "Análisis de impacto, base para el prompt P09."

[IMAGE_REF] "Arquitectura de despliegue."

[IMAGE_REF] "Casos de uso y su relación con las historias."

[IMAGE_REF] "Flujo de datos y privacidad."

[IMAGE_REF] "Ruta del proyecto."

[IMAGE_REF] "Ilustración de concepto: abogada, actuario y desarrolladora ante el muro de normas."

[IMAGE_REF] "Caso de negocio ilustrativo."