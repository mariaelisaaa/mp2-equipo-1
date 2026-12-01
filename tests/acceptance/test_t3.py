"""Tests de aceptación de T3: superficie corregida y planta (CA12-CA13)."""

import numpy as np
import pandas as pd
import pytest
from scipy import sparse

from src.estrategias import buscar
from src.experimentos import comparar_con_referencia


@pytest.mark.criterio("CA12")
def test_t3_corrige_superficie_y_categoriza_planta():
    datos = pd.DataFrame(
        {
            "superficie_construida": [600.0],
            "superficie_util": [72.0],
            "planta": ["7ª planta"],
            "habitaciones": [2],
            "banos": [1],
            "distancia_centro_km": [3.0],
            "poblacion_zona": [20_000],
        }
    )
    modelo = buscar("t3_planta_superficie_corregida").crear()
    modelo.fit(datos, [100_000.0])
    preparacion = modelo[:-1]
    transformados = preparacion.transform(datos)
    if sparse.issparse(transformados):
        transformados = transformados.toarray()
    nombres = preparacion.get_feature_names_out()

    superficies = [i for i, nombre in enumerate(nombres) if nombre.endswith("superficie_construida")]
    plantas = [i for i, nombre in enumerate(nombres) if "planta" in nombre.lower()
               and nombre.lower().endswith("alta")]
    assert len(superficies) == 1
    assert len(plantas) == 1
    assert transformados[0, superficies[0]] == pytest.approx(72.0)
    assert transformados[0, plantas[0]] == pytest.approx(1.0)


@pytest.mark.criterio("CA13")
def test_comparacion_de_t3_con_l1():
    columnas = [f"mae_p{i}" for i in range(1, 6)]
    casos = {
        "l1_superficie_corregida": [100, 100, 100, 100, 100],
        "t3_caso_aceptado": [90, 90, 90, 90, 110],
        "t3_caso_descartado": [90, 90, 90, 100, 100],
    }
    resultados = pd.DataFrame(
        [
            {
                "estrategia": nombre,
                "referencia": "" if nombre == "l1_superficie_corregida" else "l1_superficie_corregida",
                **dict(zip(columnas, errores)),
            }
            for nombre, errores in casos.items()
        ]
    )
    comparados = comparar_con_referencia(resultados).set_index("estrategia")

    for nombre, particiones_mejor in (("t3_caso_aceptado", 4), ("t3_caso_descartado", 3)):
        fila = comparados.loc[nombre]
        assert np.mean(casos[nombre]) == pytest.approx(94.0)
        assert fila["mejora_media"] == pytest.approx(6.0)
        assert int(fila["particiones_mejor"]) == particiones_mejor
