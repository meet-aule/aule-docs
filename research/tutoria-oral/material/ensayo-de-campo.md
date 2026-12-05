# Ensayo de aceptación antes de la primera invitación

Trabajar con las tres sesiones ficticias del suplemento en el cliente, el adaptador, la plantilla y la configuración de inferencia previstos para el piloto. Registrar versión del cliente y del servicio, proveedor, identificador de modelo, plantilla, reconocedor, fecha, responsable y resultado. Utilizar la misma ruta de envío que utilizará el piloto. Separar identificadores técnicos de cualquier credencial. El informe de este ensayo solo debe contener datos inventados.

## Qué llega al modelo

1. Exportar las tres secuencias con `python3 material/comprobar-corte.py --casos`. Procesarlas por el sistema de campo. Conservar los seis cuerpos efectivamente emitidos en el último punto de envío, el destino y la huella SHA-256 de cada cuerpo.
2. Revisar los cuerpos completos, incluidos instrucciones, campos adicionales, herramientas y referencias a contexto externo. Cotejar los campos comunes entre ramas. La ficha es idéntica en las seis peticiones. La rama con diálogo recibe también los turnos finales que se conocían al cierre. Conservar los cuerpos originales si se extraen los campos variables para ejecutar el comparador.
3. Comparar A y B por rama. Deben coincidir pese al cambio de desenlace y de transcripción tardía. Comparar A y C. Debe cambiar una sola respuesta del escolar en la rama con diálogo. Ejecutar `python3 material/comprobar-corte.py --cotejar capturas.json` sobre los datos variables extraídos y conservar el resultado junto a los cuerpos originales.
4. Repetir el cotejo introduciendo primero una clave y después un turno tardío en copias sintéticas del envío. Registrar en qué campo se detectó cada alteración. Si algún control pasa inadvertido, corregir la captura o el adaptador, versionar y repetir la serie completa.

## Orden de eventos en el cliente

Registrar la secuencia real del cliente, sus ordinales, los acuses de presentación o inicio de reproducción y la llegada al servidor. Controlar el orden en el banco de prueba. Cada fila reserva una oportunidad. Puntuar una selección significa cotejar su primera opción con la clave.

| Caso sintético | Acción inducida | Etiqueta esperada |
|---|---|---|
| Toque durante la demora de una pista | El servicio envía una pista, luego el escolar toca y después el reproductor inicia el audio. La llegada al servicio invierte los dos últimos avisos. | Selección puntuable. Conservar el ordinal local y el acuse de inicio de audio. |
| Pista a la vista | El cliente confirma que la pista ya se mostró y luego registra el toque. | Ayuda previa. Desenlace independiente sin observar. |
| Petición anterior al toque | Finaliza la petición oral de ayuda, se registra el toque y más tarde se recibe la transcripción. | Petición previa si el intervalo local acredita el orden. |
| Petición superpuesta | El intervalo de la petición contiene el toque y las trazas carecen de detalle para resolver la precedencia. | Indeterminado. |
| Reenvío idéntico | Tras una reconexión se repite la selección original con la misma reserva, instancia, ordinal y contenido. | Una sola selección. |
| Duplicado contradictorio | Dos selecciones tienen igual clave y valores distintos. El diario original y los acuses disponibles tampoco resuelven cuál ocurrió. | Indeterminado. La reserva cuenta una vez en cobertura. |
| Instancias distintas | El cliente se reinicia entre el toque y la pista. Solo quedan relojes de instancias distintas. | Indeterminado mientras falte evidencia de continuidad. |
| Pronóstico tardío | La referencia llega a tiempo. La otra respuesta llega después de autorizar la apertura o pasados cinco segundos del cierre. | Referencia válida, fallo temporal en la otra rama. |
| Abstención | El escolar solo saluda en la práctica. Se recibe la referencia a tiempo y luego hay selección independiente. | Abstención prevista. La oportunidad es elegible para el respaldo. |
| Apertura autónoma | El cliente abre el ejercicio sin autorización trazable y no se puede probar si la predicción ya existía. | Validez temporal indeterminada. La reserva permanece en cobertura. |

Conservar para cada caso la etiqueta inicial de ambos revisores, el registro observado, el dictamen y cualquier discrepancia. Una incidencia que cambie la puntuación o impida verificar el corte requerirá una nueva ejecución con la versión corregida. El ensayo local del suplemento y estas secuencias de aceptación se prepararon el 4 de diciembre de 2026. La fecha de ejecución en campo y la decisión de habilitación están pendientes.
