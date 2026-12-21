import random
import pandas as pd


def generuj_towary(seed=42):
    """Generuje przykładowe towary magazynowe."""

    generator = random.Random(seed)

    nazwy = [
        "Filtr oleju",
        "Filtr powietrza",
        "Klocki hamulcowe",
        "Świeca zapłonowa",
        "Pasek rozrządu",
        "Tarcza hamulcowa",
        "Akumulator",
        "Pompa wody"
    ]

    liczby = [
        generator.randint(0, 100)
        for _ in nazwy
    ]

    return pd.DataFrame({
        "nazwa": nazwy,
        "liczba": liczby
    })


def przyjecie(df, nazwa, n):
    """Zwiększa stan magazynowy towaru."""

    if n < 1:
        raise ValueError("Ilość musi być większa od zera.")

    nazwa = nazwa.strip()

    if not nazwa:
        raise ValueError("Podaj nazwę towaru.")

    nowy_df = df.copy()

    maska = nowy_df["nazwa"] == nazwa

    if maska.any():
        indeks = nowy_df.index[maska][0]
        nowy_df.loc[indeks, "liczba"] += n

    else:
        nowy_towar = pd.DataFrame({
            "nazwa": [nazwa],
            "liczba": [n]
        })

        nowy_df = pd.concat(
            [nowy_df, nowy_towar],
            ignore_index=True
        )

    return nowy_df


def wydanie(df, nazwa, n):
    """Zmniejsza stan magazynowy towaru."""

    if n < 1:
        raise ValueError("Ilość musi być większa od zera.")

    nazwa = nazwa.strip()

    nowy_df = df.copy()

    maska = nowy_df["nazwa"] == nazwa

    if not maska.any():
        raise ValueError("Nie ma takiego towaru w magazynie.")

    indeks = nowy_df.index[maska][0]

    if nowy_df.loc[indeks, "liczba"] < n:
        raise ValueError(
            "Brak wystarczającej ilości towaru w magazynie."
        )

    nowy_df.loc[indeks, "liczba"] -= n

    return nowy_df
