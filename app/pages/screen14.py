import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont
from PIL import Image, ImageTk
import os
import unicodedata

HEADER_COLOR = '#5b78a8'
SIDEBAR_WIDTH = 233
SIDEBAR_HEIGHT = 620
SIDEBAR_TOP = 12
CARD_BG = 'white'


class Screen14(tk.Frame):
    """Pantalla de "Mis lugares" con destinos favoritos."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller

        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))
        self.assets_dirs = [
            os.path.join(self.root_dir, 'Archivos de pantalla'),
            os.path.join(self.root_dir, 'Archivos pantalla 10'),
        ]

        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._populate_places()

    # ------------------------------------------------------------------
    def _build_header(self):
        header = tk.Frame(self, bg=HEADER_COLOR, height=56)
        header.pack(fill='x')
        header.pack_propagate(False)

        left = tk.Frame(header, bg=HEADER_COLOR)
        left.pack(side='left', padx=10)
        burger = tk.Canvas(left, width=32, height=32, bg=HEADER_COLOR, highlightthickness=0, cursor='hand2')
        burger.pack(side='left', padx=(6, 6))
        for y in (8, 16, 24):
            burger.create_line(6, y, 26, y, fill='black', width=3)
        burger.bind('<Button-1>', lambda e: self._toggle_sidebar())

        title = tk.Label(header, text='Mis lugares', bg=HEADER_COLOR,
                         fg='white', font=('Arial', 16, 'bold'))
        title.place(relx=0.5, rely=0.5, anchor='center')

    def _build_main_canvas(self):
        self.main_canvas = tk.Canvas(self, bg='white', highlightthickness=0)
        self.vscroll = ttk.Scrollbar(self, orient='vertical', command=self.main_canvas.yview)
        self.main_canvas.configure(yscrollcommand=self.vscroll.set)
        self.main_canvas.pack(side='left', fill='both', expand=True)
        self.vscroll.pack(side='right', fill='y')

        self.content_frame = tk.Frame(self.main_canvas, bg='white', padx=16, pady=16)
        self.canvas_window = self.main_canvas.create_window((0, 0), window=self.content_frame, anchor='nw')

        self.content_frame.bind('<Configure>', lambda e: self.main_canvas.configure(scrollregion=self.main_canvas.bbox('all')))
        self.main_canvas.bind('<Configure>', lambda e: self.main_canvas.itemconfigure(self.canvas_window, width=e.width))

    def _build_sidebar(self):
        self.sidebar = tk.Frame(self, width=SIDEBAR_WIDTH, bg=HEADER_COLOR, height=SIDEBAR_HEIGHT)
        self.sidebar.place(x=-SIDEBAR_WIDTH, y=SIDEBAR_TOP, height=SIDEBAR_HEIGHT)
        self.sidebar_open = False

        padx = 14
        pady = 8
        fg = 'white'

        tk.Label(self.sidebar, text='Buscar', bg=HEADER_COLOR, fg=fg,
                 font=('Arial', 16, 'bold')).pack(anchor='w', padx=padx, pady=(12, 6))

        search_row = tk.Frame(self.sidebar, bg=HEADER_COLOR)
        search_row.pack(fill='x', padx=padx)
        tk.Entry(search_row, bg=HEADER_COLOR, fg=fg, insertbackground=fg, relief='flat').pack(side='left', fill='x', expand=True)
        tk.Frame(self.sidebar, bg=fg, height=2).pack(fill='x', padx=padx, pady=(2, 6))

        items = ['Mis lugares', 'Mis reservas', 'Cupones', 'Realidad Aumentada', 'Resenas', 'Compartidos']
        self.item_font_norm = tkfont.Font(family='Arial', size=16, weight='bold')
        self.item_font_hover = tkfont.Font(family='Arial', size=16, weight='bold', underline=1)
        for text in items:
            lbl = tk.Label(self.sidebar, text=text, bg=HEADER_COLOR, fg=fg, font=self.item_font_norm,
                           cursor='hand2', justify='left')
            lbl.pack(anchor='w', padx=padx, pady=pady)
            lbl.bind('<Enter>', lambda e, w=lbl: w.config(font=self.item_font_hover))
            lbl.bind('<Leave>', lambda e, w=lbl: w.config(font=self.item_font_norm))

        tk.Frame(self.sidebar, bg=HEADER_COLOR).pack(expand=True, fill='both')
        ajustes = tk.Label(self.sidebar, text='Ajustes', bg=HEADER_COLOR, fg=fg,
                           font=self.item_font_norm, cursor='hand2')
        ajustes.pack(anchor='w', padx=padx, pady=(0, 10))
        ajustes.bind('<Enter>', lambda e: ajustes.config(font=self.item_font_hover))
        ajustes.bind('<Leave>', lambda e: ajustes.config(font=self.item_font_norm))

    def _toggle_sidebar(self):
        target = 0 if not self.sidebar_open else -SIDEBAR_WIDTH
        self.sidebar_open = not self.sidebar_open
        self._animate_sidebar(target)

    def _animate_sidebar(self, target_x, step=20):
        try:
            current = self.sidebar.winfo_x()
        except tk.TclError:
            return
        if current == target_x:
            return
        direction = 1 if target_x > current else -1
        nxt = current + direction * step
        if (direction == 1 and nxt > target_x) or (direction == -1 and nxt < target_x):
            nxt = target_x
        self.sidebar.place(x=nxt, y=SIDEBAR_TOP, height=SIDEBAR_HEIGHT)
        self.after(10, lambda: self._animate_sidebar(target_x, step))

    def _scan_asset(self, name_root: str):
        normalized = self._normalize(name_root)
        for directory in self.assets_dirs:
            if not os.path.isdir(directory):
                continue
            for fname in os.listdir(directory):
                stem, ext = os.path.splitext(fname)
                if ext.lower() not in ('.jpg', '.jpeg', '.png'):
                    continue
                if self._normalize(stem).replace(' ', '') == normalized:
                    return os.path.join(directory, fname)
        return None

    @staticmethod
    def _normalize(text: str):
        return ''.join(ch for ch in unicodedata.normalize('NFD', text)
                       if unicodedata.category(ch) != 'Mn').lower()

    def _populate_places(self):
        header_box = tk.Frame(self.content_frame, bg='white')
        header_box.pack(fill='x', pady=(0, 12))

        tk.Label(header_box, text='Tus destinos favoritos', bg='white', fg='#303a4d',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text='Organiza y retoma los lugares que guardaste para tu proxima aventura.',
                 bg='white', fg='#555', font=('Arial', 8)).pack(anchor='w', pady=(4, 0))

        filter_box = tk.Frame(self.content_frame, bg='white')
        filter_box.pack(fill='x', pady=(0, 16))
        tk.Label(filter_box, text='Ordenar por:', bg='white', fg='#666').pack(side='left', padx=(0, 8))
        ttk.Combobox(filter_box, values=['Fecha agregada', 'Calificacion', 'Precio', 'Popularidad'],
                     state='readonly', width=18).pack(side='left')
        ttk.Button(filter_box, text='Agregar nuevo', command=lambda: messagebox.showinfo('Agregar', 'Funcion en desarrollo.')).pack(side='right')

        places = [
            {
                'name': 'Resort Bahia Serena',
                'location': 'Cancun, Mexico',
                'rating': 4.8,
                'tags': ['Todo incluido', 'Spa', 'Playa privada'],
                'image': self._scan_asset('imagen1')
            },
            {
                'name': 'Aventura Paseo en Bici',
                'location': 'Valle de Bravo, Mexico',
                'rating': 4.6,
                'tags': ['Outdoor', 'Familiar', 'Guia local'],
                'image': self._scan_asset('imagen2')
            },
            {
                'name': 'Hotel Paraiso Boutique',
                'location': 'Tulum, Mexico',
                'rating': 4.9,
                'tags': ['Solo adultos', 'Alta cocina', 'Vista al mar'],
                'image': self._scan_asset('imagen3')
            },
        ]

        self.preview_refs = []
        for place in places:
            self._create_place_card(place)

    def _create_place_card(self, place):
        card = tk.Frame(self.content_frame, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=10)

        top = tk.Frame(card, bg=CARD_BG)
        top.pack(fill='x', padx=14, pady=12)

        img_path = place.get('image')
        if img_path and os.path.exists(img_path):
            try:
                img = Image.open(img_path).convert('RGB')
                w, h = img.size
                scale = min(160 / w, 120 / h, 1)
                if scale != 1:
                    img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.preview_refs.append(photo)
                tk.Label(top, image=photo, bg=CARD_BG).pack(side='left', padx=(0, 12))
            except Exception:
                tk.Label(top, text='Imagen no disponible', bg=CARD_BG, fg='red').pack(side='left', padx=(0, 12))
        else:
            tk.Label(top, text='Sin imagen', bg=CARD_BG, fg='#888').pack(side='left', padx=(0, 12))

        info = tk.Frame(top, bg=CARD_BG)
        info.pack(side='left', fill='both', expand=True)

        tk.Label(info, text=place['name'], font=('Arial', 15, 'bold'), bg=CARD_BG, fg='#23314d').pack(anchor='w')
        tk.Label(info, text=place['location'], font=('Arial', 11), bg=CARD_BG, fg='#555').pack(anchor='w')

        rating_frame = tk.Frame(info, bg=CARD_BG)
        rating_frame.pack(anchor='w', pady=(6, 2))
        tk.Label(rating_frame, text=f"Rating {place['rating']}", font=('Arial', 12, 'bold'), bg=CARD_BG, fg='#f4a200').pack(side='left')
        tk.Label(rating_frame, text='Mi calificacion', font=('Arial', 11), bg=CARD_BG, fg='#777').pack(side='left', padx=(6, 0))

        tags_frame = tk.Frame(info, bg=CARD_BG)
        tags_frame.pack(anchor='w', pady=(6, 2))
        for tag in place.get('tags', []):
            tk.Label(tags_frame, text=tag, bg='#eef2ff', fg='#354274', font=('Arial', 10), padx=8, pady=2).pack(side='left', padx=4)

        actions = tk.Frame(card, bg='#f5f5f7')
        actions.pack(fill='x')
        ttk.Button(actions, text='Ver detalles', command=lambda p=place: self._show_details(p)).pack(side='left', padx=12, pady=10)
        ttk.Button(actions, text='Ver en mapa', command=lambda p=place: self._show_map(p)).pack(side='left')
        ttk.Button(actions, text='Eliminar favorito', command=lambda p=place, c=card: self._remove_place(p, c)).pack(side='right', padx=12)

    def _show_details(self, place):
        messagebox.showinfo('Detalles', f"{place['name']}\nUbicacion: {place['location']}\nRating: {place['rating']}")

    def _show_map(self, place):
        messagebox.showinfo('Mapa', f"Abrir mapa para {place['location']} (funcion en desarrollo).")

    def _remove_place(self, place, card_widget):
        if messagebox.askyesno('Eliminar favorito', f"Quitar '{place['name']}' de tus favoritos?"):
            card_widget.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 14 - Mis lugares')
    app = Screen14(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x932')
    root.resizable(True, True)
    root.mainloop()
