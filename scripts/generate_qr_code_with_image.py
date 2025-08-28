import os
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import qrcode
from PIL import Image, ImageDraw, ImageTk
import numpy as np

def generate_qr():
    input_data = data_entry.get().strip()
    filename = filename_entry.get().strip()
    qr_color = qr_color_entry.get().strip() or "black"
    background_color = bg_color_entry.get().strip() or "white"
    logo_path = logo_path_entry.get().strip()
    save_path = save_path_entry.get().strip() or os.getcwd()
    resolution = resolution_var.get()
    qr_style = qr_style_var.get()
    corner_style = corner_style_var.get()

    # Input validation
    if not input_data:
        messagebox.showerror("Error", "Please enter data for the QR code.")
        return
    
    if not filename:
        messagebox.showerror("Error", "Please enter a filename.")
        return
    
    if not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
        filename += '.png'
    
    if logo_path and not os.path.exists(logo_path):
        messagebox.showerror("Error", "Logo file does not exist.")
        return
    
    if not os.path.exists(save_path):
        messagebox.showerror("Error", "Save directory does not exist.")
        return

    try:
        generate_qr_code(input_data, filename, qr_color, background_color, logo_path, save_path, resolution, qr_style, corner_style)
        messagebox.showinfo("Success", f"QR code saved as:\n{os.path.join(save_path, filename)}")

        # Load and display the generated QR code in the UI window
        img = Image.open(os.path.join(save_path, filename))
        img = img.resize((250, 250), Image.LANCZOS)
        img_tk = ImageTk.PhotoImage(img)
        qr_label.config(image=img_tk)
        qr_label.image = img_tk
    except Exception as e:
        messagebox.showerror("Error", f"Error generating QR code:\n{str(e)}")

def draw_rounded_rectangle(draw, xy, radius, fill):
    """Draw a rounded rectangle"""
    x1, y1, x2, y2 = xy
    draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill)
    draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill)
    draw.pieslice([x1, y1, x1 + 2*radius, y1 + 2*radius], 180, 270, fill=fill)
    draw.pieslice([x2 - 2*radius, y1, x2, y1 + 2*radius], 270, 360, fill=fill)
    draw.pieslice([x1, y2 - 2*radius, x1 + 2*radius, y2], 90, 180, fill=fill)
    draw.pieslice([x2 - 2*radius, y2 - 2*radius, x2, y2], 0, 90, fill=fill)

def draw_custom_qr_module(draw, x, y, size, style, color):
    """Draw a single QR module with custom style"""
    if style == "rounded":
        radius = size // 4
        draw_rounded_rectangle(draw, (x, y, x + size, y + size), radius, color)
    elif style == "circular":
        margin = size // 6
        draw.ellipse((x + margin, y + margin, x + size - margin, y + size - margin), fill=color)
    else:  # square (default)
        draw.rectangle((x, y, x + size, y + size), fill=color)

