"""Tests de aceptación de la fase 1 (criterios CA9-CA11 de SPECS.md)."""
import numpy as np
import pandas as pd
import pytest
from scipy import sparse

from src.datos import limpiar_objetivo


@pytest.mark.criterio("CA9")
def test_limpia_objetivo_conserva_solo_ventas_y_todas_las_columnas():
    datos = pd.DataFrame(
        {
            "estado_operacion": ["vendida", "retirada", "vendida"],
            "precio": [100_000, 120_000, 150_000],
            "particion": ["1", "2", "validacion"],
        },
        index=[10, 11, 12],
    )

    resultado = limpiar_objetivo(datos)

    pd.testing.assert_frame_equal(resultado, datos.loc[[10, 12]])


@pytest.mark.criterio("CA10")
def test_corrige_superficie_construida_en_estrategia_l1():
    from sklearn.pipeline import Pipeline

    from src.estrategias import buscar

    datos = pd.DataFrame(
        {
            "superficie_construida": [0.0, 600.0, 500.0, 600.0],
            "superficie_util": [65.0, 72.0, 80.0, 0.0],
            "habitaciones": [1, 2, 3, 4],
            "banos": [1, 1, 2, 2],
            "distancia_centro_km": [1.0, 2.0, 3.0, 4.0],
            "poblacion_zona": [10_000, 20_000, 30_000, 40_000],
        }
    )
    modelo = buscar("l1_superficie_corregida").crear()
    assert isinstance(modelo, Pipeline)
    modelo.fit(datos, np.array([100_000.0, 200_000.0, 300_000.0, 400_000.0]))

    preparacion = modelo[:-1]
    nombres = preparacion.get_feature_names_out()
    columna = next(
        (i for i, nombre in enumerate(nombres) if nombre.endswith("superficie_construida")),
        None,
    )
    assert columna is not None, "La preparación debe conservar la variable de superficie construida"
    transformados = preparacion.transform(datos)
    if sparse.issparse(transformados):
        transformados = transformados.toarray()
    np.testing.assert_allclose(transformados[:, columna], [65.0, 72.0, 500.0, 600.0])


@pytest.mark.criterio("CA11")
def test_regla_de_aceptacion_de_limpieza_compara_con_la_referencia():
    from src.experimentos import comparar_con_referencia

    referencia = [100.0] * 5
    resultados = pd.DataFrame(
        [
            {"estrategia": "modelo_minimo", "referencia": "", **dict(zip(
                [f"mae_p{i}" for i in range(1, 6)], referencia
            ))},
            {"estrategia": "l1_caso_aceptado", "referencia": "modelo_minimo", **dict(zip(
                [f"mae_p{i}" for i in range(1, 6)], [90.0, 90.0, 90.0, 90.0, 110.0]
            ))},
            {"estrategia": "l1_caso_descartado", "referencia": "modelo_minimo", **dict(zip(
                [f"mae_p{i}" for i in range(1, 6)], [90.0, 90.0, 90.0, 100.0, 100.0]
            ))},
        ]
    )

    comparados = comparar_con_referencia(resultados).set_index("estrategia")
    aceptado = comparados.loc["l1_caso_aceptado"]
    descartado = comparados.loc["l1_caso_descartado"]

    assert aceptado["mejora_media"] == pytest.approx(6.0)
    assert int(aceptado["particiones_mejor"]) == 4
    assert aceptado["mejora_media"] > 0 and int(aceptado["particiones_mejor"]) >= 4
    assert descartado["mejora_media"] == pytest.approx(6.0)
    assert int(descartado["particiones_mejor"]) == 3
    assert not (descartado["mejora_media"] > 0 and int(descartado["particiones_mejor"]) >= 4)
