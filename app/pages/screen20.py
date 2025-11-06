import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont
from PIL import Image, ImageTk
import os
import unicodedata
from datetime import datetime

HEADER_COLOR = '#5b78a8'
SIDEBAR_WIDTH = 233
SIDEBAR_HEIGHT = 620
SIDEBAR_TOP = 12
CARD_BG = 'white'


class Screen20(tk.Frame):
    """Pantalla de Cupones disponibles, activos y vencidos."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller

        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))
        self.assets_dirs = [
            os.path.join(self.root_dir, 'Archivos de pantalla'),
            os.path.join(self.root_dir, 'Archivos pantalla 10'),
        ]

        self.preview_refs = []

        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._populate_coupons()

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

        title = tk.Label(header, text='Cupones', bg=HEADER_COLOR,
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
        ajustes = tk.Label(self.sidebar, text='Configuracion', bg=HEADER_COLOR, fg=fg,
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

    # ------------------------------------------------------------------
    def _normalize(self, text: str):
        return ''.join(ch for ch in unicodedata.normalize('NFD', text)
                       if unicodedata.category(ch) != 'Mn').lower()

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

    # ------------------------------------------------------------------
    def _populate_coupons(self):
        header_box = tk.Frame(self.content_frame, bg='white')
        header_box.pack(fill='x', pady=(0, 12))
        tk.Label(header_box, text='Cupones exclusivos', bg='white', fg='#23324f',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text='Activa tus beneficios y revisa las promociones vigentes o vencidas.',
                 bg='white', fg='#555', font=('Arial', 9)).pack(anchor='w', pady=(4, 0))

        available = [
            {
                'code': 'RELAX50',
                'description': '50% OFF en actividades acuaticas seleccionadas.',
                'valid': 'Vigente hasta 15 Nov 2025',
                'image': self._scan_asset('imagen2'),
                'discount': '50%',
            },
            {
                'code': 'HOTEL20',
                'description': '20% OFF en reservaciones + upgrade gratuito.',
                'valid': 'Vigente hasta 30 Nov 2025',
                'image': self._scan_asset('imagen1'),
                'discount': '20%',
            },
        ]

        my_coupons = [
            {
                'code': 'VIP10',
                'description': '10% OFF en cualquier actividad premium.',
                'valid': 'Usado: 25 Oct 2025 12:30 hrs',
                'image': self._scan_asset('Resena1'),
                'status': 'Aplicado en Tour snorkel',
            },
            {
                'code': 'GASTRO15',
                'description': '15% OFF en experiencias gastronomicas.',
                'valid': 'Vigencia 20 Nov 2025',
                'image': self._scan_asset('imagen3'),
                'status': 'Disponible',
            },
        ]

        expired = [
            {
                'code': 'FLASH30',
                'description': '30% OFF Flash sale (caducado).',
                'valid': 'Caducó el 15 Sep 2025',
                'image': self._scan_asset('Resena2'),
            }
        ]

        self._build_section('Cupones disponibles para ti', available, 'Activar cupon', self._activate_coupon)
        self._build_section('Mis cupones', my_coupons, 'Ver detalles', self._show_details)
        self._build_section('Cupones vencidos', expired, 'Eliminar', self._delete_coupon, expired=True)

    def _build_section(self, title, items, action_label, action_handler, expired=False):
        section = tk.Frame(self.content_frame, bg='white')
        section.pack(fill='x', pady=10)

        tk.Label(section, text=title, bg='white', fg='#1f2d4a', font=('Arial', 15, 'bold')).pack(anchor='w')

        for data in items:
            card = tk.Frame(section, bg=CARD_BG, bd=1, relief='solid')
            card.pack(fill='x', pady=8)

            body = tk.Frame(card, bg=CARD_BG)
            body.pack(fill='x', padx=14, pady=12)

            img_path = data.get('image')
            if img_path and os.path.exists(img_path):
                try:
                    img = Image.open(img_path).convert('RGB')
                    w, h = img.size
                    scale = min(140 / w, 100 / h, 1)
                    if scale != 1:
                        img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    self.preview_refs.append(photo)
                    lbl_img = tk.Label(body, image=photo, bg=CARD_BG)
                    lbl_img.image = photo
                    lbl_img.pack(side='left', padx=(0, 12))
                except Exception:
                    tk.Label(body, text='Sin imagen', bg=CARD_BG, fg='#888').pack(side='left', padx=(0, 12))
            else:
                tk.Label(body, text='Sin imagen', bg=CARD_BG, fg='#888').pack(side='left', padx=(0, 12))

            info = tk.Frame(body, bg=CARD_BG)
            info.pack(side='left', fill='both', expand=True)

            tk.Label(info, text=f"Codigo: {data['code']}", font=('Arial', 14, 'bold'), bg=CARD_BG, fg='#20324f').pack(anchor='w')
            tk.Label(info, text=data['description'], font=('Arial', 11), bg=CARD_BG, fg='#555', wraplength=260, justify='left').pack(anchor='w', pady=(4, 0))
            tk.Label(info, text=data['valid'], font=('Arial', 11), bg=CARD_BG, fg='#777').pack(anchor='w', pady=(4, 0))
            extra = data.get('discount') or data.get('status')
            if extra:
                tk.Label(info, text=extra, font=('Arial', 11, 'bold'), bg=CARD_BG,
                         fg='#197278' if not expired else '#b24545').pack(anchor='w', pady=(4, 0))

            actions = tk.Frame(card, bg='#f6f6f7')
            actions.pack(fill='x')
            ttk.Button(actions, text=action_label, command=lambda d=data: action_handler(d)).pack(side='right', padx=12, pady=10)

    # ------------------------------------------------------------------
    def _activate_coupon(self, data):
        messagebox.showinfo('Cupon', f"Cupon {data['code']} activado. Se aplicara en tu proxima compra.")

    def _show_details(self, data):
        messagebox.showinfo('Cupon', f"Codigo: {data['code']}\nDetalle: {data['description']}\n{data['valid']}")

    def _delete_coupon(self, data):
        if messagebox.askyesno('Eliminar', f"¿Deseas eliminar el cupon {data['code']} de tu historial?"):
            messagebox.showinfo('Cupon', 'Cupon eliminado del historial.')


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 20 - Cupones')
    app = Screen20(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
