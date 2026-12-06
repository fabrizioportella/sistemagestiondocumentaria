import streamlit as st


def apply_styles():
    st.markdown(
        """
        <style>
        .stApp { background: #f4f7fb; color: #172b4d; color-scheme: light; }
        [data-testid="stSidebar"] { background: #153b66; }
        [data-testid="stSidebar"] * { color: #ffffff; }
        [data-testid="stMain"] { color: #172b4d; }
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4,
        [data-testid="stMain"] p,
        [data-testid="stMain"] label,
        [data-testid="stMain"] li,
        [data-testid="stMain"] [data-testid="stMarkdownContainer"],
        [data-testid="stMain"] [data-testid="stCaption"],
        [data-testid="stMain"] [data-testid="stWidgetLabel"] {
            color: #172b4d;
        }
        [data-testid="stMain"] input,
        [data-testid="stMain"] textarea,
        [data-testid="stMain"] [data-baseweb="input"],
        [data-testid="stMain"] [data-baseweb="base-input"],
        [data-testid="stMain"] [data-baseweb="textarea"],
        [data-testid="stMain"] [data-baseweb="select"] > div,
        [data-testid="stMain"] [data-testid="stDateInput"] input,
        [data-testid="stMain"] [data-testid="stDateInputField"],
        [data-testid="stMain"] .react-aria-ComboBox [role="group"],
        [data-testid="stMain"] .react-aria-DateField [role="group"] {
            color: #172b4d !important;
            background-color: #ffffff !important;
            color-scheme: light !important;
            border-color: #8292a6;
        }
        [data-testid="stMain"] [data-baseweb="select"] svg {
            fill: #43566f;
        }
        [data-testid="stMain"] .react-aria-ComboBox button,
        [data-testid="stMain"] .react-aria-DateField button {
            color: #153b66 !important;
            background-color: #ffffff !important;
        }
        [data-testid="stMain"] button[aria-label="Choose date"] {
            color: #153b66 !important;
            background-color: #ffffff !important;
        }
        [data-testid="stMain"] .react-aria-DateField [role="spinbutton"] {
            color: #172b4d !important;
        }
        [data-testid="stMain"] button[data-testid^="stBaseButton-"] {
            color: #ffffff !important;
            background-color: #1976d2 !important;
            border-color: #1976d2 !important;
        }
        [data-testid="stMain"] button[data-testid^="stBaseButton-"] * {
            color: #ffffff !important;
        }
        [data-testid="stMain"] [data-baseweb="tag"] {
            background-color: #dceafb;
            color: #153b66;
        }
        [data-testid="stMain"] input::placeholder,
        [data-testid="stMain"] textarea::placeholder {
            color: #53657d;
            opacity: 1;
        }
        .metric-card {
            background: white; border-radius: 12px; padding: 18px;
            border-left: 5px solid #1976d2; box-shadow: 0 2px 10px rgba(20,50,90,.08);
            color: #172b4d;
            min-height: 112px;
            overflow-wrap: normal;
            word-break: normal;
        }
        .metric-card small { color: #43566f; font-size: .95rem; line-height: 1.3; }
        .metric-card h3,
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3 { color: #153b66; }
        .metric-card h3 { font-size: 1.65rem; margin: .55rem 0 0; }
        </style>
        """,
        unsafe_allow_html=True,
    )
