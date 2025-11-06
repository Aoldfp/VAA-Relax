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


class Screen15(tk.Frame):
    """Pantalla de "Mis reservas" con historial y activas."""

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
        self._populate_reservations()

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

        title = tk.Label(header, text='Mis reservas', bg=HEADER_COLOR,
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
    def _populate_reservations(self):
        self.preview_refs = []
        header_box = tk.Frame(self.content_frame, bg='white')
        header_box.pack(fill='x', pady=(0, 12))
        tk.Label(header_box, text='Tus reservas', bg='white', fg='#23314d',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text='Consulta tus proximas estancias y actividades, y revisa lo que ya disfrutaste.',
                 bg='white', fg='#555', font=('Arial', 8)).pack(anchor='w', pady=(4, 0))

        self._build_active_section()
        self._build_history_section()

    def _build_active_section(self):
        section = tk.Frame(self.content_frame, bg='white')
        section.pack(fill='x', pady=(10, 20))

        title_row = tk.Frame(section, bg='white')
        title_row.pack(fill='x')
        tk.Label(title_row, text='Reservas activas', bg='white', fg='#30405d', font=('Arial', 15, 'bold')).pack(side='left')
        ttk.Button(title_row, text='Ver calendario', command=lambda: messagebox.showinfo('Calendario', 'Vista calendario en desarrollo.')).pack(side='right')

        active = [
            {
                'title': 'Habitacion Deluxe - Resort Bahia Serena',
                'type': 'Hotel',
                'date': 'Salida 05 Nov 2025 | 3 noches',
                'status': 'Check-in pendiente',
                'image': self._scan_asset('imagen1')
            },
            {
                'title': 'Tour snorkel arrecife azul',
                'type': 'Actividad',
                'date': '08 Nov 2025 | 09:00 hrs',
                'status': 'Confirmado',
                'image': self._scan_asset('imagen2')
            },
        ]

        for item in active:
            self._create_reservation_card(section, item, active=True)

    def _build_history_section(self):
        section = tk.Frame(self.content_frame, bg='white')
        section.pack(fill='x', pady=(0, 10))

        tk.Label(section, text='Historial de reservas', bg='white', fg='#30405d', font=('Arial', 15, 'bold')).pack(anchor='w')

        history = [
            {
                'title': 'Hotel Paraiso Boutique',
                'type': 'Hotel',
                'date': 'Estancia 12-15 Sep 2025',
                'status': 'Completado',
                'actions': ['Ver boleta', 'Calificar experiencia'],
                'image': self._scan_asset('imagen3')
            },
            {
                'title': 'Paseo en lancha al atardecer',
                'type': 'Actividad',
                'date': '20 Ago 2025 | 18:00 hrs',
                'status': 'Completado',
                'actions': ['Repetir actividad', 'Calificar experiencia'],
                'image': self._scan_asset('Resena1')
            },
            {
                'title': 'Clase de cocina tradicional',
                'type': 'Actividad',
                'date': '10 Jul 2025 | 11:30 hrs',
                'status': 'Cancelado por cliente',
                'actions': ['Solicitar reembolso'],
                'image': self._scan_asset('Resena2')
            },
        ]

        for item in history:
            self._create_reservation_card(section, item, active=False)

    def _create_reservation_card(self, parent, data, active=True):
        card = tk.Frame(parent, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=12)

        body = tk.Frame(card, bg=CARD_BG)
        body.pack(fill='x', padx=14, pady=12)

        img_path = data.get('image')
        if img_path and os.path.exists(img_path):
            try:
                img = Image.open(img_path).convert('RGB')
                w, h = img.size
                scale = min(140 / w, 110 / h, 1)
                if scale != 1:
                    img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.preview_refs.append(photo)
                lbl_img = tk.Label(body, image=photo, bg=CARD_BG)
                lbl_img.image = photo
                lbl_img.pack(side='left', padx=(0, 12))
            except Exception:
                tk.Label(body, text='Imagen no disponible', bg=CARD_BG, fg='red').pack(side='left', padx=(0, 12))
        else:
            tk.Label(body, text='Sin imagen', bg=CARD_BG, fg='#888').pack(side='left', padx=(0, 12))

        info = tk.Frame(body, bg=CARD_BG)
        info.pack(side='left', fill='both', expand=True)

        tk.Label(info, text=data['title'], font=('Arial', 15, 'bold'), bg=CARD_BG, fg='#1f2d4a').pack(anchor='w')
        tk.Label(info, text=f"Tipo: {data['type']}", font=('Arial', 11), bg=CARD_BG, fg='#555').pack(anchor='w')
        tk.Label(info, text=data['date'], font=('Arial', 11), bg=CARD_BG, fg='#666').pack(anchor='w', pady=(4, 0))

        status_color = '#197278' if 'pendiente' in data['status'].lower() else '#1e7b1e'
        if 'cancelado' in data['status'].lower():
            status_color = '#b24545'
        tk.Label(info, text=data['status'], font=('Arial', 11, 'bold'), bg=CARD_BG, fg=status_color).pack(anchor='w', pady=(6, 2))

        actions = tk.Frame(card, bg='#f5f5f7')
        actions.pack(fill='x')

        if active:
            ttk.Button(actions, text='Ver voucher', command=lambda d=data: self._show_details(d)).pack(side='left', padx=12, pady=10)
            ttk.Button(actions, text='Modificar', command=lambda d=data: self._show_modify_dialog(d)).pack(side='left')
            ttk.Button(actions, text='Cancelar', command=lambda d=data, c=card: self._cancel_reservation(d, c)).pack(side='right', padx=12)
        else:
            for action in data.get('actions', []):
                ttk.Button(actions, text=action, command=lambda a=action, d=data: self._history_action(a, d)).pack(side='left', padx=12, pady=10)

    # ------------------------------------------------------------------
    def _show_details(self, data):
        messagebox.showinfo('Reserva', f"{data['title']}\n{data['date']}\nEstado: {data['status']}")

    def _show_modify_dialog(self, data):
        messagebox.showinfo('Modificar', f"Contacto de soporte para ajustar la reserva:\n{data['title']}")

    def _cancel_reservation(self, data, card_widget):
        if messagebox.askyesno('Cancelar', f"Seguro que deseas cancelar {data['title']}?"):
            card_widget.destroy()

    def _history_action(self, action, data):
        messagebox.showinfo('Accion', f'Accion "{action}" para {data["title"]} en desarrollo.')


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 15 - Mis reservas')
    app = Screen15(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
