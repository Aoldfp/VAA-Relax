import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os

HEADER_COLOR = '#5b78a8'

class Screen12(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller

        # Obtener la ruta base del proyecto
        current_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))

        # Rutas de tus imágenes
        img_paths = [
            os.path.join(root_dir, "Reseña1.jpg"),
            os.path.join(root_dir, "Reseña2.jpg")
        ]

        # Encabezado
        header = tk.Frame(self, bg=HEADER_COLOR, height=56)
        header.pack(fill='x')
        header.pack_propagate(False)

        # Botón de menú (hamburguesa) a la izquierda
        left = tk.Frame(header, bg=HEADER_COLOR)
        left.pack(side='left', padx=8)
        burger = tk.Canvas(left, width=32, height=32, bg=HEADER_COLOR, highlightthickness=0, cursor='hand2')
        burger.pack(side='left', padx=(6, 6))
        for y in (8, 16, 24):
            burger.create_line(6, y, 26, y, fill='black', width=3)
        burger.bind('<Button-1>', lambda e: print('Accion: abrir menu'))

        title = tk.Label(header, text='Reseñas', bg=HEADER_COLOR, fg='white', font=('Arial', 16, 'bold'))
        title.place(relx=0.5, rely=0.5, anchor='center')

        # Contenedor desplazable
        canvas = tk.Canvas(self, bg='white', highlightthickness=0)
        vscroll = ttk.Scrollbar(self, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vscroll.set)
        canvas.pack(side='left', fill='both', expand=True)
        vscroll.pack(side='right', fill='y')

        content = tk.Frame(canvas, bg='white')
        win = canvas.create_window((0, 0), window=content, anchor='nw')

        def on_frame_cfg(_=None):
            canvas.configure(scrollregion=canvas.bbox('all'))
        content.bind('<Configure>', on_frame_cfg)

        # Mantener referencias para evitar que se borren las imágenes
        self._img_refs = []
        self._img_originals = []
        self._img_labels = []

        # Función para agregar una barra separadora azul
        def add_separator(parent):
            sep = tk.Frame(parent, bg=HEADER_COLOR, height=18)
            sep.pack(fill='x', pady=(8, 8))

        # Cargar las imágenes
        for idx, p in enumerate(img_paths):
            add_separator(content)
            if not os.path.exists(p):
                tk.Label(content, text=f'No se encontró la imagen: {os.path.basename(p)}',
                         bg='white', fg='red', font=('Arial', 10)).pack(fill='x', padx=10, pady=10)
                continue

            try:
                img = Image.open(p).convert('RGB')
                self._img_originals.append(img)
                photo = ImageTk.PhotoImage(img)
                self._img_refs.append(photo)

                lbl = tk.Label(content, image=photo, bg='white')
                lbl.pack(padx=8, pady=4)
                self._img_labels.append(lbl)
            except Exception as e:
                tk.Label(content, text=f'Error cargando {os.path.basename(p)}: {e}',
                         bg='white', fg='red', font=('Arial', 10)).pack(fill='x', padx=10, pady=10)

        add_separator(content)

        # Ajustar tamaño automático al cambiar ancho de ventana
        def render_images_for_width(width):
            if not self._img_originals:
                return
            target_w = max(320, min(width - 20, 410))
            new_refs = []
            for img, lbl in zip(self._img_originals, self._img_labels):
                w, h = img.size
                scale = target_w / float(w)
                nh = int(h * scale)
                scaled = img.resize((target_w, nh), Image.Resampling.LANCZOS)
                ref = ImageTk.PhotoImage(scaled)
                lbl.configure(image=ref)
                new_refs.append(ref)
            self._img_refs = new_refs

        def on_canvas_cfg(event):
            try:
                canvas.itemconfigure(win, width=event.width)
                render_images_for_width(event.width)
            except Exception:
                pass

        canvas.bind('<Configure>', on_canvas_cfg)

if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 12 - Reseñas')
    app = Screen12(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
