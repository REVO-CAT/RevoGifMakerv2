import streamlit as st
from PIL import Image
import io
import os

st.title("🎨 Free GIF Maker")
st.write("Upload up to 3 images and text to create a looping GIF!")

# Configuration
uploaded_images = st.file_uploader("Upload Images (JPG/PNG)", type=['jpg', 'png', 'jpeg'], accept_multiple_files=True)

if uploaded_images:
    if len(uploaded_images) > 3:
        st.error("Please upload only 1 or 2 images for this simple version.")
    else:
        # Add Text Overlay
        text = st.text_input("Add Text (Optional)", "Your Awesome GIF!")
        
        # Processing Logic
        @st.cache_resource
        def process_gif(images, text):
            frames = []
            # Resize images to a safe width for GIFs
            width = 480
            for img_file in images:
                img = Image.open(img_file)
                if img.width > width:
                    img = img.resize((width, int(img.height * (width / img.width))))
                
                # Draw text on image using PADD
                img_draw = img.convert("RGBA")
                text_img = Image.new("RGBA", img_draw.size, (0,0,0,0))
                draw_text_layer = lambda img, txt: img.point() # Dummy placeholder, we draw later
                
                # Simple approach: Just save the images as is for the loop
                # To keep it simple for beginners, we won't do complex text drawing
                # Just returning the list for frame animation
                frames.append(img)
            
            # If we want text, we can add it in a second pass, but to keep code simple:
            # We will create a GIF from the uploaded images using Pillow
            return frames

        @st.cache_data
        def create_gif(frames):
            if not frames: return
            # Save frames to a temp folder to build the GIF
            temp_dir = "temp_gifs"
            os.makedirs(temp_dir, exist_ok=True)
            
            gif_file = f"temp_gifs/frame_{'_'.join([str(i) for i in range(len(frames))])}.gif"
            
            # Combine frames into a GIF
            from PIL import Image as Pimg
            frames = [Pimg.open(io.BytesIO(img.read())) for img in frames]
            
            # Simple animation: Loop the last frame for a few seconds or cycle through
            # We will cycle through the frames
            width = frames[0].width
            frames = [f.resize((480, 270)) for f in frames] # Normalize size
            
            try:
                # Save as GIF
                frames[0].save(
                    'output.gif', 
                    save_all=True, 
                    append_images=frames[1:], 
                    duration=500, # 500ms per frame
                    loop=0 # Infinite loop
                )
                with open('output.gif', 'rb') as file:
                    return file.read()
            except Exception as e:
                st.error(f"Error creating GIF: {e}")
                return None

        gif_bytes = create_gif(uploaded_images)
        
        if gif_bytes:
            st.success("GIF Created Successfully!")
            st.download_button(
                label="Download GIF",
                data=gif_bytes,
                file_name="my_gif.gif",
                mime="image/gif"
            )
else:
    st.info("👆 Please upload images first.")
