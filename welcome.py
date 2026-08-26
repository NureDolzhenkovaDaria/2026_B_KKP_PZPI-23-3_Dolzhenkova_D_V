import streamlit as st

def show_welcome_page():
    st.title("Ласкаво просимо до Розумної Медіатеки!")
    
    st.markdown(
        """
        <div style="background: linear-gradient(to right, #b3ffdd, #b4b8ff); padding: 35px; border-radius: 25px; border: 2px solid rgb(255, 194, 228); margin-bottom: 25px; text-align: center;">
            <h2 style="color: #5c0268; margin-top:0;">Твій інтелектуальний простір для цифрового контенту</h2>
            <p style="color: #5c0268; font-size: 18px; line-height: 1.6; max-width: 900px; margin: 0 auto; text-transform: none; font-weight: normal;">
                Втомився від хаосу в нотатках, від нудних таблиць, куди доводиться записувати інформацію про улюбений контент? 
                Це сучасне рішення, яке допомагає структурувати та вести облік твоєї особистої колекції. 
                Система не просто зберігає назви, а аналізує твої коментарі, прогрес та оцінки за допомогою штучного інтелекту.
            </p>
        </div>
        """, unsafe_allow_html=True
    )
    
    col_f1, col_m_space, col_f2 = st.columns([5, 1, 5])
    with col_f1:
        st.markdown(
            """
            <div style="background-color: #ffc9ea; padding: 20px; border-radius: 20px; height: 100%;">
                <h4 style="color: #5c0268; margin-top:0; font-weight: bold;"> Вибір категорій:</h4>
                <ul style="color: #5c0268; font-size: 15px;">
                    <li><b>Музика</b> - треки, виконавці, частота прослуховувань.</li>
                    <li><b>Анімація</b> - улюблені тайтли, студії та прогрес по серіях.</li>
                    <li><b>Книги</b> - автори, особисті рецензії та прочитані сторінки.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True
        )
    with col_f2:
        st.markdown(
            """
            <div style="background-color: #fff5b1; padding: 20px; border-radius: 20px; border: 2px solid rgb(170, 251, 255); height: 100%;">
                <h4 style="color: rgb(72, 0, 172); margin-top:0; font-weight: bold;">Простий ШІ-помічник:</h4>
                <ul style="color: rgb(72, 0, 172); font-size: 15px;">
                    <li>Шукай контент за сенсом та враженнями, а не просто за назвою.</li>
                    <li>Отримуй короткі анотації та теги до кожного доданого твору.</li>
                    <li>Спілкуйся в зручному чаті, який знає все про твій профіль.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True
        )
        
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    c_left, c_center, c_right = st.columns([4, 4, 4])
    with c_center:
        if st.button("Спробуй - Увійти або Зареєструватися", use_container_width=True):
            st.session_state.show_welcome = False
            st.rerun()