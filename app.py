import streamlit as st
import instaloader
from PIL import Image
import requests
from io import BytesIO

st.set_page_config(
    page_title="Visor de Perfiles Instagram",
    page_icon="📸",
    layout="centered"
)

st.title("📸 Visor de Perfiles de Instagram")
st.caption("Herramienta personal • Solo perfiles públicos")

# === PROTECCIÓN CON CONTRASEÑA (descomenta si quieres) ===
# password = st.text_input("Contraseña", type="password")
# if password != "1234":          # <-- cambia esta contraseña
#     st.warning("Contraseña incorrecta")
#     st.stop()

username = st.text_input(
    "Nombre de usuario de Instagram (sin @)",
    placeholder="ej: nasa, cristiano, etc."
)

buscar = st.button("Buscar perfil", type="primary", use_container_width=True)

if buscar or (username and len(username) > 0):
    if not username.strip():
        st.warning("Escribe un nombre de usuario")
    else:
        with st.spinner("Buscando perfil... espera unos segundos"):
            try:
                L = instaloader.Instaloader()
                profile = instaloader.Profile.from_username(L.context, username.strip())

                # Foto de perfil
                try:
                    response = requests.get(profile.profile_pic_url, timeout=10)
                    img = Image.open(BytesIO(response.content))
                    st.image(img, width=200)
                except Exception:
                    st.info("No se pudo cargar la foto de perfil")

                st.markdown(f"### @{profile.username}")
                st.write(f"**Nombre:** {profile.full_name}")
                
                if profile.biography:
                    st.write(f"**Biografía:** {profile.biography}")
                else:
                    st.write("**Biografía:** Sin biografía")

                col1, col2, col3 = st.columns(3)
                col1.metric("Seguidores", f"{profile.followers:,}")
                col2.metric("Seguidos", f"{profile.followees:,}")
                col3.metric("Publicaciones", f"{profile.mediacount:,}")

                st.write(f"**Verificado:** {'✅ Sí' if profile.is_verified else '❌ No'}")
                st.write(f"**Cuenta privada:** {'🔒 Sí' if profile.is_private else '🌐 No'}")

                if profile.external_url:
                    st.write(f"**Link externo:** {profile.external_url}")

                st.caption(f"ID del perfil: `{profile.userid}`")

            except Exception as e:
                st.error(
                    "No se pudo obtener el perfil.\n\n"
                    "Posibles causas:\n"
                    "- El usuario no existe\n"
                    "- La cuenta es privada\n"
                    "- Instagram está limitando las consultas temporalmente\n\n"
                    f"Detalle: {str(e)}"
                )
