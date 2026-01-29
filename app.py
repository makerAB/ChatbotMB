import os
import streamlit as st
from groq import Groq

# ------------------ Nastavitve strani ------------------
st.set_page_config(page_title="Maribor klepetalnik", page_icon="💬")
st.title("Klepetalnik o Mariboru")
st.caption("Odgovarjam samo o Mariboru in vsebini te strani.")

# ------------------ KONTEKST (znanje bota) ------------------
# Tukaj prilepi besedilo iz tvoje Google Sites strani (O mestu, znamenitosti, zgodovina, zanimivosti...).
KONTEKST_MARIBOR = """
Maribor je drugo največje mesto v Sloveniji in leži ob reki Dravi. Znano je po svoji bogati zgodovini, kulturi in vinogradniški tradiciji. V mestu se nahaja najstarejša trta na svetu, ki je vpisana v Guinnessovo knjigo rekordov. Maribor je tudi pomembno univerzitetno središče in športno mesto, saj je obdan s Pohorjem, ki ponuja številne možnosti za rekreacijo in turizem. Mesto združuje prijetno mestno življenje z naravo in predstavlja pomembno kulturno ter gospodarsko središče vzhodne Slovenije. 
V starem mestnem jedru ob Lentu raste najstarejša trta na svetu, ki je stara več kot 400 let. Vpisana je v Guinnessovo knjigo rekordov in še danes rodi grozdje. Trta predstavlja simbol vinogradniške tradicije Štajerske in je pomembna turistična znamenitost mesta.
Lent je najstarejši del Maribora, ki leži ob reki Dravi. Znamenit je po ozkih ulicah, starih hišah in številnih kulturnih prireditvah, kot je Festival Lent. Tu se nahaja tudi Hiša Stare trte, kjer si lahko obiskovalci ogledajo zgodovino vinogradništva. 
Piramida in Kalvarija sta dva hriba nad mestom, s katerih je čudovit razgled na Maribor in okolico. Piramida je znana po ostankih starega gradu, Kalvarija pa po kapelicah križevega pota. Obe sta priljubljeni izletniški točki za domačine in turiste. 
Piramida in Kalvarija sta dva hriba nad mestom, s katerih je čudovit razgled na Maribor in okolico. Piramida je znana po ostankih starega gradu, Kalvarija pa po kapelicah križevega pota. Obe sta priljubljeni izletniški točki za domačine in turiste. 
Nogometni klub NK Maribor je eden najuspešnejših slovenskih klubov. Njihov stadion Ljudski vrt se nahaja blizu mestnega središča in gosti številne tekme ter prireditve. Klub ima veliko navijačev in pomembno vlogo v športnem življenju mesta. 
Če želte videti slike ali predstavitev maribora v obliki videja, imate to v odvihku galerija.
""".strip()

# ------------------ Varnost: API ključ ------------------
# Lokalno: lahko imaš GROQ_API_KEY v .env (ne gre na GitHub)
# Na Streamlit Cloud: dodaš GROQ_API_KEY v Secrets
api_key = None
if "GROQ_API_KEY" in st.secrets:
    api_key = st.secrets["GROQ_API_KEY"]
else:
    api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Manjka GROQ_API_KEY.")
    st.stop()

client = Groq(api_key=api_key)

# ------------------ Off-topic pravilo ------------------
OFFTOPIC_ODG = (
    "Hvala za vprašanje!\n\n"
    "Žal sem klepetalnik, specializiran **izključno za Maribor** in vsebino te spletne strani. "
    "Za druga področja žal nimam informacij.\n\n"
    "Poskusi vprašati npr. o znamenitostih, zgodovini, Dravi, Lentu, Pohorju, prireditvah ali zanimivostih v Mariboru."
)

def je_v_temi(vprasanje: str) -> bool:
    v = vprasanje.lower()
    kljucne = [
        "maribor", "drava", "lent", "pohorje", "trta", "stara trta", "guinness",
        "znamenit", "grad", "glavni trg", "univerza", "festival", "zgodovina",
        "kultura", "turizem", "ogled", "priredit", "mesto", "hej", "zdravo", "mesto", "vreme", "Slovenija", "mb"
    ]
    return any(k in v for k in kljucne)

#Spomin seje (ob osvežitvi se izbriše
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Živjo! Sem klepetalnik o **Mariboru**. "
                "Vprašaj me karkoli o mestu (znamenitosti, zgodovina, Drava, Lent, Pohorje…)."
            ),
        }
    ]

# Gumb za ročni reset
if st.button("Počisti pogovor"):
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Pogovor je počiščen. Kako ti lahko pomagam glede Maribora?"
        }
    ]
    st.rerun()

# Prikaz zgodovine pogovora
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Vnos uporabnika
user_input = st.chat_input("Vpiši vprašanje ...")

if user_input:
    # shrani user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Off-topic filter
    if not je_v_temi(user_input):
        odgovor = OFFTOPIC_ODG
    else:
        # Sistemska navodila: samo slovensko + samo kontekst + vljudno zavrni, če ni podatka
        system_prompt = f"""
Ti si prijazen turistično-informativni asistent za spletno stran o Mariboru.
Pravila (zelo pomembno):
- Odgovarjaj IZKLJUČNO v pravilni slovenščini ter slovnično pravilno!!!!!!
- Odgovarjaj SAMO na osnovi podanega konteksta "KONTEKST" ali karšnakoli vprašanja o mariboru.
- Če v kontekstu ni dovolj informacij, to jasno povej in predlagaj, kaj naj uporabnik vpraša drugače.
- Ne izmišljaj si dejstev in ne dodajaj podatkov izven konteksta.
- Odgovori naj bodo pregledni (kratki odstavki ali alineje).

KONTEKST:
{KONTEKST_MARIBOR}
""".strip()

        # Zgradimo sporočila: system + zgodovina (da bot razume podvprašanja)
        model_messages = [{"role": "system", "content": system_prompt}] + st.session_state.messages

        try:
            resp = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=model_messages,
            )
            odgovor = resp.choices[0].message.content.strip()
        except Exception as e:
            odgovor = f"Prišlo je do napake pri klicu modela: {e}"

    # shrani assistant odgovor
    st.session_state.messages.append({"role": "assistant", "content": odgovor})
    with st.chat_message("assistant"):
        st.markdown(odgovor)
