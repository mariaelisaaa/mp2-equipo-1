# SPECS · Tasación de viviendas para Banc Avellaner

> **Qué construimos.** Lo escribe el equipo; el agente lo lee pero no lo edita. Las indicaciones entre `<!-- -->` son de la plantilla: borradlas cuando escribáis cada sección. Lo marcado como **ejemplo resuelto** ya está implementado y testeado: no lo borréis, ampliadlo.

## 1. Objetivo

## 2. Usuarios y preguntas

## 3. Datos de entrada y problemas

Lo encontramos con `notebooks/exploracion.ipynb`. Entrenamiento: 6.237 filas. Test: 4.002.

| Id | Columna | Qué pasa (con cifras) | Por qué importa | Fase |
| --- | --- | --- | --- | --- |
| P1 | `estado_operacion` | 620 filas (10 %) son anuncios retirados, que no se vendieron. El test solo tiene ventas | Su precio es lo que se pedía, no lo que se pagó | 1 · Limpieza |
|  |  |  |  |  |
| P2 | planta | En las 4.987 filas de las particiones 1–5 hay 191 valores vacíos y distintas formas de escribir una planta, como 3º, 3ª planta y Planta 3 | Es necesario interpretar esos formatos para incorporar la planta al modelo | 2 · Transformaciones |

## 4. Estrategias y experimentos

**Regla de decisión** (escrita antes de ejecutar nada):

Cómo leemos los resultados: `src.experimentos` da el MAE de cada partición (`mae_p1` … `mae_p5`). Comparamos cada estrategia con su referencia partición a partición, porque hay particiones más difíciles que otras para todas las estrategias a la vez.

### Punto de partida (ejemplo resuelto)

| Id | Tipo | Qué cambia | Referencia | Hipótesis | MAE medio ± sd | Mejora media · particiones | Conclusión |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E0 | baseline | €/m² mediano de la zona × superficie construida | — | — |  | — | La tasación que hay que batir |
| E1 | minimo | Regresión lineal con `superficie_construida`, `habitaciones`, `banos`, `distancia_centro_km` y `poblacion_zona`, sin transformar | — | *Vuestra hipótesis: ¿mejor o peor que E0? ¿Por qué?* |  | — |  |

### Fase 1 · Limpieza

| Id | Tipo | Qué cambia | Referencia | Hipótesis | MAE medio ± sd | Mejora media · particiones | Conclusión |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L1 | limpieza | Modelo mínimo con la superficie corregida | E1 | Mejora: las superficies de 1.500 m² inflan la tasación | 107.797 € ± 3.449 € | 18.306 € · 5 de 5 | Aceptada |

### Fase 2 · Transformaciones

| Id | Tipo | Qué cambia | Referencia | Hipótesis | MAE medio ± sd | Mejora media · particiones | Conclusión |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T1 | transformacion | Añade la zona como categoría | L1 | Mejora mucho: en Pedralbes el m² vale el triple que en Nou Barris |  |  |  |
| T2 | transformacion | Añade a E1 la planta categorizada con one-hot | E1 | Añadir la categoría de planta reducirá el MAE frente a E1 porque la altura puede aportar información sobre el precio que las variables actuales no recogen | 124.411 € ± 3.790 € | 1.692 € · 5 de 5 | Aceptada |
| T3 | transformacion | Añade a L1 la planta categorizada de T2 | L1 | Añadir la categoría de planta a L1 reducirá el MAE porque la altura puede aportar información sobre el precio además de la superficie corregida | 107.440 € ± 3.594 € | 358 € · 4 de 5 | Aceptada |

### Fase 3 · Variables nuevas

| Id | Tipo | Qué cambia | Referencia | Hipótesis | MAE medio ± sd | Mejora media · particiones | Conclusión |
| --- | --- | --- | --- | --- | --- | --- | --- |
| N1 | caracteristica | Añade la relación baños / habitaciones | Última aceptada | *Vuestra hipótesis* |  |  |  |
|  |  |  |  |  |  |  |  |

### Fase 4 · Modelo

| Id | Tipo | Qué cambia | Referencia | Hipótesis | MAE medio ± sd | Mejora media · particiones | Conclusión |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M1 | modelo | Ridge con λ = 0,01 | Última aceptada | Igual que la regresión lineal: λ muy pequeño |  |  |  |
|  |  |  |  |  |  |  |  |

