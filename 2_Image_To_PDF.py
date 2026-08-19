"""
Streamlit app: Upload multiple images -> convert to single PDF -> download
Dependencies:
  pip install streamlit pillow img2pdf
Run:
  streamlit run streamlit_img2pdf.py
"""
import streamlit as st
from io import BytesIO
from PIL import Image
import img2pdf

st.set_page_config(page_title="Images → PDF", layout="centered")
st.title("Convert multiple images to a single PDF")

st.markdown("""
- Upload multiple images (jpg, png, webp, tiff, bmp)
- Click **Create PDF** and download
""")

uploaded_files = st.file_uploader(
    "Upload images (multiple)",
    type=["png", "jpg", "jpeg", "webp", "tiff", "bmp"],
    accept_multiple_files=True,
)

if uploaded_files:
    st.subheader("Preview")
    for i, f in enumerate(uploaded_files):
        st.image(f, caption=f.name, use_container_width=True)

    default_name = "images_to_pdf.pdf"
    out_name = st.text_input("Output PDF filename", value=default_name)

    if st.button("Create PDF"):
        try:
            imgs = list(uploaded_files)

            jpg_bytes_list = []
            for f in imgs:
                image = Image.open(f)
                if image.mode in ("RGBA", "LA"):
                    background = Image.new("RGB", image.size, (255, 255, 255))
                    background.paste(image, mask=image.split()[-1])
                    image = background
                else:
                    image = image.convert("RGB")

                buf = BytesIO()
                image.save(buf, format="JPEG", quality=95)
                jpg_bytes_list.append(buf.getvalue())

            pdf_bytes = img2pdf.convert(jpg_bytes_list)

            st.success("PDF created — ready to download")
            st.download_button(
                label="Download PDF",
                data=pdf_bytes,
                file_name=out_name if out_name.lower().endswith('.pdf') else out_name + '.pdf',
                mime='application/pdf',
            )

        except Exception as e:
            st.error(f"Failed to create PDF: {e}")

else:
    st.info("Upload one or more images to get started.")

st.markdown("---")
st.caption("Built with Streamlit + img2pdf + Pillow")