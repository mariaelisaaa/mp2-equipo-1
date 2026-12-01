"""Tests de aceptación de T2 (criterios CA5-CA8 de SPECS.md)."""
import numpy as np
import pandas as pd
import pytest
from scipy import sparse


def _datos_planta(valores: list[str]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "superficie_construida": [80.0] * len(valores),
            "habitaciones": [2] * len(valores),
            "banos": [1] * len(valores),
            "distancia_centro_km": [3.0] * len(valores),
            "poblacion_zona": [20_000] * len(valores),
            "planta": valores,
        }
    )


def _transformar_plantas(
    plantas_entrenamiento: list[str],
    plantas_nuevas: list[str] | None = None,
) -> tuple[list[str], np.ndarray]:
    from src.estrategias import buscar

    nuevas = plantas_entrenamiento if plantas_nuevas is None else plantas_nuevas
    modelo = buscar("t2_planta_categorizada").crear()
    modelo.fit(
        _datos_planta(plantas_entrenamiento),
        np.arange(1, len(plantas_entrenamiento) + 1, dtype=float),
    )
    preparacion = modelo[:-1]
    transformadas = preparacion.transform(_datos_planta(nuevas))
    if sparse.issparse(transformadas):
        transformadas = transformadas.toarray()
    return list(preparacion.get_feature_names_out()), np.asarray(transformadas)


def _indice_indicador(nombres: list[str], categoria: str) -> int:
    coincidencias = [
        indice
        for indice, nombre in enumerate(nombres)
        if "planta" in nombre.lower() and nombre.lower().endswith(categoria)
    ]
    assert len(coincidencias) == 1, (
        f"Se esperaba un indicador one-hot para {categoria!r}; nombres: {nombres}"
    )
    return coincidencias[0]


@pytest.mark.criterio("CA5")
def test_categoriza_las_plantas_numericas_en_los_tres_grupos():
    valores = ["0", "2º", "3a", "Planta 6", "7ª planta"]
    esperadas = ["baja", "baja", "media", "media", "alta"]
    nombres, transformadas = _transformar_plantas(valores)

    for fila, categoria in enumerate(esperadas):
        indice = _indice_indicador(nombres, categoria)
        assert transformadas[fila, indice] == pytest.approx(1.0)


@pytest.mark.criterio("CA6")
def test_categoriza_las_variantes_especiales_y_los_desconocidos():
    valores = ["Bj", "PR", "Entresuelo", "EN", "Ático", "Casa", "", "-"]
    esperadas = [
        "baja",
        "baja",
        "media",
        "media",
        "alta",
        "casa",
        "desconocido",
        "desconocido",
    ]
    nombres, transformadas = _transformar_plantas(valores)

    for fila, categoria in enumerate(esperadas):
        indice = _indice_indicador(nombres, categoria)
        assert transformadas[fila, indice] == pytest.approx(1.0)


@pytest.mark.criterio("CA7")
def test_categoria_no_vista_produce_ceros_en_los_indicadores_conocidos():
    nombres, transformadas = _transformar_plantas(
        ["0", "3"], plantas_nuevas=["7"]
    )

    for categoria in ("baja", "media"):
        indice = _indice_indicador(nombres, categoria)
        assert transformadas[0, indice] == pytest.approx(0.0)


@pytest.mark.criterio("CA8")
def test_regla_de_aceptacion_de_t2_compara_media_y_particiones():
    from src.experimentos import comparar_con_referencia

    columnas = [f"mae_p{i}" for i in range(1, 6)]
    referencia = [100.0] * 5
    resultados = pd.DataFrame(
        [
            {"estrategia": "modelo_minimo", "referencia": "", **dict(zip(columnas, referencia))},
            {
                "estrategia": "t2_caso_aceptado",
                "referencia": "modelo_minimo",
                **dict(zip(columnas, [90.0, 90.0, 90.0, 90.0, 110.0])),
            },
            {
                "estrategia": "t2_caso_descartado",
                "referencia": "modelo_minimo",
                **dict(zip(columnas, [90.0, 90.0, 90.0, 100.0, 100.0])),
            },
        ]
    )

    comparados = comparar_con_referencia(resultados).set_index("estrategia")
    aceptado = comparados.loc["t2_caso_aceptado"]
    descartado = comparados.loc["t2_caso_descartado"]

    assert aceptado["mejora_media"] == pytest.approx(6.0)
    assert int(aceptado["particiones_mejor"]) == 4
    assert aceptado["mejora_media"] > 0 and int(aceptado["particiones_mejor"]) >= 4
    assert descartado["mejora_media"] == pytest.approx(6.0)
    assert int(descartado["particiones_mejor"]) == 3
    assert not (descartado["mejora_media"] > 0 and int(descartado["particiones_mejor"]) >= 4)
