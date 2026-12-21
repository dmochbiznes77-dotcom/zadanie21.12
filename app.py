import streamlit as st
import pandas as pd
from datetime import datetime

from magazyn import generuj_towary, przyjecie, wydanie


# ==========================================
# KONFIGURACJA STRONY
# ==========================================

st.set_page_config(
    page_title="System magazynowy",
    page_icon="📦",
    layout="wide"
)


# ==========================================
# WYGLĄD APLIKACJI
# ==========================================

st.markdown("""
<style>
    .main {
        background-color: #f5f7fa;
    }

    h1 {
        color: #17365d;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #e0e5ec;
    }

    div[data-testid="stMetricValue"] {
        color: #17365d;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# NAGŁÓWEK
# ==========================================

st.title("📦 SYSTEM ZARZĄDZANIA MAGAZYNEM")

st.markdown(
    "### Magazyn części samochodowych"
)

st.caption(
    "Panel zarządzania stanem magazynowym | Wersja 1.0"
)

st.divider()


# ==========================================
# INICJALIZACJA DANYCH
# ==========================================

if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state.historia = []


df = st.session_state.towary


# ==========================================
# STATYSTYKI MAGAZYNU
# ==========================================

st.subheader("📊 Statystyki magazynu")

liczba_towarow = len(df)
liczba_sztuk = int(df["liczba"].sum())
niski_stan = int((df["liczba"] <= 10).sum())
liczba_operacji = len(st.session_state.historia)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "📦 Rodzaje towarów",
    liczba_towarow
)

col2.metric(
    "🔢 Łączna liczba sztuk",
    liczba_sztuk
)

col3.metric(
    "⚠️ Niski stan",
    niski_stan
)

col4.metric(
    "🔄 Operacje",
    liczba_operacji
)


st.divider()


# ==========================================
# WYSZUKIWARKA TOWARÓW
# ==========================================

st.subheader("🔎 Wyszukiwarka magazynowa")

szukaj = st.text_input(
    "Wpisz nazwę części samochodowej:",
    placeholder="Np. filtr oleju..."
)

if szukaj:
    wyniki = df[
        df["nazwa"].str.contains(
            szukaj,
            case=False,
            na=False,
            regex=False
        )
    ]
else:
    wyniki = df

st.dataframe(
    wyniki,
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Liczba znalezionych pozycji: {len(wyniki)}"
)


st.divider()


# ==========================================
# OPERACJE MAGAZYNOWE
# ==========================================

st.subheader("🔄 Operacje magazynowe")

col1, col2 = st.columns(2)

with col1:

    with st.form("formularz_magazynowy"):

        nazwa = st.text_input(
            "Towar",
            placeholder="Wpisz nazwę towaru"
        )

        ilosc = st.number_input(
            "Ilość",
            min_value=1,
            step=1,
            value=1
        )

        operacja = st.radio(
            "Rodzaj operacji",
            ["Przyjęcie", "Wydanie"],
            horizontal=True
        )

        zatwierdz = st.form_submit_button(
            "Zatwierdź operację",
            use_container_width=True
        )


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
                        f"Przyjęto {ilosc} szt. produktu: {nazwa}"
                    )

                else:

                    st.session_state.towary = wydanie(
                        st.session_state.towary,
                        nazwa,
                        int(ilosc)
                    )

                    st.success(
                        f"Wydano {ilosc} szt. produktu: {nazwa}"
                    )

                # Zapis historii tylko w pamięci sesji
                st.session_state.historia.append({
                    "data": datetime.now().strftime(
                        "%d.%m.%Y %H:%M:%S"
                    ),
                    "operacja": operacja,
                    "towar": nazwa,
                    "ilosc": int(ilosc)
                })

            except ValueError as blad:
                st.error(str(blad))


with col2:

    st.info("""
    **Informacje o operacjach**

    📥 Przyjęcie – zwiększa ilość towaru w magazynie.

    📤 Wydanie – zmniejsza ilość towaru w magazynie.

    ⚠️ System nie pozwala wydać większej ilości,
    niż aktualnie znajduje się w magazynie.

    📦 Nowy towar zostanie automatycznie dodany
    podczas przyjęcia.
    """)


st.divider()


# ==========================================
# NISKI STAN MAGAZYNOWY
# ==========================================

st.subheader("⚠️ Kontrola niskiego stanu magazynowego")

prog = st.slider(
    "Ustaw próg niskiego stanu:",
    min_value=1,
    max_value=50,
    value=10
)

aktualny_df = st.session_state.towary

produkty_niskie = aktualny_df[
    aktualny_df["liczba"] <= prog
]

if not produkty_niskie.empty:

    st.warning(
        f"Uwaga! {len(produkty_niskie)} produktów "
        "wymaga uzupełnienia."
    )

    st.dataframe(
        produkty_niskie,
        use_container_width=True,
        hide_index=True
    )

else:

    st.success(
        "Wszystkie produkty mają odpowiedni stan magazynowy."
    )


st.divider()


# ==========================================
# WYKRES STANU MAGAZYNOWEGO
# ==========================================

st.subheader("📈 Wykres stanów magazynowych")

wykres_df = (
    st.session_state.towary
    .sort_values("liczba", ascending=False)
    .head(8)
    .set_index("nazwa")
)

st.bar_chart(
    wykres_df["liczba"],
    color="#2878B5"
)


st.divider()


# ==========================================
# RANKING NAJWIĘKSZYCH ZAPASÓW
# ==========================================

st.subheader("🏆 TOP 5 – Największe zapasy")

ranking = (
    st.session_state.towary
    .sort_values("liczba", ascending=False)
    .head(5)
    .reset_index(drop=True)
)

ranking.index = ranking.index + 1

st.dataframe(
    ranking,
    use_container_width=True
)


st.divider()


# ==========================================
# HISTORIA OPERACJI
# ==========================================

st.subheader("📋 Historia operacji magazynowych")

if st.session_state.historia:

    historia_df = pd.DataFrame(
        st.session_state.historia
    )

    st.dataframe(
        historia_df.sort_values(
            "data",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    if st.button("🗑️ Wyczyść historię operacji"):

        st.session_state.historia = []

        st.rerun()

else:

    st.info(
        "Nie wykonano jeszcze żadnych operacji magazynowych."
    )


st.divider()


# ==========================================
# AKTUALNY STAN MAGAZYNU
# ==========================================

st.subheader("📦 Pełny aktualny stan magazynu")

st.dataframe(
    st.session_state.towary,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# STOPKA
# ==========================================

st.divider()

st.caption(
    "System magazynowy – projekt edukacyjny | "
    "Dane przechowywane wyłącznie w pamięci sesji."
)
