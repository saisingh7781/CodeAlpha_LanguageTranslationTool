
import streamlit as st
import requests

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Language Translator",
    page_icon="🌍",
    layout="centered"
)

# ---------------- CUSTOM DESIGN ----------------

st.title("🌍 AI Language Translation Tool")

st.markdown(
    "Translate text between multiple languages "
    "using an open-source translation engine."
)

st.divider()

# ---------------- LANGUAGE OPTIONS ----------------

languages = {
    "English": "en",
    "Tamil": "ta",
    "Hindi": "hi",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Japanese": "ja",
    "Chinese": "zh",
    "Arabic": "ar",
    "Malayalam": "ml",
    "Telugu": "te"
}

# ---------------- API SETTINGS ----------------

LIBRETRANSLATE_API_URL = "https://libretranslate.com/translate"
GOOGLE_TRANSLATE_API_URL = "https://translate.googleapis.com/translate_a/single"
MYMEMORY_API_URL = "https://api.mymemory.translated.net/get"

# Optional: enter your API key using Streamlit secrets.
# If the service requires a key, configure it in .streamlit/secrets.toml.

try:
    API_KEY = st.secrets.get("LIBRETRANSLATE_API_KEY", "")
except Exception:
    API_KEY = ""

# ---------------- LANGUAGE SELECTION ----------------

col1, col2 = st.columns(2)

with col1:
    source = st.selectbox(
        "Translate From",
        list(languages.keys())
    )

with col2:
    target = st.selectbox(
        "Translate To",
        list(languages.keys()),
        index=1
    )

# ---------------- TEXT INPUT ----------------

input_text = st.text_area(
    "Enter your text",
    placeholder="Type your text here...",
    height=150
)

# ---------------- TRANSLATION FUNCTION ----------------

def translate_text(text, source_code, target_code):

    if API_KEY:
        payload = {
            "q": text,
            "source": source_code,
            "target": target_code,
            "format": "text",
            "api_key": API_KEY
        }

        response = requests.post(
            LIBRETRANSLATE_API_URL,
            json=payload,
            timeout=30
        )
        response.raise_for_status()

        data = response.json()
        translated_text = data.get("translatedText")

        if not translated_text:
            raise ValueError("Translation result was not returned.")

        return translated_text

    google_errors = []

    try:
        google_response = requests.post(
            GOOGLE_TRANSLATE_API_URL,
            data={
                "client": "gtx",
                "sl": source_code,
                "tl": target_code,
                "dt": "t",
                "q": text
            },
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=30
        )
        google_response.raise_for_status()

        google_data = google_response.json()
        translated_parts = google_data[0] if google_data else []
        translated_text = "".join(
            part[0]
            for part in translated_parts
            if isinstance(part, list) and part and isinstance(part[0], str)
        ).strip()

        if translated_text:
            return translated_text

        google_errors.append("Google Translate returned an empty result.")

    except Exception as error:
        google_errors.append(str(error))

    try:
        mymemory_response = requests.get(
            MYMEMORY_API_URL,
            params={
                "q": text,
                "langpair": f"{source_code}|{target_code}"
            },
            timeout=30
        )
        mymemory_response.raise_for_status()

        mymemory_data = mymemory_response.json()
        translated_text = mymemory_data.get("responseData", {}).get("translatedText")

        if translated_text:
            return translated_text

    except Exception as error:
        google_errors.append(str(error))

    raise ValueError(
        "Translation result was not returned. " + " | ".join(google_errors)
    )


# ---------------- TRANSLATE BUTTON ----------------

if st.button("🌐 Translate Now", width="stretch"):

    if not input_text.strip():
        st.warning("Please enter some text.")

    elif source == target:
        st.warning("Please select two different languages.")

    else:

        try:
            with st.spinner("Translating your text..."):

                translated_text = translate_text(
                    input_text.strip(),
                    languages[source],
                    languages[target]
                )

            if not translated_text.strip():
                st.warning("The translation service returned an empty result.")

            else:
                st.success("Translation completed!")

                st.subheader("Translation Result")

                st.text_area(
                    "Translated Text",
                    value=translated_text,
                    height=150
                )

                st.download_button(
                    label="📥 Download Translation",
                    data=translated_text,
                    file_name="translated_text.txt",
                    mime="text/plain",
                    width="stretch"
                )

        except requests.exceptions.HTTPError as error:

            if error.response is not None and error.response.status_code in (401, 403):
                st.error(
                    "This translation service requires a valid API key. "
                    "Configure LIBRETRANSLATE_API_KEY in Streamlit secrets."
                )
            else:
                st.error(f"Translation API error: {error}")

        except requests.exceptions.RequestException as error:
            st.error(f"Network or server error: {error}")

        except Exception as error:
            st.error(f"Unexpected error: {error}")

# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    "**Developed for CodeAlpha Artificial Intelligence Internship**"
)

st.caption("Task 1 – Language Translation Tool")

