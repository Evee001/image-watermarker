import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageEnhance

# Set global modern theme settings
ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"


class WatermarkApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Watermark Creator Pro")
        self.geometry("1000x700")

        # Image placeholders
        self.base_image = None
        self.watermark_image = None
        self.preview_image = None
        self.final_image = None

        self.setup_ui()

    def setup_ui(self):
        # Configure grid layout (1 row, 2 columns)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Control Panel (Left Side) ---
        control_frame = ctk.CTkFrame(self, width=300, corner_radius=0)
        control_frame.grid(row=0, column=0, sticky="nsew")
        control_frame.grid_propagate(False)

        ctk.CTkLabel(control_frame, text="Controls", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(20, 15))

        ctk.CTkButton(control_frame, text="1. Load Base Image", command=self.load_base_image).pack(pady=10, padx=20,
                                                                                                   fill="x")
        ctk.CTkButton(control_frame, text="2. Load Watermark", command=self.load_watermark, fg_color="#10b981",
                      hover_color="#059669").pack(pady=10, padx=20, fill="x")

        # Sliders
        ctk.CTkLabel(control_frame, text="Watermark Size (%)").pack(pady=(20, 0))
        self.scale_slider = ctk.CTkSlider(control_frame, from_=5, to=100, command=self.update_preview)
        self.scale_slider.set(20)
        self.scale_slider.pack(pady=(0, 10), padx=20, fill="x")

        ctk.CTkLabel(control_frame, text="Opacity (%)").pack(pady=(10, 0))
        self.opacity_slider = ctk.CTkSlider(control_frame, from_=10, to=100, command=self.update_preview)
        self.opacity_slider.set(80)
        self.opacity_slider.pack(pady=(0, 10), padx=20, fill="x")

        ctk.CTkLabel(control_frame, text="Horizontal Position (X%)").pack(pady=(10, 0))
        self.x_slider = ctk.CTkSlider(control_frame, from_=0, to=100, command=self.update_preview)
        self.x_slider.set(95)
        self.x_slider.pack(pady=(0, 10), padx=20, fill="x")

        ctk.CTkLabel(control_frame, text="Vertical Position (Y%)").pack(pady=(10, 0))
        self.y_slider = ctk.CTkSlider(control_frame, from_=0, to=100, command=self.update_preview)
        self.y_slider.set(95)
        self.y_slider.pack(pady=(0, 10), padx=20, fill="x")

        ctk.CTkButton(control_frame, text="3. Save Image", command=self.save_image, fg_color="#0f172a",
                      hover_color="#1e293b").pack(pady=30, padx=20, fill="x")

        # --- Preview Panel (Right Side) ---
        self.preview_frame = ctk.CTkFrame(self)
        self.preview_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        #Prevents the frame from stretching beyond the window size
        self.preview_frame.grid_propagate(False)

        self.preview_frame.grid_rowconfigure(0, weight=1)
        self.preview_frame.grid_columnconfigure(0, weight=1)

        self.image_label = ctk.CTkLabel(self.preview_frame, text="Load an image to see preview", text_color="gray")
        self.image_label.grid(row=0, column=0, sticky="nsew")

        # Handle window resizing smoothly
        self.bind("<Configure>", self.on_resize)
        self.resize_timer = None

    def load_base_image(self):
        filepath = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")])
        if filepath:
            self.base_image = Image.open(filepath).convert("RGBA")
            self.update_preview()

    def load_watermark(self):
        filepath = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg")])
        if filepath:
            self.watermark_image = Image.open(filepath).convert("RGBA")
            self.update_preview()

    def on_resize(self, event):
        # Prevent the app from lagging by only updating the preview 200ms after you stop resizing the window
        if event.widget == self:
            if self.resize_timer:
                self.after_cancel(self.resize_timer)
            self.resize_timer = self.after(200, self.update_preview)

    def update_preview(self, event=None):
        if not self.base_image:
            return

        result = self.base_image.copy()

        if self.watermark_image:
            wm = self.watermark_image.copy()
            scale_factor = self.scale_slider.get() / 100
            new_width = int(result.width * scale_factor)

            if new_width > 0:
                ratio = new_width / wm.width
                new_height = int(wm.height * ratio)
                if new_height > 0:
                    wm = wm.resize((new_width, new_height), Image.Resampling.LANCZOS)

                    opacity = self.opacity_slider.get() / 100
                    alpha = wm.split()[3]
                    alpha = ImageEnhance.Brightness(alpha).enhance(opacity)
                    wm.putalpha(alpha)

                    x_pos = int((result.width - wm.width) * (self.x_slider.get() / 100))
                    y_pos = int((result.height - wm.height) * (self.y_slider.get() / 100))

                    result.paste(wm, (x_pos, y_pos), wm)

        self.final_image = result

        frame_width = self.preview_frame.winfo_width()
        frame_height = self.preview_frame.winfo_height()

        if frame_width > 10 and frame_height > 10:
            preview_ratio = min(frame_width / result.width, frame_height / result.height)
            preview_size = (int(result.width * preview_ratio), int(result.height * preview_ratio))

            preview_img = result.copy()
            preview_img.thumbnail(preview_size, Image.Resampling.LANCZOS)

            # CustomTkinter uses CTkImage to properly scale images on high-resolution displays
            self.ctk_preview = ctk.CTkImage(light_image=preview_img, dark_image=preview_img, size=preview_size)
            self.image_label.configure(image=self.ctk_preview, text="")

    def save_image(self):
        if not self.final_image:
            messagebox.showwarning("Warning", "Please load an image first.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG file", "*.png"), ("JPEG file", "*.jpg")]
        )
        if filepath:
            if filepath.lower().endswith((".jpg", ".jpeg")):
                save_img = self.final_image.convert("RGB")
            else:
                save_img = self.final_image
            save_img.save(filepath)
            messagebox.showinfo("Success", "Watermarked image saved successfully!")


if __name__ == "__main__":
    app = WatermarkApp()
    app.mainloop()