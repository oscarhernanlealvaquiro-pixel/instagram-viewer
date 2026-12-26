from io import BytesIO

import instaloader
import requests
import streamlit as st
from PIL import Image

st.set_page_config(
    page_title="Visor de Perfiles Instagram",
    page_icon="📸",
    layout="centered",
)

st.title("📸 Visor de Perfiles de Instagram")
st.caption("Herramienta personal • Solo perfiles públicos")

# === CONTRASEÑA ===
password = st.text_input("Contraseña", type="password", placeholder="Escribe la contraseña")
if password != "perfil123":
    st.warning("Escribe la contraseña correcta para continuar")
    st.stop()


@st.cache_data(ttl=600, show_spinner=False)  # guarda el resultado 10 minutos
def obtener_perfil(username):
    L = instaloader.Instaloader(max_connection_attempts=1)
    p = instaloader.Profile.from_username(L.context, username)
    return {
        "usuario": p.username,
        "nombre": p.full_name,
        "bio": p.biography,
        "foto": p.profile_pic_url,
        "seguidores": p.followers,
        "seguidos": p.followees,
        "publicaciones": p.mediacount,
        "verificado": p.is_verified,
        "privada": p.is_private,
        "link": p.external_url,
        "id": p.userid,
    }


def format_num(n):
    """Formatea números de forma segura"""
    return "N/A" if n is None else f"{n:,}"


with st.form("busqueda"):
    username = st.text_input(
        "Nombre de usuario de Instagram (sin @)",
        placeholder="ej: nasa, cristiano, etc.",
    )
    buscar = st.form_submit_button("Buscar perfil", type="primary", width="stretch")

if buscar:
    username = username.strip().lstrip("@").lower()
    if not username:
        st.warning("Escribe un nombre de usuario")
        st.stop()

    enlace = f"https://www.instagram.com/{username}/"

    try:
        with st.spinner("Buscando perfil... espera unos segundos"):
            perfil = obtener_perfil(username)
    except Exception as e:
        st.warning("No se pudieron traer los datos sin iniciar sesión.")
        st.link_button("Abrir perfil en Instagram", enlace)
        st.caption(f"Detalle técnico: {e}")
        st.stop()

    # Foto de perfil
    try:
        r = requests.get(perfil["foto"], timeout=10)
        r.raise_for_status()
        st.image(Image.open(BytesIO(r.content)), width=200)
    except Exception:
        st.info("No se pudo cargar la foto de perfil")

    st.subheader(f"@{perfil['usuario']}")
    st.text(f"Nombre: {perfil['nombre'] or 'Sin nombre'}")
    st.text(f"Biografía: {perfil['bio'] or 'Sin biografía'}")

    col1, col2, col3 = st.columns(3)
    col1.metric("Seguidores", format_num(perfil["seguidores"]))
    col2.metric("Seguidos", format_num(perfil["seguidos"]))
    col3.metric("Publicaciones", format_num(perfil["publicaciones"]))

    st.write(f"**Verificado:** {'✅ Sí' if perfil['verificado'] else '❌ No'}")
    st.write(f"**Cuenta privada:** {'🔒 Sí' if perfil['privada'] else '🌐 No'}")

    if perfil["link"]:
        st.text(f"Link externo: {perfil['link']}")

    st.caption(f"ID del perfil: `{perfil['id']}`")
    st.link_button("Abrir perfil en Instagram", enlace)
