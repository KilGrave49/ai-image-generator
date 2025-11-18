import streamlit as st
import os
from huggingface_hub import InferenceClient
from io import BytesIO
from PIL import Image

# --- APP CONFIGURATION ---
st.set_page_config(page_title="AI Image Studio", layout="centered")
st.title("🎨 AI Text-to-Image Studio")
st.caption("Powered by Stable Diffusion XL via Hugging Face")

# --- SIDEBAR: API KEY SETUP ---
with st.sidebar:
    st.header("Settings")
    # We allow the user to enter their key securely in the app
    api_key = st.text_input("Enter your Hugging Face Token:", type="password")
    st.markdown("[Get a free token here](https://huggingface.co/settings/tokens)")
    
    # Let the user pick a style (this just appends to the prompt)
    style_preset = st.selectbox(
        "Art Style",
        ["Photorealistic", "Anime", "Digital Art", "Oil Painting", "Cinematic", "None"]
    )

# --- MAIN FUNCTION ---
def generate_image(prompt, key):
    """
    Sends the text prompt to Hugging Face's API and returns an image.
    """
    # We use the 'InferenceClient' which makes connecting easy
    client = InferenceClient(token=key)
    
    # This is the model we are using (Stable Diffusion XL - very high quality)
    model_id = "stabilityai/stable-diffusion-xl-base-1.0"
    
    try:
        # Request the image
        image = client.text_to_image(prompt, model=model_id)
        return image
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

# --- APP UI ---
prompt = st.text_area("Describe the image you want to create:", height=100, placeholder="A futuristic city on Mars at sunset, cyberpunk style...")

if st.button("Generate Art", type="primary"):
    if not api_key:
        st.warning("Please enter your Hugging Face Token in the sidebar first!")
    elif not prompt:
        st.warning("Please enter a description!")
    else:
        with st.spinner("Painting your masterpiece... (This usually takes 5-10 seconds)"):
            
            # Enhance prompt based on style
            final_prompt = prompt
            if style_preset != "None":
                final_prompt = f"{prompt}, {style_preset} style, high quality, detailed"
            
            # Call the function
            generated_image = generate_image(final_prompt, api_key)
            
            # Display result
            if generated_image:
                st.success("Done!")
                st.image(generated_image, caption=final_prompt, use_container_width=True)
                
                # Allow download
                # We need to convert the PIL image to bytes for the download button
                buf = BytesIO()
                generated_image.save(buf, format="PNG")
                byte_im = buf.getvalue()
                
                st.download_button(
                    label="Download Image",
                    data=byte_im,
                    file_name="ai_generated_art.png",
                    mime="image/png"
                )