## 5. Salidas

| Fichero | Qué contiene | Lo escribe |
| --- | --- | --- |
| `reports/experimentos.csv` | Una fila por estrategia con su MAE por partición | `src.experimentos` |
| `models/modelo.joblib` | El modelo final entrenado con las particiones 1-5 | `src.entrenar` |
| `reports/metricas.json` | MAE y RMSE del baseline y del modelo en `validacion`, con IC 95 % | `src.entrenar` |
| `reports/predicciones_validacion.csv` | Precio real, predicción del modelo y del baseline de cada vivienda de `validacion` | `src.entrenar` |
| `entregables/envio_kaggle.csv` | Predicción de cada vivienda del test | `src.predecir` |

## 6. Requisitos

**Ejemplo resuelto: datos y validación**

- R1. `cargar_entrenamiento()` devuelve las 6.237 filas de `train_set.csv` con la columna `particion` de `particiones.csv`; `cargar_test()` devuelve las 4.002 del test. No se limpia nada al cargar. `limpiar_objetivo()` todavía no quita ninguna fila.
- R2. Baseline: la tasación de una vivienda es el €/m² mediano de las operaciones de entrenamiento de su zona (el barrio en Barcelona; el municipio fuera de Barcelona o si falta el barrio) × su `superficie_construida`. Si la zona no tiene operaciones, el €/m² mediano global; si la vivienda no tiene superficie (vacía o 0), el precio mediano de su zona.
- R3. Validación cruzada: cada estrategia se entrena cinco veces, cada vez con cuatro de las particiones 1-5, y se mide el MAE en la que queda fuera. Las filas de `validacion` no se usan.
- R4. El error en `validacion` se da con un intervalo de confianza del 95 % por bootstrap percentil de las filas (2.000 remuestras, semilla 2026).
- R5. Modelo mínimo: regresión lineal con `superficie_construida`, `habitaciones`, `banos`, `distancia_centro_km` y `poblacion_zona`, sin transformar. Es la referencia de las estrategias.
- R6. El modelo final se entrena con las particiones 1-5 y se mide una vez en `validacion`, junto al baseline entrenado con las mismas filas.
- R7. El envío a Kaggle son las predicciones del modelo guardado para las 4.002 viviendas del test.
- R8. limpiar_objetivo() elimina únicamente las filas cuya estado_operacion sea retirada. Conserva las filas vendida y todas las columnas, incluida particion. Esta decisión depende exclusivamente de la fila.
- R9. superficie_construida se corrige dentro del Pipeline de L1: si vale 0 o supera 500 m² y existe una superficie_util positiva, se sustituye por superficie_util; en los demás casos conserva su valor original.
- R10. Una estrategia de limpieza se acepta si mejora la referencia en al menos 4 de las 5 particiones y baja el MAE medio; si no cumple ambos requisitos, se descarta y la última aceptada sigue siendo E1.
- R11. T2 añade a E1 la categoría de `planta`. Tras quitar espacios iniciales y finales y sin distinguir mayúsculas, reconoce números en las formas `3`, `3º`, `3a`, `3ª planta` y `Planta 3`: 0–2 es baja, 3–6 media y 7 o más alta. `Bajo`, `Planta baja`, `Bj`, `Principal`, `Pral`, `Pral.` y `PR` son baja; `Entresuelo`, `Entlo`, `Entl.` y `EN` son media; `Ático`, `Atico` y `At` son alta; `Casa` es casa. Los vacíos, `-`, `nan` y cualquier otro valor no reconocido son desconocido. La categoría se codifica con one-hot ajustado dentro del Pipeline; una categoría no vista durante el ajuste produce todos sus indicadores a 0.
- R12. T2 se acepta si baja el MAE medio respecto a E1 y mejora en al menos 4 de las 5 particiones; si no, se descarta.
- R13. T3 parte de L1 y añade la categorización y codificación one-hot de planta definidas en R11. Ambas preparaciones se aplican dentro del Pipeline. T3 se compara con L1 mediante las particiones 1–5.
- R14. T3 se acepta si baja el MAE medio respecto a L1 y mejora en al menos 4 de las 5 particiones; si no, se descarta.

**Cómo decidimos**

**Fase 1 · Limpieza**

**Fase 2 · Transformaciones**

**Fase 3 · Variables nuevas**