def draw_custom_corner_marker(draw, x, y, size, style, color, bg_color):
    """Draw custom corner markers (finder patterns)"""
    if style == "rounded":
        # Outer rounded square
        radius = size // 8
        draw_rounded_rectangle(draw, (x, y, x + size, y + size), radius, color)
        # Inner background
        inner_margin = size // 7
        draw_rounded_rectangle(draw, (x + inner_margin, y + inner_margin, 
                                    x + size - inner_margin, y + size - inner_margin), 
                                    radius//2, bg_color)
        # Center rounded square
        center_margin = size // 7 * 3
        draw_rounded_rectangle(draw, (x + center_margin, y + center_margin,
                                    x + size - center_margin, y + size - center_margin), 
                                    radius//3, color)
    elif style == "circular":
        # Outer circle
        draw.ellipse((x, y, x + size, y + size), fill=color)
        # Inner background circle
        inner_margin = size // 7
        draw.ellipse((x + inner_margin, y + inner_margin, 
                     x + size - inner_margin, y + size - inner_margin), fill=bg_color)
        # Center circle
        center_margin = size // 7 * 3
        draw.ellipse((x + center_margin, y + center_margin,
                     x + size - center_margin, y + size - center_margin), fill=color)
    else:  # square (default)
        # Standard QR corner marker
        draw.rectangle((x, y, x + size, y + size), fill=color)
        inner_margin = size // 7
        draw.rectangle((x + inner_margin, y + inner_margin, 
                       x + size - inner_margin, y + size - inner_margin), fill=bg_color)
        center_margin = size // 7 * 3
        draw.rectangle((x + center_margin, y + center_margin,
                       x + size - center_margin, y + size - center_margin), fill=color)

def generate_qr_code(input_data, filename, qr_color="black", background_color="white", 
                    logo_path=None, save_path=".", resolution="high", qr_style="square", corner_style="square"):
    # High quality settings based on resolution
    if resolution == "ultra":
        box_size = 20
        border = 6
    elif resolution == "high":
        box_size = 15
        border = 5
    else:  # standard
        box_size = 10
        border = 4
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=box_size,
        border=border,
    )
    qr.add_data(input_data)
    qr.make(fit=True)

    # Create custom styled QR code
    if qr_style == "square" and corner_style == "square":
        # Use default qrcode rendering for standard square style
        img = qr.make_image(fill_color=qr_color, back_color=background_color).convert('RGBA')
    else:
        # Create custom QR code with styling
        matrix = qr.get_matrix()
        module_count = len(matrix)
        
        # Calculate image size
        img_size = (module_count + 2 * qr.border) * qr.box_size
        img = Image.new('RGBA', (img_size, img_size), background_color)
        draw = ImageDraw.Draw(img)
        
        # Draw QR modules with custom style
        for row in range(module_count):
            for col in range(module_count):
                if matrix[row][col]:
                    # Check if this is part of a corner marker (finder pattern)
                    is_corner_marker = (
                        (row < 9 and col < 9) or  # Top-left
                        (row < 9 and col >= module_count - 8) or  # Top-right
                        (row >= module_count - 8 and col < 9)  # Bottom-left
                    )
                    
                    x = (col + qr.border) * qr.box_size
                    y = (row + qr.border) * qr.box_size
                    
                    if not is_corner_marker:
                        draw_custom_qr_module(draw, x, y, qr.box_size, qr_style, qr_color)
        
        # Draw custom corner markers
        corner_size = 7 * qr.box_size
        positions = [
            (qr.border * qr.box_size, qr.border * qr.box_size),  # Top-left
            ((module_count - 7 + qr.border) * qr.box_size, qr.border * qr.box_size),  # Top-right
            (qr.border * qr.box_size, (module_count - 7 + qr.border) * qr.box_size)  # Bottom-left
        ]
        
        for pos_x, pos_y in positions:
            draw_custom_corner_marker(draw, pos_x, pos_y, corner_size, corner_style, qr_color, background_color)

    if logo_path and os.path.exists(logo_path):
        try:
            logo = Image.open(logo_path).convert('RGBA')

            # Calculate the maximum size of the logo (1/6 of QR code size)
            qr_width, qr_height = img.size
            max_logo_size = min(qr_width, qr_height) // 6

            # Resize logo while maintaining aspect ratio
            logo.thumbnail((max_logo_size, max_logo_size), Image.LANCZOS)
            
            # Create circular mask for logo
            mask = Image.new('L', logo.size, 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0) + logo.size, fill=255)

            # Create white circular background
            background = Image.new('RGBA', logo.size, (255, 255, 255, 255))
            
            # Paste logo onto white background with circular mask
            background.paste(logo, (0, 0), mask)
            
            # Calculate position to center the logo
            logo_pos = ((qr_width - logo.size[0]) // 2, (qr_height - logo.size[1]) // 2)
            
            # Paste the logo with background onto QR code
            img.paste(background, logo_pos, mask)
            
        except Exception as e:
            print(f"Warning: Could not add logo - {e}")

    # Convert back to RGB for saving with high quality
    img = img.convert('RGB')
    
    # Save with high quality and DPI settings
    save_path_full = os.path.join(save_path, filename)
    if filename.lower().endswith('.png'):
        img.save(save_path_full, 'PNG', optimize=False, dpi=(300, 300))
    elif filename.lower().endswith(('.jpg', '.jpeg')):
        img.save(save_path_full, 'JPEG', quality=95, optimize=False, dpi=(300, 300))
    else:
        img.save(save_path_full, dpi=(300, 300))

def browse_save_path():
    directory = filedialog.askdirectory(title="Select Save Directory")
    if directory:
        save_path_entry.delete(0, tk.END)
        save_path_entry.insert(0, directory)

def browse_logo():
    logo_file = filedialog.askopenfilename(
        title="Select Logo Image",
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.ico"), ("All files", "*.*")]
    )
    if logo_file:
        logo_path_entry.delete(0, tk.END)
        logo_path_entry.insert(0, logo_file)

def clear_fields():
    data_entry.delete(0, tk.END)
    filename_entry.delete(0, tk.END)
    qr_color_entry.delete(0, tk.END)
    bg_color_entry.delete(0, tk.END)
    logo_path_entry.delete(0, tk.END)
    save_path_entry.delete(0, tk.END)
    qr_label.config(image='')
    qr_label.image = None

# Create main window
window = tk.Tk()
window.title("QR Code Generator")
window.geometry("500x800")
window.configure(padx=20, pady=20)

# Main frame
main_frame = ttk.Frame(window)
main_frame.pack(fill=tk.BOTH, expand=True)

# Title
title_label = ttk.Label(main_frame, text="QR Code Generator", font=('Arial', 16, 'bold'))
title_label.pack(pady=(0, 20))

# Input section
input_frame = ttk.LabelFrame(main_frame, text="Input Settings", padding=15)
input_frame.pack(fill=tk.X, pady=(0, 10))

# Data input
ttk.Label(input_frame, text="Data for QR code: *").pack(anchor=tk.W)
data_entry = ttk.Entry(input_frame, width=50, font=('Arial', 10))
data_entry.pack(fill=tk.X, pady=(0, 10))

# Filename input
ttk.Label(input_frame, text="Filename: *").pack(anchor=tk.W)
filename_entry = ttk.Entry(input_frame, width=50, font=('Arial', 10))
filename_entry.pack(fill=tk.X, pady=(0, 10))
filename_entry.insert(0, "qr_code.png")

# Customization section
custom_frame = ttk.LabelFrame(main_frame, text="Customization (Optional)", padding=15)
custom_frame.pack(fill=tk.X, pady=(0, 10))

# Color inputs
color_frame = ttk.Frame(custom_frame)
color_frame.pack(fill=tk.X, pady=(0, 10))

qr_color_frame = ttk.Frame(color_frame)
qr_color_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
ttk.Label(qr_color_frame, text="QR Color (name or #hex):").pack(anchor=tk.W)
qr_color_entry = ttk.Entry(qr_color_frame, width=20)
qr_color_entry.pack(fill=tk.X)
qr_color_entry.insert(0, "#000000")

bg_color_frame = ttk.Frame(color_frame)
bg_color_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))
ttk.Label(bg_color_frame, text="Background Color (name or #hex):").pack(anchor=tk.W)
bg_color_entry = ttk.Entry(bg_color_frame, width=20)
bg_color_entry.pack(fill=tk.X)
bg_color_entry.insert(0, "#FFFFFF")

