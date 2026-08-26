import requests
import streamlit as st
from styles import custom_css
from welcome import show_welcome_page
from categories import render_dashboard, render_category, render_ai_chat

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Розумна Медіатека", layout="wide")

st.markdown(custom_css, unsafe_allow_html=True)

# Ініціалізація стану сесії
if "is_logged_in" not in st.session_state: 
    st.session_state.is_logged_in = False
if "user_id" not in st.session_state: 
    st.session_state.user_id = None
if "username" not in st.session_state: 
    st.session_state.username = None
if "show_welcome" not in st.session_state: 
    st.session_state.show_welcome = True

if not st.session_state.is_logged_in:
    if st.session_state.show_welcome:
        show_welcome_page()
    else:
        st.title("Авторизація у Розумній Медіатеці")
        st.caption("Будь ласка, увійдіть або зареєструйтеся, щоб отримати доступ до особистих списків.")

        tab_login, tab_register = st.tabs(["Увійти", "Реєстрація"])

        with tab_login:
            with st.form(key="login_form"):
                l_username = st.text_input("Ім'я користувача", key="l_user")
                l_password = st.text_input("Пароль", type="password", key="l_pass")
                login_btn = st.form_submit_button("Увійти")

                if login_btn:
                    if not l_username.strip() or not l_password.strip():
                        st.error("Заповніть усі поля!")
                    else:
                        try:
                            res = requests.post(
                                f"{BACKEND_URL}/auth/login", 
                                json={"username": l_username.strip(), "password": l_password},
                                timeout=5
                            )
                            if res.status_code == 200:
                                data = res.json()
                                st.session_state.is_logged_in = True
                                st.session_state.user_id = data["user_id"]
                                st.session_state.username = data["username"]
                                st.success(f"Вітаємо, {data['username']}! Вхід успішний.")
                                st.rerun()
                            else:
                                err = res.json().get("detail", "Помилка входу.") if res.status_code != 500 else "Помилка сервера."
                                st.error(err)
                        except requests.exceptions.ConnectionError:
                            st.error("Немає зв'язку з бекендом FastAPI.")
                        except requests.exceptions.Timeout:
                            st.error("Таймаут відповіді від сервера.")

        with tab_register:
            with st.form(key="register_form"):
                r_username = st.text_input("Придумайте ім'я користувача", key="r_user")
                r_email = st.text_input("Введіть вашу електронну пошту", key="r_email")
                r_password = st.text_input("Придумайте пароль", type="password", key="r_pass")
                register_btn = st.form_submit_button("Зареєструватися")

                if register_btn:
                    if not r_username.strip() or not r_password.strip() or not r_email.strip():
                        st.error("Заповніть усі поля форми!")
                    elif len(r_username.strip()) < 3 or len(r_password.strip()) < 4:
                        st.error("Логін має бути від 3 символів, а пароль — від 4!")
                    elif "@" not in r_email or "." not in r_email:
                        st.error("Будь ласка, введіть коректний формат Email!")
                    else:
                        try:
                            res = requests.post(
                                f"{BACKEND_URL}/auth/register", 
                                json={"username": r_username.strip(), "email": r_email.strip().lower(), "password": r_password},
                                timeout=5
                            )
                            if res.status_code == 200:
                                st.success(res.json().get("message", "Реєстрація успішна!"))
                            else:
                                st.error(res.json().get("detail", "Помилка реєстрації."))
                        except requests.exceptions.ConnectionError:
                            st.error("Помилка з'єднання: бекенд-сервер вимкнено.")
                        except requests.exceptions.Timeout:
                            st.error("Таймаут відповіді від сервера.")
                            
        if st.button("Назад до опису системи"):
            st.session_state.show_welcome = True
            st.rerun()

else:
    st.sidebar.markdown(f"Ви увійшли як: **{st.session_state.username}**")
    
  
    if st.sidebar.button("Вийти з аккаунту", type="secondary"):
        st.session_state.clear()
        st.session_state.is_logged_in = False
        st.session_state.show_welcome = True
        st.rerun()
    
    st.title("Персональна Медіатека")

    menu = st.sidebar.radio(
        "Навігація по розділах:", 
        ["Головна сторінка", "Музика", "Анімаційні проєкти", "Книги", "Чат з ШІ-Агентом"]
    )

    if menu == "Головна сторінка":
        render_dashboard(BACKEND_URL)
    elif menu in ["Музика", "Анімаційні проєкти", "Книги"]:
        render_category(menu, BACKEND_URL)
    else:
        render_ai_chat(BACKEND_URL)