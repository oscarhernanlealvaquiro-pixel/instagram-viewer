from io import BytesIO

import instaloader
import requests
import streamlit as st
from PIL import Image

USUARIO_SESION = ""  # <-- escribe aquí tu cuenta secundaria

st.set_page_config(page_title="Visor de Perfiles Instagram", page_icon="📸")
st.title("📸 Visor de Perfiles de Instagram")
st.caption("Herramienta personal • Solo perfiles públicos")

password = st.text_input("Contraseña", type="password", placeholder="Escribe la contraseña")
if password != "perfil123":
    st.warning("Escribe la contraseña correcta para continuar")
    st.stop()


@st.cache_data(ttl=600, show_spinner=False)  # guarda el resultado 10 minutos
def obtener_perfil(username, sesion):
    L = instaloader.Instaloader(max_connection_attempts=1)
    if sesion:
        L.load_session_from_file(sesion)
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


with st.form("busqueda"):
    username = st.text_input("Nombre de usuario de Instagram (sin @)", placeholder="ej: nasa")
    buscar = st.form_submit_button("Buscar perfil", type="primary", width="stretch")

if buscar:
    username = username.strip().lstrip("@").lower()
    if not username:
        st.warning("Escribe un nombre de usuario")
        st.stop()

    enlace = f"https://www.instagram.com/{username}/"

    try:
        with st.spinner("Buscando perfil..."):
            perfil = obtener_perfil(username, USUARIO_SESION)
    except FileNotFoundError:
        st.error(f"No hay sesión guardada. Ejecuta: instaloader --login={USUARIO_SESION}")
        st.stop()
    except Exception as e:
        st.warning("No se pudieron traer los datos.")
        st.link_button("Abrir perfil en Instagram", enlace)
        st.caption(f"Detalle técnico: {e}")
        st.stop()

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
    col1.metric("Seguidores", f"{perfil['seguidores']:,}")
    col2.metric("Seguidos", f"{perfil['seguidos']:,}")
    col3.metric("Publicaciones", f"{perfil['publicaciones']:,}")

    st.write(f"**Verificado:** {'✅ Sí' if perfil['verificado'] else '❌ No'}")
    st.write(f"**Cuenta privada:** {'🔒 Sí' if perfil['privada'] else '🌐 No'}")

    if perfil["link"]:
        st.text(f"Link externo: {perfil['link']}")

    st.caption(f"ID del perfil: `{perfil['id']}`")
    st.link_button("Abrir perfil en Instagram", enlace)
