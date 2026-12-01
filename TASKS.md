# TASKS · Tasación de viviendas para Banc Avellaner

> **La lista de tareas, en pasos pequeños.** El agente propone el desglose a partir de SPECS.md; el equipo lo aprueba.
> El agente marca `[x]` y añade la línea `Agente:` cuando los tests pasan. Una persona del equipo completa `Verificado por:`.

<!--
Formato de cada tarea (una tarea = algo que se implementa y verifica en una sola conversación):

- [ ] 1. Qué se hace, en una línea (R…, CA…)

Cuando el agente la termina:

- [x] 1. Qué se hace, en una línea (R…, CA…)
  - Agente: qué hizo y cómo lo comprobó (tests, fila de experimentos.csv).
  - Verificado por: nombre · cómo lo comprobó (diff leído, cifra recalculada a mano, pantalla revisada).
  - Fallos del agente: lo que hizo mal o fuera de SPECS y cómo lo detectasteis (si no hubo, "ninguno").

Pistas:
- Pedid el desglose de una fase cada vez, cuando su parte de SPECS.md esté escrita.
- La primera tarea de cada fase son los tests de sus criterios (CA…). Se revisan antes de implementar nada.
- En los experimentos, una tarea = una fila de SPECS.md §4.
-->

## Ejemplo resuelto

- [x] 0. Carga de datos, baseline, validación cruzada, modelo mínimo, entrenamiento y envío (R1-R7, CA1-CA4)
  - Agente: viene en la plantilla. `uv run pytest`: CA1-CA4, CM2, CM3, CM4 y CM7 en verde; CM1, CM5 y CM6 fallan.
  - Verificado por: profesorado · baseline recalculado a mano en CA2.

## Fase 1 · Limpieza (sesión 12)

- [x] 1. Escribir y revisar los tests de aceptación de la fase 1 (R8-R10)
  - Agente: añadidos los tests CA9-CA11 en `tests/acceptance/test_limpieza.py`. La ejecución dirigida da 2 fallos esperados (R8 y falta L1) y CA11 pasa; `uv run pytest -q` da 5 fallos: esos 2 y los CM1, CM5 y CM6 ya pendientes de otras fases.
  - Verificado por: @jesgonz · aprobó CA9-CA11.
- [x] 2. Implementar `limpiar_objetivo()` para eliminar las filas retiradas (R8)
  - Agente: filtra las filas `retirada` sin alterar columnas ni índices; CA9 pasa. La suite completa: 10 pasan y 4 fallan (CM1, CM5, CM6 y CA10; este último queda pendiente de L1).
  - Verificado por:
- [x] 3. Implementar la corrección de `superficie_construida` dentro del Pipeline de L1 (R9)
  - Agente: CA9-CA11 pasan en la ejecución dirigida; el Pipeline de L1 corrige solo cuando la superficie construida es 0 o supera 500 y la útil es positiva. La suite completa: 11 pasan y fallan CM1, CM5 y CM6, pendientes de otras fases.
  - Verificado por:
- [x] 4. Añadir y comparar la estrategia L1 frente a E1 en `experimentos.csv` (R10)
  - Agente: experimento ejecutado; L1 reduce el MAE medio en 18.305,55 € y mejora en 5 de 5 particiones. La decisión formal de aceptación queda en manos del equipo.
  - Verificado por:
- [x] 5. Actualizar la fase 1 de `SPECS.md` con las cifras y la conclusión de L1
  - Agente: comprobé que §4 y §10 registran L1 como aceptada, con MAE medio de 107.797 €, mejora de 18.306 € y 5 de 5 particiones.
  - Verificado por:

## Fase 2 · Transformaciones (sesión 12)

- [x] 6. Escribir los tests de aceptación de T2; una persona del equipo los revisa antes de implementar (R11-R12, CA5-CA8)
  - Agente: añadidos CA5-CA8 en `tests/acceptance/test_transformaciones.py`; tras implementar T2, los cuatro pasan.
  - Verificado por: @jesgonz · confirmó que CA5-CA8 corresponden a SPECS.md.
- [x] 7. Implementar T2 y compararla con E1 en `experimentos.csv`; el equipo decide si se acepta (R11-R12, CA5-CA8)
  - Agente: añadida la categorización y codificación one-hot dentro del Pipeline; CA5-CA8 pasan. El experimento mejora el MAE medio en 1.691,97 € y en 5 de 5 particiones; el equipo registró la aceptación en SPECS.md.
  - Verificado por:
- [x] 8. Escribir los tests de aceptación de T3; una persona del equipo los revisa antes de implementar (R13-R14, CA12-CA13)
  - Agente: añadidos CA12-CA13 en `tests/acceptance/test_t3.py`. Al escribirlos, CA12 fallaba porque T3 aún no existía y CA13 pasaba; el equipo aprobó los tests en la conversación.
  - Verificado por:
- [x] 9. Implementar T3 y compararla con L1 en `experimentos.csv`; el equipo decide si se acepta (R13-R14, CA12-CA13)
  - Agente: combinadas las preparaciones de L1 y T2; los 9 tests dirigidos de limpieza y transformaciones pasan. `uv run pytest -q`: 17 pasan y fallan CM1, CM5 y CM6, pendientes de otras fases. Frente a L1, T3 reduce el MAE medio en 357,68 € y mejora en 4 de 5 particiones; el equipo registró la aceptación en SPECS.md.
  - Verificado por:

## Fase 3 · Variables nuevas (entre sesiones)

## Fase 4 · Modelo y explicación (sesión 13)

## Cuadro de mando (entre sesiones y sesión 13)