**Fase 4 · Modelo y explicación**

**Cuadro de mando**

## 7. Criterios de aceptación

**Ejemplo resuelto** (tests en `tests/acceptance/test_ejemplo_resuelto.py`)

- CA1 (R1). Hay 6.237 filas de entrenamiento; cada una está en `1`-`5` o en `validacion`, que tiene entre el 18 % y el 22 % de las filas, y ningún inmueble (`ref_catastral`) aparece en dos particiones.
- CA2 (R2). Con tres ventas de ejemplo (barrio A: 100 m² por 300.000 € y 50 m² por 200.000 €; Badalona: 80 m² por 160.000 €), el baseline tasa un piso de 60 m² en A en 210.000 €, uno de Badalona sin superficie en 160.000 €, uno de 100 m² en un barrio sin ventas en 300.000 € (€/m² global) y uno de A sin superficie en 250.000 €.
- CA3 (R3). La validación cruzada devuelve cinco errores, y cambiar el precio de las filas de `validacion` no los cambia.
- CA4 (R4). Con precios reales 100, 200, 300 y 400 y predicciones 110, 190, 330 y 400, el MAE es 12,5, su intervalo lo contiene y repetir el cálculo da el mismo intervalo.
- CA5 (R11). Para `0`, `2º`, `3a`, `Planta 6` y `7ª planta`, las categorías serán `baja`, `baja`, `media`, `media` y `alta`, respectivamente.
- CA6 (R11). Para `Bj`, `PR`, `Entresuelo`, `EN`, `Ático`, `Casa`, un valor vacío y `-`, las categorías serán, respectivamente: `baja`, `baja`, `media`, `media`, `alta`, `casa`, `desconocido` y `desconocido`.
- CA7 (R11). Si el codificador se ajusta con las categorías `baja` y `media`, al transformar una vivienda de categoría `alta` sus indicadores serán `baja = 0` y `media = 0`.
- CA8 (R12). Si E1 tiene MAE `[100, 100, 100, 100, 100]`, T2 con `[90, 90, 90, 90, 110]` se acepta: mejora en 4 particiones y su media es 94. T2 con `[90, 90, 90, 100, 100]` se descarta: también tiene media 94, pero solo mejora en 3 particiones.
- CA9 (R8). Con tres filas de estado `vendida`, `retirada` y `vendida`,
  limpiar_objetivo conserva la primera y la tercera, con todas sus columnas,
  incluida `particion`.
- CA10 (R9). Para los pares (superficie_construida, superficie_util)
  (0, 65), (600, 72), (500, 80) y (600, 0), las superficies construidas
  resultantes son 65, 72, 500 y 600, respectivamente.
- CA11 (R10). Si E1 tiene MAE [100, 100, 100, 100, 100], L1 con
  [90, 90, 90, 90, 110] se acepta: mejora en 4 particiones y su media
  es 94. L1 con [90, 90, 90, 100, 100] se descarta: su media también
  es 94, pero solo mejora en 3 particiones.
- CA12 (R13). Para una vivienda con superficie_construida 600, superficie_util 72 y planta 7ª planta, la preparación de T3 usa superficie_construida 72 y categoría de planta alta.
- CA13 (R14). Si L1 tiene MAE [100, 100, 100, 100, 100], T3 con [90, 90, 90, 90, 110] se acepta: mejora en 4 particiones y su media es 94. T3 con [90, 90, 90, 100, 100] se descarta: su media también es 94, pero solo mejora en 3 particiones.

**Vuestros criterios**

## 8. Fuera de alcance

- Modelos no lineales (árboles, *ensembles*, redes, k vecinos): llegan en las sesiones 14 y 15.
- Usar el test o sus precios públicos para entrenar o para elegir el modelo.

## 9. Preguntas abiertas

## 10. Decisiones
- 2026-12-01 · Aceptamos L1 · R9-R10 · El MAE medio baja de 126.103 € (E1) a 107.797 € y mejora en 5 de 5 particiones.
- 2026-12-01 · Aceptamos T2 · R11-R12 · El MAE medio baja de 126.103 € (E1) a 124.411 € y mejora en 5 de 5 particiones.
- 2026-12-01 · Aceptamos T3 · R13-R14 · El MAE medio baja de 107.797 € (L1) a 107.440 € y mejora en 4 de 5 particiones.