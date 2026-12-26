import io
import qrcode
import streamlit as st

# ---------------------------------------------------------
# 1. Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="QR Code Generator",
    page_icon="📱",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------
# 2. Session State Initialization
# ---------------------------------------------------------
DEFAULT_FG_COLOR = "#1e1b4b"
DEFAULT_BG_COLOR = "#ffffff"
DEFAULT_PAGE_BG = "#e0e7ff"

if "qr_input" not in st.session_state:
    st.session_state.qr_input = ""
if "qr_bytes" not in st.session_state:
    st.session_state.qr_bytes = None
if "qr_label" not in st.session_state:
    st.session_state.qr_label = ""
if "qr_fg_color" not in st.session_state:
    st.session_state.qr_fg_color = DEFAULT_FG_COLOR
if "qr_bg_color" not in st.session_state:
    st.session_state.qr_bg_color = DEFAULT_BG_COLOR
if "page_bg_color" not in st.session_state:
    st.session_state.page_bg_color = DEFAULT_PAGE_BG


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Converts a #RRGGBB hex string into an (R, G, B) tuple."""
    cleaned = hex_color.lstrip("#")
    return tuple(int(cleaned[i : i + 2], 16) for i in (0, 2, 4))


def _relative_luminance(hex_color: str) -> float:
    """Computes approximate WCAG relative luminance for contrast checking."""
    r, g, b = [channel / 255.0 for channel in _hex_to_rgb(hex_color)]

    def _linearize(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * _linearize(r) + 0.7152 * _linearize(g) + 0.0722 * _linearize(b)


def _contrast_ratio(color_a: str, color_b: str) -> float:
    """Returns the contrast ratio between two hex colors."""
    lum_a = _relative_luminance(color_a)
    lum_b = _relative_luminance(color_b)
    lighter = max(lum_a, lum_b)
    darker = min(lum_a, lum_b)
    return (lighter + 0.05) / (darker + 0.05)


# ---------------------------------------------------------
# 3. Custom CSS for Clean, Modern & Responsive UI
# ---------------------------------------------------------
page_bg = st.session_state.page_bg_color

st.markdown(
    f"""
    <style>
        /* Customizable page background */
        .stApp {{
            background: linear-gradient(135deg, #f8fafc 0%, {page_bg} 100%);
            transition: background 0.25s ease;
        }}

        /* Main container card styling */
        .block-container {{
            max-width: 650px;
            padding: 2.5rem 2rem;
            background-color: #ffffff;
            border-radius: 16px;
            box-shadow: 0 10px 25px rgba(79, 70, 229, 0.08);
            margin-top: 2.5rem;
            margin-bottom: 2.5rem;
        }}

        /* Responsive padding for mobile screens */
        @media (max-width: 640px) {{
            .block-container {{
                padding: 1.5rem 1rem;
                margin-top: 1rem;
                border-radius: 12px;
            }}
        }}

        /* Custom header styling */
        .app-title {{
            text-align: center;
            color: #1e1b4b;
            font-size: 2.1rem;
            font-weight: 700;
            margin-bottom: 0.2rem;
        }}
        .app-subtitle {{
            text-align: center;
            color: #64748b;
            font-size: 1rem;
            margin-bottom: 1.8rem;
        }}

        /* Button styling (Indigo theme) */
        div.stButton > button[kind="primary"] {{
            background-color: #4f46e5;
            border-color: #4f46e5;
            color: #ffffff;
            border-radius: 8px;
            font-weight: 600;
            padding: 0.5rem 1rem;
            transition: all 0.2s ease;
        }}
        div.stButton > button[kind="primary"]:hover {{
            background-color: #4338ca;
            border-color: #4338ca;
            transform: translateY(-1px);
        }}

        div.stButton > button[kind="secondary"] {{
            border-radius: 8px;
            font-weight: 600;
            color: #475569;
            border-color: #cbd5e1;
        }}
        div.stButton > button[kind="secondary"]:hover {{
            border-color: #94a3b8;
            color: #1e293b;
        }}

        /* Download button styling */
        div.stDownloadButton > button {{
            background-color: #10b981;
            border-color: #10b981;
            color: #ffffff;
            border-radius: 8px;
            font-weight: 600;
            width: 100%;
        }}
        div.stDownloadButton > button:hover {{
            background-color: #059669;
            border-color: #059669;
            color: #ffffff;
        }}

        /* Center the generated QR image nicely */
        .stImage {{
            display: flex;
            justify-content: center;
            padding: 1rem;
            background-color: #f8fafc;
            border: 1px dashed #cbd5e1;
            border-radius: 12px;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# 4. Helper Functions
# ---------------------------------------------------------
def create_qr_code_bytes(
    data: str,
    fill_color: str = DEFAULT_FG_COLOR,
    back_color: str = DEFAULT_BG_COLOR,
) -> bytes:
    """Generates a QR code image from text/URL and returns PNG bytes."""
    qr = qrcode.QRCode(
        version=None,  # Automatically adjusts size based on data length
        error_correction=qrcode.constants.ERROR_CORRECT_H,  # High error correction
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    # Convert to RGB tuples so Pillow/qrcode always honors custom colors consistently
    fill_rgb = _hex_to_rgb(fill_color)
    back_rgb = _hex_to_rgb(back_color)

    img = qr.make_image(fill_color=fill_rgb, back_color=back_rgb).convert("RGBA")

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.getvalue()


def clear_all() -> None:
    """Callback function to reset input, QR output, and color pickers."""
    st.session_state.qr_input = ""
    st.session_state.qr_bytes = None
    st.session_state.qr_label = ""
    st.session_state.qr_fg_color = DEFAULT_FG_COLOR
    st.session_state.qr_bg_color = DEFAULT_BG_COLOR
    st.session_state.page_bg_color = DEFAULT_PAGE_BG


# ---------------------------------------------------------
# 5. User Interface
# ---------------------------------------------------------
st.markdown('<div class="app-title">QR Code Generator</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="app-subtitle">Instantly turn any text, link, or contact info into a downloadable PNG QR code.</div>',
    unsafe_allow_html=True,
)

# Input field
user_text = st.text_input(
    label="Enter text or website URL",
    placeholder="https://example.com or any custom message...",
    key="qr_input",
)

# Color customization expander (QR Pattern, QR Background, and Page Background)
with st.expander("Customize Colors (QR & Page)", expanded=True):
    color_col1, color_col2, color_col3 = st.columns(3)
    with color_col1:
        fg_color = st.color_picker("QR Pattern Color", key="qr_fg_color")
    with color_col2:
        bg_color = st.color_picker("QR Background Color", key="qr_bg_color")
    with color_col3:
        st.color_picker("Page Background", key="page_bg_color")

    if _contrast_ratio(fg_color, bg_color) < 2.5:
        st.caption("⚠️ Low contrast between QR pattern and background may make scanning harder.")

st.write("")  # Small vertical spacing

# Action Buttons: Generate & Clear
btn_col1, btn_col2 = st.columns(2)

with btn_col1:
    generate_clicked = st.button("Generate QR Code", type="primary", use_container_width=True)

with btn_col2:
    st.button("Clear", type="secondary", on_click=clear_all, use_container_width=True)

# Handle Generate button click
if generate_clicked:
    cleaned_text = user_text.strip()
    if not cleaned_text:
        st.warning("Please enter some text or a website URL first.")
        st.session_state.qr_bytes = None
    else:
        with st.spinner("Generating QR Code..."):
            st.session_state.qr_bytes = create_qr_code_bytes(
                data=cleaned_text,
                fill_color=st.session_state.qr_fg_color,
                back_color=st.session_state.qr_bg_color,
            )
            st.session_state.qr_label = cleaned_text

# ---------------------------------------------------------
# 6. Display & Download Section
# ---------------------------------------------------------
if st.session_state.qr_bytes is not None:
    st.divider()
    st.subheader("Your QR Code is Ready")

    img_col1, img_col2, img_col3 = st.columns([1, 2, 1])
    with img_col2:
        st.image(
            st.session_state.qr_bytes,
            caption=f"Encoded: {st.session_state.qr_label[:45]}{'...' if len(st.session_state.qr_label) > 45 else ''}",
            use_container_width=True,
        )

    st.write("")

    st.download_button(
        label="Download QR Code (PNG)",
        data=st.session_state.qr_bytes,
        file_name="qr_code.png",
        mime="image/png",
        use_container_width=True,
    )