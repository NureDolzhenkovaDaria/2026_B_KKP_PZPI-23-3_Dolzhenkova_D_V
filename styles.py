# styles.py

custom_css = """
<style>
    .stApp {
        background-image: linear-gradient(to bottom, #f3faf6, #dcf5e8) !important;
        background-color: #dcf5e8 !important;
        font-family: 'Strain', 'Segoe UI', sans-serif;
    }
      
    h1 {
        background-image: linear-gradient(to right, #f9ffbb, #ffaefc);
        padding: 20px !important;
        text-align: center !important;
        border-radius: 20px;
        color: #5c0268 !important;
        text-shadow: 3px 3px 5px rgba(32, 181, 250, 0.4) !important;
        font-size: 42px !important;
        margin-bottom: 20px !important;
    }    

    [data-testid="stSidebar"] {
        background-image: linear-gradient(to bottom, #ffbbde, #aef8ff) !important;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] {
        gap: 10px;
    }
    [data-testid="stSidebar"] label {
        color: #5c0268 !important;
        font-weight: bold !important;
        text-transform: uppercase;
        font-size: 14px !important;
    }
   
    .stExpander {
        background: linear-gradient(to right, #b3ffdd, #b4b8ff) !important;
        border-radius: 25px !important;
        border: 2px solid rgb(255, 194, 228) !important;
        margin-bottom: 12px !important;
        overflow: hidden;
    }
    .stExpander p, .stExpander span, .stExpander label {
        color: #5c0268 !important;
    }


    .stAlert {
        background-color: #fff5b1 !important;
        border: 3px solid rgb(170, 251, 255) !important;
        border-radius: 20px !important;
    }
    .stAlert p {
        color: rgb(72, 0, 172) !important;
        font-weight: 600;
    }

    [data-testid="stForm"] {
        background-color: #ffc9ea !important;
        border-radius: 30px !important;
        border: none !important;
        padding: 25px !important;
    }
    [data-testid="stForm"] h3, [data-testid="stForm"] label {
        color: #5c0268 !important;
        font-weight: bold;
    }
 
    div[data-baseweb="input"], div[data-baseweb="textarea"], div[data-baseweb="select"] {
        background-color: #ffffff !important;
        border: 2px solid #e49bc0 !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea {
        color: #5c0268 !important;
        background-color: #ffffff !important;
    }
    div[data-baseweb="input"] button {
        color: #5c0268 !important;
        background-color: transparent !important;
    }

    [data-testid="stForm"] button, .stButton button {
        background-image: linear-gradient(to right, #ffbbde, #aef8ff) !important;
        color: #5c0268 !important;
        border-radius: 12px !important;
        font-weight: bold !important;
        border: none !important;
        padding: 10px 24px !important;
        transition: all 0.3s ease;
        box-shadow: 0 4px 10px rgba(255, 220, 100, 0.5) !important;
    }
    [data-testid="stForm"] button:hover, .stButton button:hover {
        box-shadow: 0 6px 18px rgba(255, 210, 50, 0.7) !important;
        transform: translateY(-1px);
        color: #5c0268 !important;
    }
    
    .stButton button[data-testid="baseButton-primary"] {
        background-color: #cc0066 !important;
        color: white !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        background-image: linear-gradient(to right, #ffbbde, #aef8ff);
        border-radius: 10px;
        padding: 5px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #5c0268 !important;
        font-weight: bold !important;
    }
    
    ::-webkit-scrollbar { width: 10px; }
    ::-webkit-scrollbar-track { background: #ffffff; }
    ::-webkit-scrollbar-thumb { background: #9a04b1; border-radius: 5px; }

    div[data-testid="stBottomBlockContainer"],
    .st-emotion-cache-1y34ygi,
    div.st-emotion-cache-1y34ygi,
    div[data-testid="stBottom"] {
        background-color: #dcf5e8 !important;
        background: #dcf5e8 !important;
        box-shadow: none !important;
        border: none !important;
    }
</style>
"""