# Logo input
ttk.Label(custom_frame, text="Logo Image:").pack(anchor=tk.W, pady=(10, 0))
logo_frame = ttk.Frame(custom_frame)
logo_frame.pack(fill=tk.X, pady=(0, 10))
logo_path_entry = ttk.Entry(logo_frame, font=('Arial', 10))
logo_path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
browse_logo_button = ttk.Button(logo_frame, text="Browse", command=browse_logo)
browse_logo_button.pack(side=tk.RIGHT)

# Resolution selection
ttk.Label(custom_frame, text="Quality/Resolution:").pack(anchor=tk.W, pady=(10, 0))
resolution_var = tk.StringVar(value="high")
resolution_frame = ttk.Frame(custom_frame)
resolution_frame.pack(fill=tk.X, pady=(0, 10))
ttk.Radiobutton(resolution_frame, text="Standard", variable=resolution_var, value="standard").pack(side=tk.LEFT, padx=(0, 15))
ttk.Radiobutton(resolution_frame, text="High Quality", variable=resolution_var, value="high").pack(side=tk.LEFT, padx=(0, 15))
ttk.Radiobutton(resolution_frame, text="Ultra High", variable=resolution_var, value="ultra").pack(side=tk.LEFT)

# QR Code Style selection
ttk.Label(custom_frame, text="QR Code Style:").pack(anchor=tk.W, pady=(10, 0))
qr_style_var = tk.StringVar(value="square")
qr_style_frame = ttk.Frame(custom_frame)
qr_style_frame.pack(fill=tk.X, pady=(0, 10))
ttk.Radiobutton(qr_style_frame, text="Square", variable=qr_style_var, value="square").pack(side=tk.LEFT, padx=(0, 15))
ttk.Radiobutton(qr_style_frame, text="Rounded", variable=qr_style_var, value="rounded").pack(side=tk.LEFT, padx=(0, 15))
ttk.Radiobutton(qr_style_frame, text="Circular Dots", variable=qr_style_var, value="circular").pack(side=tk.LEFT)

