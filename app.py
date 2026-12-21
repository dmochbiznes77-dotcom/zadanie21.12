
import streamlit as st
import pandas as pd
import random


# ==============================
# LOGIKA MAGAZYNOWA
# ==============================

def generuj_towary(seed=42):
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
    if n < 1:
        raise ValueError("Ilość musi być większa od zera.")

    nazwa = nazwa.strip()

    nowy_df = df.copy()

    maska = nowy_df["nazwa"] == nazwa

    if not maska.any():
        raise ValueError("Nie ma takiego towaru w magazynie.")

    indeks = nowy_df.index[maska][0]

    if nowy_df.loc[indeks, "liczba"] < n:
        raise ValueError("Brak wystarczającej ilości towaru.")

    nowy_df.loc[indeks, "liczba"] -= n

    return nowy_df


# ==============================
# INTERFEJS STREAMLIT
# ==============================

st.set_page_config(
    page_title="System magazynowy",
    page_icon="📦",
    layout="centered"
)

st.title("📦 System zarządzania magazynem")
st.write("Magazyn części samochodowych")

st.divider()


# Dane przechowywane w pamięci sesji
if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)


# Wyszukiwanie towarów
st.subheader("🔎 Wyszukiwanie towarów")

szukaj = st.text_input("Wpisz nazwę towaru")

df = st.session_state.towary

if szukaj:
    wyniki = df[
        df["nazwa"].str.contains(
            szukaj,
            case=False,
            na=False
        )
    ]
    st.dataframe(wyniki, use_container_width=True)
else:
    st.dataframe(df, use_container_width=True)


# Niski stan magazynowy
st.subheader("⚠️ Niski stan magazynowy")

niski_stan = df[df["liczba"] <= 10]

if not niski_stan.empty:
    st.warning("Towary z niskim stanem magazynowym:")
    st.dataframe(niski_stan, use_container_width=True)
else:
    st.success("Nie ma towarów z niskim stanem.")


st.divider()


# Formularz przyjęcia i wydania
st.subheader("Operacje magazynowe")

with st.form("formularz_magazynowy"):

    nazwa = st.text_input("Towar")

    ilosc = st.number_input(
        "Ilość",
        min_value=1,
        step=1,
        value=1
    )

    operacja = st.radio(
        "Rodzaj operacji",
        ["Przyjęcie", "Wydanie"]
    )

    zatwierdz = st.form_submit_button("Zatwierdź operację")


# Obsługa formularza
if zatwierdz:

    nazwa = nazwa.strip()

    if not nazwa:
        st.error("Wpisz nazwę towaru.")

    else:
        try:
            if operacja == "Przyjęcie":
                st.session_state.towary = przyjecie(
                    st.session_state.towary,
                    nazwa,
                    int(ilosc)
                )

                st.success("Przyjęcie wykonane poprawnie.")

            else:
                st.session_state.towary = wydanie(
                    st.session_state.towary,
                    nazwa,
                    int(ilosc)
                )

                st.success("Wydanie wykonane poprawnie.")

        except ValueError as blad:
            st.error(str(blad))


st.divider()


# Aktualny stan magazynu
st.subheader("📋 Aktualny stan magazynu")

st.dataframe(
    st.session_state.towary,
    use_container_width=True,
    hide_index=True
)


# Podsumowanie
st.subheader("📊 Podsumowanie magazynu")

col1, col2 = st.columns(2)

col1.metric(
    "Liczba rodzajów towarów",
    len(st.session_state.towary)
)

col2.metric(
    "Łączna liczba sztuk",
    int(st.session_state.towary["liczba"].sum())
)
