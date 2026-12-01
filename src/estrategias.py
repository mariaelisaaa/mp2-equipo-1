"""Estrategias que se comparan con validación cruzada (SPECS.md §4).

Cada estrategia es una fila de SPECS.md §4: una forma de preparar los datos y ajustar el modelo
que cambia UNA cosa respecto a su referencia. Su tipo es la fase de SPECS.md en la que está.
`uv run python -m src.experimentos` las evalúa todas y compara cada una con su referencia.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder

from src.baseline import BaselineMetroCuadrado

# El punto de partida (baseline y mínimo) y las cuatro fases de SPECS.md §4
TIPOS = ("baseline", "minimo", "limpieza", "transformacion", "caracteristica", "modelo")


@dataclass(frozen=True)
class Estrategia:
    nombre: str          # el Id de SPECS.md §4 en minúsculas y sin espacios: l1_superficie_corregida
    tipo: str            # uno de TIPOS: la fase de SPECS.md §4
    descripcion: str     # qué hace, en una frase
    crear: Callable[[], BaseEstimator]  # devuelve el modelo SIN entrenar
    referencia: str = ""  # nombre de la estrategia con la que se compara; vacío en baseline y mínimo


VARIABLES_MINIMO = ["superficie_construida", "habitaciones", "banos", "distancia_centro_km", "poblacion_zona"]


def modelo_minimo() -> Pipeline:
    """Regresión lineal con las variables numéricas que no tienen nulos, sin transformar (R5)."""
    seleccion = ColumnTransformer([("numericas", "passthrough", VARIABLES_MINIMO)])
    return Pipeline([("preparacion", seleccion), ("regresion", LinearRegression())])


def corregir_superficie_construida(datos: pd.DataFrame) -> pd.DataFrame:
    """Corrige la superficie construida cuando es 0 o supera 500 m² (R9)."""
    resultado = datos.copy()
    superficie = resultado["superficie_construida"]
    util = resultado["superficie_util"]
    corregir = (superficie.eq(0) | superficie.gt(500)) & util.gt(0)
    resultado.loc[corregir, "superficie_construida"] = util.loc[corregir]
    return resultado


def transformador_superficie() -> FunctionTransformer:
    """Crea el transformador de superficie usado por L1 y T3 (R9, R13)."""
    return FunctionTransformer(
        corregir_superficie_construida,
        validate=False,
        feature_names_out="one-to-one",
    )


def modelo_superficie_corregida() -> Pipeline:
    """Aplica la corrección de superficie dentro del Pipeline de L1 (R9)."""
    seleccion = ColumnTransformer([("numericas", "passthrough", VARIABLES_MINIMO)])
    return Pipeline(
        [
            ("correccion_superficie", transformador_superficie()),
            ("preparacion", seleccion),
            ("regresion", LinearRegression()),
        ]
    )


def categoria_planta(valor: object) -> str:
    """Convierte el valor de planta en una categoría acordada para T2 (R11)."""
    if pd.isna(valor):
        return "desconocido"

    texto = str(valor).strip().casefold()
    if texto in {"", "-", "nan"}:
        return "desconocido"

    categorias = {
        "bajo": "baja",
        "planta baja": "baja",
        "bj": "baja",
        "principal": "baja",
        "pral": "baja",
        "pral.": "baja",
        "pr": "baja",
        "entresuelo": "media",
        "entlo": "media",
        "entl.": "media",
        "en": "media",
        "ático": "alta",
        "atico": "alta",
        "at": "alta",
        "casa": "casa",
    }
    if texto in categorias:
        return categorias[texto]

    coincidencia = re.fullmatch(r"(?:planta\s+)?(\d+)(?:º|a|ª\s+planta)?", texto)
    if coincidencia is None:
        return "desconocido"

    numero = int(coincidencia.group(1))
    if numero <= 2:
        return "baja"
    if numero <= 6:
        return "media"
    return "alta"


def categorizar_planta(datos: pd.DataFrame) -> pd.DataFrame:
    """Añade la categoría acordada a la columna planta dentro del Pipeline (R11)."""
    resultado = datos.copy()
    resultado["planta"] = resultado["planta"].map(categoria_planta)
    return resultado


def modelo_planta_categorizada() -> Pipeline:
    """Añade la planta categorizada con one-hot al modelo mínimo (R11)."""
    categorizacion = FunctionTransformer(
        categorizar_planta,
        validate=False,
        feature_names_out="one-to-one",
    )
    seleccion = ColumnTransformer(
        [
            ("numericas", "passthrough", VARIABLES_MINIMO),
            ("planta", OneHotEncoder(handle_unknown="ignore"), ["planta"]),
        ]
    )
    return Pipeline(
        [
            ("categorizacion", categorizacion),
            ("preparacion", seleccion),
            ("regresion", LinearRegression()),
        ]
    )


def modelo_planta_y_superficie_corregida() -> Pipeline:
    """Combina la corrección de L1 con la preparación de planta de T2 (R13)."""
    modelo_planta = modelo_planta_categorizada()
    return Pipeline([("correccion_superficie", transformador_superficie()), *modelo_planta.steps])


ESTRATEGIAS: list[Estrategia] = [
    Estrategia("baseline", "baseline",
               "€/m² mediano de la zona × superficie construida", BaselineMetroCuadrado),
    Estrategia("modelo_minimo", "minimo",
               "Regresión lineal con las 5 variables numéricas sin nulos, sin transformar", modelo_minimo),
    Estrategia("l1_superficie_corregida", "limpieza",
               "Modelo mínimo con la superficie corregida",
               modelo_superficie_corregida, referencia="modelo_minimo"),
    Estrategia("t2_planta_categorizada", "transformacion",
               "Añade a E1 la planta categorizada con one-hot",
               modelo_planta_categorizada, referencia="modelo_minimo"),
    Estrategia("t3_planta_superficie_corregida", "transformacion",
               "Añade a L1 la planta categorizada de T2",
               modelo_planta_y_superficie_corregida, referencia="l1_superficie_corregida"),
]

# La estrategia que se entrena como modelo final (uv run python -m src.entrenar).
MODELO_FINAL = "modelo_minimo"


def buscar(nombre: str) -> Estrategia:
    """Devuelve la estrategia con ese nombre."""
    for estrategia in ESTRATEGIAS:
        if estrategia.nombre == nombre:
            return estrategia
    raise KeyError(f"No hay ninguna estrategia llamada {nombre!r} en ESTRATEGIAS")


def crear_modelo_final() -> BaseEstimator:
    """El modelo de MODELO_FINAL, sin entrenar."""
    return buscar(MODELO_FINAL).crear()
