import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageDraw
import io
import base64
import requests

st.set_page_config(page_title="GIF Tile Word", page_icon="🎞️", layout="centered")
st.title("🎞️ GIF Tile Word")
st.write("The GIF is tiled as-is to form letter shapes — each tile is one full copy of the GIF frame.")

# ── Pixel font (5×7 grid per letter) ──────────────────────────────────────────
PIXEL_FONT = {
    'A': [[0,1,1,1,0],[1,0,0,0,1],[1,0,0,0,1],[1,1,1,1,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1]],
    'B': [[1,1,1,1,0],[1,0,0,0,1],[1,0,0,0,1],[1,1,1,1,0],[1,0,0,0,1],[1,0,0,0,1],[1,1,1,1,0]],
    'C': [[0,1,1,1,0],[1,0,0,0,1],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,1],[0,1,1,1,0]],
    'D': [[1,1,1,1,0],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,1,1,1,0]],
    'E': [[1,1,1,1,1],[1,0,0,0,0],[1,0,0,0,0],[1,1,1,1,0],[1,0,0,0,0],[1,0,0,0,0],[1,1,1,1,1]],
    'F': [[1,1,1,1,1],[1,0,0,0,0],[1,0,0,0,0],[1,1,1,1,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0]],
    'G': [[0,1,1,1,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,1,1,1],[1,0,0,0,1],[1,0,0,0,1],[0,1,1,1,0]],
    'H': [[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,1,1,1,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1]],
    'I': [[1,1,1,1,1],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[1,1,1,1,1]],
    'J': [[0,0,0,0,1],[0,0,0,0,1],[0,0,0,0,1],[0,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[0,1,1,1,0]],
    'K': [[1,0,0,0,1],[1,0,0,1,0],[1,0,1,0,0],[1,1,0,0,0],[1,0,1,0,0],[1,0,0,1,0],[1,0,0,0,1]],
    'L': [[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,1,1,1,1]],
    'M': [[1,0,0,0,1],[1,1,0,1,1],[1,0,1,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1]],
    'N': [[1,0,0,0,1],[1,1,0,0,1],[1,0,1,0,1],[1,0,0,1,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1]],
    'O': [[0,1,1,1,0],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[0,1,1,1,0]],
    'P': [[1,1,1,1,0],[1,0,0,0,1],[1,0,0,0,1],[1,1,1,1,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0]],
    'Q': [[0,1,1,1,0],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,1,0,1],[1,0,0,1,0],[0,1,1,0,1]],
    'R': [[1,1,1,1,0],[1,0,0,0,1],[1,0,0,0,1],[1,1,1,1,0],[1,0,1,0,0],[1,0,0,1,0],[1,0,0,0,1]],
    'S': [[0,1,1,1,1],[1,0,0,0,0],[1,0,0,0,0],[0,1,1,1,0],[0,0,0,0,1],[0,0,0,0,1],[1,1,1,1,0]],
    'T': [[1,1,1,1,1],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0]],
    'U': [[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[0,1,1,1,0]],
    'V': [[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[0,1,0,1,0],[0,0,1,0,0]],
    'W': [[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,1,0,1],[1,0,1,0,1],[1,1,0,1,1],[1,0,0,0,1]],
    'X': [[1,0,0,0,1],[0,1,0,1,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,1,0,1,0],[1,0,0,0,1]],
    'Y': [[1,0,0,0,1],[0,1,0,1,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0]],
    'Z': [[1,1,1,1,1],[0,0,0,1,0],[0,0,1,0,0],[0,1,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,1,1,1,1]],
    ' ': [[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0]],
}

GRID_COLS = 5
GRID_ROWS = 7

# ── UI ─────────────────────────────────────────────────────────────────────────
gif_url = st.text_input("Paste GIF URL", placeholder="https://media.giphy.com/media/.../giphy.gif")

gif_bytes = None
if gif_url:
    try:
        with st.spinner("Fetching GIF..."):
            r = requests.get(gif_url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            gif_bytes = r.content
        st.subheader("Original GIF")
        b64 = base64.b64encode(gif_bytes).decode()
        st.markdown(f'<img src="data:image/gif;base64,{b64}" style="max-width:100%;border-radius:8px"/>', unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Could not load GIF: {e}")

if gif_bytes:
    st.divider()
    st.subheader("Settings")

    col1, col2 = st.columns(2)
    with col1:
        text = st.text_input("Word / Text", value="BAD").upper()
        tile_size = st.slider("Tile size (px)", 20, 120, 55, help="Size of each GIF copy tile")
        gap = st.slider("Gap between tiles (px)", 0, 20, 5)
    with col2:
        letter_gap = st.slider("Gap between letters (tiles)", 0, 5, 1)
        bg_color = st.color_picker("Background color", "#1a1a2e")

    def hex_to_rgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

    if st.button("✨ Generate", type="primary"):
        with st.spinner("Rendering frames..."):
            original = Image.open(io.BytesIO(gif_bytes))
            n_frames = getattr(original, "n_frames", 1)

            src_frames, durations = [], []
            for i in range(n_frames):
                original.seek(i)
                src_frames.append(original.convert("RGBA"))
                durations.append(original.info.get("duration", 100))

            # Pre-resize each frame to tile_size × tile_size
            tiles = [f.resize((tile_size, tile_size), Image.LANCZOS) for f in src_frames]

            step = tile_size + gap
            letters = [c for c in text]
            total_cols = len(letters) * GRID_COLS + (len(letters) - 1) * letter_gap
            canvas_w = total_cols * step
            canvas_h = GRID_ROWS * step
            bg_rgb = hex_to_rgb(bg_color)

            out_frames = []
            for tile in tiles:
                canvas = Image.new("RGBA", (canvas_w, canvas_h), (*bg_rgb, 255))
                col_offset = 0
                for letter in letters:
                    grid = PIXEL_FONT.get(letter, PIXEL_FONT[' '])
                    for row in range(GRID_ROWS):
                        for col in range(GRID_COLS):
                            if grid[row][col] == 1:
                                cx = (col_offset + col) * step
                                cy = row * step
                                canvas.paste(tile, (cx, cy))
                    col_offset += GRID_COLS + letter_gap
                out_frames.append(canvas.convert("P", palette=Image.ADAPTIVE, colors=256))

            out = io.BytesIO()
            out_frames[0].save(
                out, format="GIF", save_all=True,
                append_images=out_frames[1:],
                loop=0, duration=durations, optimize=False,
            )
            result_bytes = out.getvalue()

        st.success("Done!")
        b64r = base64.b64encode(result_bytes).decode()

        # Convert first frame to PNG for clipboard copy
        first_frame = out_frames[0].convert("RGBA")
        png_buf = io.BytesIO()
        first_frame.save(png_buf, format="PNG")
        b64_png = base64.b64encode(png_buf.getvalue()).decode()

        # Show image — right-click > "Copy Image" works natively in browsers
        st.markdown(
            f'''
            <div style="text-align:center; margin: 12px 0;">
                <img id="result-gif"
                     src="data:image/gif;base64,{b64r}"
                     style="max-width:100%; border-radius:10px; cursor:pointer;"
                     title="Right-click → Copy Image to copy"/>
                <p style="color:#888; font-size:0.8em; margin-top:6px;">
                    💡 Right-click the image → <b>Copy Image</b> to copy it anywhere
                </p>
            </div>
            ''',
            unsafe_allow_html=True,
        )

        # JS clipboard button — copies as PNG (GIF not supported by browsers)
        st.components.v1.html(
            f'''
            <div style="text-align:center; margin: 8px 0;">
                <button onclick="copyPNG()" style="
                    background:#4f8ef7; color:white; border:none;
                    padding:10px 24px; border-radius:8px; font-size:15px;
                    cursor:pointer; margin-right:8px;">
                    📋 Copy as PNG (paste into chats/docs)
                </button>
                <span id="copy-msg" style="color:#4CAF50; font-size:14px;"></span>
            </div>
            <script>
            async function copyPNG() {{
                const b64 = "{b64_png}";
                const byteStr = atob(b64);
                const ab = new ArrayBuffer(byteStr.length);
                const ia = new Uint8Array(ab);
                for (let i = 0; i < byteStr.length; i++) ia[i] = byteStr.charCodeAt(i);
                const blob = new Blob([ab], {{ type: "image/png" }});
                try {{
                    await navigator.clipboard.write([new ClipboardItem({{ "image/png": blob }})]);
                    document.getElementById("copy-msg").textContent = "✅ Copied! Paste anywhere.";
                    setTimeout(() => document.getElementById("copy-msg").textContent = "", 3000);
                }} catch(e) {{
                    document.getElementById("copy-msg").textContent = "❌ Copy failed — use right-click instead.";
                }}
            }}
            </script>
            ''',
            height=60,
        )

        st.download_button("⬇️ Download GIF (animated)", data=result_bytes, file_name="tile_word.gif", mime="image/gif")