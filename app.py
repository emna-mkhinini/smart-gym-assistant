"""Interface Streamlit. Lancer avec : python -m streamlit run app.py"""
import tempfile
import time
from pathlib import Path

import cv2
import pandas as pd
import streamlit as st

from exercises import EXERCICES, Coach
from objectif import message_objectif
from pose import SuiviPose
from video import analyser_image, analyser_video, redimensionner

st.set_page_config(page_title="Smart Gym Assistant", page_icon="🏋️", layout="wide")
st.title("🏋️ Smart Gym Assistant")

source = st.sidebar.radio("Source", ["Vidéo", "Webcam"])
exercice = st.sidebar.selectbox("Exercice", ["Automatique", *EXERCICES])
objectif = st.sidebar.number_input("Objectif de répétitions", 1, 100, 10)
st.sidebar.info("Filmez de profil, avec le corps entier visible et une bonne lumière.")


def afficher_bilan(repetitions):
    """Affiche les chiffres de la séance et le détail de chaque répétition."""
    st.subheader("Bilan de la séance")
    if not repetitions:
        st.warning("Aucune répétition détectée. Vérifiez que le corps est visible de profil.")
        return
    tableau = pd.DataFrame(repetitions)
    bonnes = int((tableau["Conseil"] == "Bien !").sum())
    c1, c2, c3 = st.columns(3)
    c1.metric("Répétitions", len(tableau))
    c2.metric("Bien exécutées", f"{bonnes} / {len(tableau)}")
    c3.metric("Durée moyenne", f"{tableau['Durée (s)'].mean():.1f} s")
    st.info(message_objectif(len(tableau), objectif))
    for nom, nombre in tableau["Exercice"].value_counts().items():
        st.write(f"**{nom}** : {nombre} répétition(s)")
    st.dataframe(tableau, hide_index=True)
    st.download_button("Télécharger le bilan (CSV)",
                       tableau.to_csv(index=False).encode("utf-8-sig"), "bilan.csv")


if source == "Vidéo":
    fichier = st.file_uploader("Choisir une vidéo", type=["mp4", "mov", "avi", "mkv"])
    if fichier and st.button("Analyser", type="primary"):
        barre = st.progress(0.0, "Analyse en cours...")
        with tempfile.TemporaryDirectory() as dossier:
            entree = Path(dossier) / ("entree" + Path(fichier.name).suffix)
            sortie = Path(dossier) / "sortie.mp4"
            entree.write_bytes(fichier.getbuffer())
            try:
                coach = analyser_video(entree, exercice, sortie, progression=barre.progress)
                # Gardé en mémoire : Streamlit relance tout le script à chaque clic
                st.session_state.resultat = (fichier.name, sortie.read_bytes(), coach.repetitions)
            except ValueError as erreur:
                st.session_state.pop("resultat", None)
                st.error(str(erreur))
        barre.empty()
    if fichier and "resultat" in st.session_state:
        nom, video, repetitions = st.session_state.resultat
        if nom == fichier.name:
            st.video(video, width=500)
            afficher_bilan(repetitions)

else:
    if st.toggle("Démarrer la webcam"):
        st.session_state.seance = []
        capture, suivi, coach = cv2.VideoCapture(0), SuiviPose(), Coach(exercice)
        ecran, debut = st.empty(), time.time()
        try:
            if not capture.isOpened():
                st.error("Webcam introuvable ou déjà utilisée par une autre application.")
            while capture.isOpened():
                ok, image = capture.read()
                if not ok:
                    st.error("La webcam ne renvoie plus d'image.")
                    break
                image = redimensionner(image)
                analyser_image(image, suivi, coach, time.time() - debut)
                st.session_state.seance = coach.repetitions
                ecran.image(image, channels="BGR")
        finally:   # exécuté aussi quand on arrête la webcam
            capture.release()
            suivi.fermer()
    elif st.session_state.get("seance") is not None:
        afficher_bilan(st.session_state.seance)