# Corner Marker Style selection
ttk.Label(custom_frame, text="Corner Marker Style:").pack(anchor=tk.W, pady=(10, 0))
corner_style_var = tk.StringVar(value="square")
corner_style_frame = ttk.Frame(custom_frame)
corner_style_frame.pack(fill=tk.X, pady=(0, 10))
ttk.Radiobutton(corner_style_frame, text="Square", variable=corner_style_var, value="square").pack(side=tk.LEFT, padx=(0, 15))
ttk.Radiobutton(corner_style_frame, text="Rounded", variable=corner_style_var, value="rounded").pack(side=tk.LEFT, padx=(0, 15))
ttk.Radiobutton(corner_style_frame, text="Circular", variable=corner_style_var, value="circular").pack(side=tk.LEFT)

# Save location section
save_frame = ttk.LabelFrame(main_frame, text="Save Location", padding=15)
save_frame.pack(fill=tk.X, pady=(0, 10))

ttk.Label(save_frame, text="Save Directory:").pack(anchor=tk.W)
save_location_frame = ttk.Frame(save_frame)
save_location_frame.pack(fill=tk.X, pady=(0, 10))
save_path_entry = ttk.Entry(save_location_frame, font=('Arial', 10))
save_path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
save_path_entry.insert(0, os.getcwd())
browse_save_path_button = ttk.Button(save_location_frame, text="Browse", command=browse_save_path)
browse_save_path_button.pack(side=tk.RIGHT)

# Buttons
button_frame = ttk.Frame(main_frame)
button_frame.pack(fill=tk.X, pady=(0, 10))

clear_button = ttk.Button(button_frame, text="Clear All", command=clear_fields)
clear_button.pack(side=tk.LEFT, padx=(0, 10))

generate_button = ttk.Button(button_frame, text="Generate QR Code", command=generate_qr)
generate_button.pack(side=tk.RIGHT)

# QR code display
preview_frame = ttk.LabelFrame(main_frame, text="Preview", padding=15)
preview_frame.pack(fill=tk.BOTH, expand=True)

qr_label = ttk.Label(preview_frame, text="Generated QR code will appear here", 
                    anchor=tk.CENTER, font=('Arial', 10, 'italic'))
qr_label.pack(expand=True)

# Status info
status_label = ttk.Label(main_frame, text="* Required fields", font=('Arial', 8), foreground='gray')
status_label.pack(anchor=tk.W, pady=(10, 0))

# Run the GUI
window.mainloop()
