import streamlit as st
import pandas as pd

from magazyn import generuj_towary, przyjecie, wydanie


# Konfiguracja strony
st.set_page_config(
    page_title="System magazynowy",
    page_icon="📦",
    layout="centered"
)


# Nagłówek
st.title("📦 System zarządzania magazynem")
st.write("Magazyn części samochodowych")

st.divider()


# Generowanie danych tylko raz na sesję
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

    st.dataframe(
        wyniki,
        use_container_width=True,
        hide_index=True
    )
else:
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


# Dodatkowa funkcja: niski stan magazynowy
st.subheader("⚠️ Niski stan magazynowy")

niski_stan = df[df["liczba"] <= 10]

if not niski_stan.empty:
    st.warning("Niektóre towary mają niski stan magazynowy.")

    st.dataframe(
        niski_stan,
        use_container_width=True,
        hide_index=True
    )
else:
    st.success("Wszystkie towary mają odpowiedni stan.")


st.divider()


# Formularz operacji magazynowych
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

    zatwierdz = st.form_submit_button(
        "Zatwierdź operację"
    )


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

                st.success(
                    "Przyjęcie towaru wykonane poprawnie."
                )

            elif operacja == "Wydanie":

                st.session_state.towary = wydanie(
                    st.session_state.towary,
                    nazwa,
                    int(ilosc)
                )

                st.success(
                    "Wydanie towaru wykonane poprawnie."
                )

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


# Podsumowanie magazynu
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
