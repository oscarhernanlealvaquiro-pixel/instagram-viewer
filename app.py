import requests
import streamlit as st

API = "https://graph.instagram.com"

st.set_page_config(page_title="Contenido del cliente", page_icon="📸")
st.title("📸 Contenido del cliente")

if st.text_input("Contraseña", type="password") != "perfil123":
    st.stop()

token = st.text_input("Token de acceso de Instagram", type="password").strip()
if not token:
    st.stop()


def pedir(ruta, **params):
    r = requests.get(
        f"{API}/{ruta}", params={**params, "access_token": token}, timeout=15
    )
    datos = r.json()
    if "error" in datos:
        st.error(datos["error"].get("message", "Error de Instagram"))
        st.stop()
    return datos


perfil = pedir(
    "me",
    fields="username,name,profile_picture_url,followers_count,follows_count,media_count",
)

if perfil.get("profile_picture_url"):
    st.image(perfil["profile_picture_url"], width=150)
st.subheader(f"@{perfil['username']}")
st.text(perfil.get("name", ""))

c1, c2, c3 = st.columns(3)
c1.metric("Seguidores", perfil.get("followers_count", "N/A"))
c2.metric("Seguidos", perfil.get("follows_count", "N/A"))
c3.metric("Publicaciones", perfil.get("media_count", "N/A"))

posts = pedir(
    "me/media",
    fields="id,caption,media_type,media_url,thumbnail_url,permalink,timestamp,like_count,comments_count",
    limit=50,
)["data"]

for p in posts:
    st.divider()
    url = p.get("media_url")
    if url and p["media_type"] == "VIDEO":
        st.video(url)
    elif url:
        st.image(url)
    st.text(p.get("caption", "Sin texto"))
    st.caption(
        f"{p['timestamp'][:10]} · ❤️ {p.get('like_count', 'N/A')} · 💬 {p.get('comments_count', 'N/A')}"
    )
    st.link_button("Ver en Instagram", p["permalink"])
