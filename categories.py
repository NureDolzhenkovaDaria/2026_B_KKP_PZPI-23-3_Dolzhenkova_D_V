import streamlit as st
import requests

def render_dashboard(BACKEND_URL):
    st.header(f"Вітаємо у твоїй медіатеці, {st.session_state.username}!")
    st.markdown(
        """
        <div style="background: linear-gradient(to right, #b3ffdd, #b4b8ff); padding: 25px; border-radius: 25px; border: 2px solid rgb(255, 194, 228); margin-bottom: 25px;">
            <h3 style="color: #5c0268; margin-top:0;">Про систему "Розумна Медіатека"</h3>
            <p style="color: #5c0268; font-size: 16px; font-weight: normal; text-transform: none;">
                Цей сервіс створено для структурування та інтелектуального обліку особистих списків цифрового контенту. 
                Система поєднує каталог треків, книг та анімації. Локальний ШІ-асистент здатен аналізувати 
                особисті оцінки, прогрес і нотатки, забезпечуючи глибокий змістовний пошук по всій твоїй базі даних.
            </p>
        </div>
        """, unsafe_allow_html=True
    )
    st.subheader("Поточний стан твоїх списків")
    
    count_music, count_anime, count_books = 0, 0, 0
    try:
        r_m = requests.get(f"{BACKEND_URL}/library/get/{st.session_state.user_id}/Музика", params={"status": "Всі"}, timeout=4)
        if r_m.status_code == 200: count_music = len(r_m.json())
        r_a = requests.get(f"{BACKEND_URL}/library/get/{st.session_state.user_id}/Анімаційні проєкти", params={"status": "Всі"}, timeout=4)
        if r_a.status_code == 200: count_anime = len(r_a.json())
        r_b = requests.get(f"{BACKEND_URL}/library/get/{st.session_state.user_id}/Книги", params={"status": "Всі"}, timeout=4)
        if r_b.status_code == 200: count_books = len(r_b.json())
    except Exception:
        pass

    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1: st.metric(label="Збережено треків", value=count_music)
    with col_m2: st.metric(label="Анімаційних тайтлів", value=count_anime)
    with col_m3: st.metric(label="Прочитаних/доданих книг", value=count_books)
    st.markdown("---")
    st.info("**Підказка:** Переходь до категорій контенту через ліве меню навігації для наповнення бази, або одразу відкрий вкладку ШІ-Агента, щоб шукати твори за змістом!")


def render_category(menu, BACKEND_URL):
    st.header(f"Керування категорією: {menu}")
    if menu == "Музика":
        creator_label = "Виконавець / Гурт"
        progress_label = "Кількість прослуховувань"
        status_options = ["Хочу послухати", "Слухаю часто", "В архіві"]
    elif menu == "Анімаційні проєкти":
        creator_label = "Студія / Режисер"
        progress_label = "Переглянуто серій"
        status_options = ["В планах", "В процесі", "Завершено"]
    else:
        creator_label = "Автор книги"
        progress_label = "Прочитано сторінок"
        status_options = ["Хочу прочитати", "Читаю", "Прочитано"]
        
    filter_options = ["Всі"] + status_options

    with st.form(key=f"add_form_{menu}", clear_on_submit=True):
        st.subheader("Додати новий елемент")
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Назва твору")
            creator = st.text_input(creator_label)
            status = st.selectbox("Статус", status_options)
        with col2:
            rating = st.slider("Твоя оцінка", min_value=1, max_value=10, value=5)
            progress = st.number_input(progress_label, min_value=0, step=1, value=0)
            review = st.text_area("Твої враження / Особисті нотатки")

        submit_button = st.form_submit_button(label="Зберегти в медіатеку")
        if submit_button:
            if title.strip() == "":
                st.error("Будь ласка, введи назву твору!")
            else:
                with st.spinner("Надсилання даних..."):
                    payload = {
                        "user_id": st.session_state.user_id, "title": title.strip(),
                        "creator": creator.strip(), "media_type": menu,
                        "status": status, "rating": rating, "progress": progress, "review": review
                    }
                    try:
                        response = requests.post(f"{BACKEND_URL}/library/add", json=payload, timeout=8)
                        if response.status_code == 200:
                            st.success(response.json().get("message", "Успішно збережено!"))
                            st.rerun()
                        else:
                            st.error(response.json().get("detail", "Помилка бекенду."))
                    except requests.exceptions.ConnectionError:
                        st.error("Помилка з'єднання з FastAPI!")
                    except requests.exceptions.Timeout:
                        st.error("Таймаут відповіді під час збереження.")

    st.markdown("---")
    st.subheader("Твій особистий список")
    f_col1, f_col2 = st.columns(2)
    with f_col1: status_filter = st.selectbox("Фільтр за статусом:", filter_options)
    with f_col2:
        sort_filter = st.selectbox(
            "Сортувати за:",
            {"updated_at": "Датою оновлення", "created_at": "Датою додавання", "rating": "Найвищою оцінкою", "title": "Алфавітом (А-Я)"}.keys(),
            format_func=lambda x: {"updated_at": "Датою оновлення", "created_at": "Датою додавання", "rating": "Найвищою оцінкою", "title": "Алфавітом (А-Я)"}[x]
        )

    try:
        response = requests.get(f"{BACKEND_URL}/library/get/{st.session_state.user_id}/{menu}", params={"status": status_filter, "sort_by": sort_filter}, timeout=5)
        if response.status_code == 200:
            items = response.json()
            if not items:
                st.info("У цій категорії з вибраними фільтрами поки порожньо.")
            else:
                for item in items:
                    status_emoji = "⏳" if item["status"] in ["В планах", "Хочу послухати", "Хочу прочитати"] else ("🔄" if item["status"] in ["В процесі", "Слухаю часто", "Читаю"] else "✅")
                    with st.expander(f"{status_emoji} {item['title']} — {item['creator']} ({item['rating']}/10)"):
                        st.markdown(f"**Додано:** `{item['created_at']}` | **Змінено:** `{item['updated_at']}`")
                        
                        with st.form(key=f"edit_form_{item['id']}"):
                            col_e1, col_e2 = st.columns(2)
                            with col_e1:
                                current_index = status_options.index(item["status"]) if item["status"] in status_options else 0
                                u_status = st.selectbox("Змінити статус", status_options, index=current_index)
                                u_progress = st.number_input(progress_label, min_value=0, value=item["progress"], key=f"prog_{item['id']}")
                            with col_e2:
                                u_rating = st.slider("Змінити оцінку", 1, 10, item["rating"], key=f"rat_{item['id']}")
                                u_review = st.text_area("Редагувати нотатки", value=item["review"], key=f"rev_{item['id']}")

                            b_col1, b_col2 = st.columns([1, 5])
                            with b_col1: update_btn = st.form_submit_button("Оновити")
                            with b_col2: delete_btn = st.form_submit_button("Видалити", type="primary")

                            if update_btn:
                                u_payload = {"user_id": st.session_state.user_id, "status": u_status, "rating": u_rating, "progress": u_progress, "review": u_review}
                                u_res = requests.put(f"{BACKEND_URL}/library/update/{item['id']}", json=u_payload, timeout=5)
                                if u_res.status_code == 200:
                                    st.success("Запис успішно оновлено!")
                                    st.rerun()

                            if delete_btn:
                                d_res = requests.delete(f"{BACKEND_URL}/library/delete/{item['id']}/{st.session_state.user_id}", timeout=5)
                                if d_res.status_code == 200:
                                    st.warning("Твір видалено з медіатеки.")
                                    st.rerun()
                        st.info(f"**Коротка інформація:** {item.get('ai_annotation', 'Немає анотації')}")
    except requests.exceptions.ConnectionError:
        st.error("Неможливо завантажити списки: бекенд вимкнено.")
    except requests.exceptions.Timeout:
        st.error("Час очікування відповіді від сервера вичерпано.")


def render_ai_chat(BACKEND_URL):
    st.header("Спілкування з ШІ-Агентом")
    st.caption(f"{st.session_state.username}, агент шукає відповіді виключно по твоїй персональній медіатеці.")

    col_h1, col_h2 = st.columns([4, 1])
    with col_h2:
        if st.button("🗑️ Очистити чат", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    with st.expander("Інструкція для спілкування з ШІ", expanded=False):
        st.markdown("""
        Локальний ШІ аналізує твої оцінки, статус та нотатки. Систему оптимізовано під твої ключові слова:
        * 🎵 **Музика:** використовуй слова `трек`, `пісня`, `виконавець`, `гурт`.
        * 🎬 **Аніме:** використовуй слова `тайтл`, `аніме`, `мультик`, `серіал`.
        * 📖 **Книги:** використовуй слова `книга`, `автор`, `роман`.
        """)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Запитайте ШІ про вашу медіатеку..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.spinner("🔍 ШІ-Агент вивчає ваш профіль..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/chat", 
                    json={"user_id": st.session_state.user_id, "prompt": prompt}, 
                    timeout=60
                )
                if response.status_code == 200:
                    ai_response = response.json().get("response", "Немає відповіді від моделі.")
                else:
                    ai_response = "⚠️ Помилка сервера під час RAG-запиту."
            except requests.exceptions.Timeout:
                ai_response = "⏳ Час очікування відповіді вичерпано. Спробуйте ще раз."
            except requests.exceptions.ConnectionError:
                ai_response = "❌ Помилка: сервер FastAPI не відповідає."

        st.session_state.messages.append({"role": "assistant", "content": ai_response})
        st.rerun()