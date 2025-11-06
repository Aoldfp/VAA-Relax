import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont
from PIL import Image, ImageTk
import os

HEADER_COLOR = '#5b78a8'
SIDEBAR_WIDTH = 233
SIDEBAR_HEIGHT = 620
SIDEBAR_TOP = 12
CARD_BG = 'white'


class Screen17(tk.Frame):
    """Pantalla de Ajustes de la aplicacion."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller

        self.root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        self.assets_dirs = [
            os.path.join(self.root_dir, 'Archivos de pantalla'),
            os.path.join(self.root_dir, 'Archivos pantalla 10'),
        ]

        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._populate_settings()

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

        title = tk.Label(header, text='Ajustes', bg=HEADER_COLOR,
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

        items = ['Mis lugares', 'Mis reservas', 'Cupones', 'Realidad Aumentada', 'Reseñas', 'Compartidos']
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
    def _populate_settings(self):
        header_box = tk.Frame(self.content_frame, bg='white')
        header_box.pack(fill='x', pady=(0, 12))
        tk.Label(header_box, text='Configuracion general', bg='white', fg='#23324f',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text='Administra tu cuenta, ajusta el idioma y controla tus notificaciones.',
                 bg='white', fg='#555', font=('Arial', 9)).pack(anchor='w', pady=(4, 0))

        self._build_account_section()
        self._build_preference_section()
        self._build_security_section()

    def _build_account_section(self):
        card = tk.Frame(self.content_frame, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=12)

        tk.Label(card, text='Cuenta', font=('Arial', 15, 'bold'), bg=CARD_BG, fg='#1f2d4a').pack(anchor='w', padx=14, pady=(12, 6))

        fields = [
            ('Nombre', 'Adolfo Perez'),
            ('Correo', 'adolfo@example.com'),
            ('Telefono', '+52 55 1234 5678')
        ]
        for label, value in fields:
            row = tk.Frame(card, bg=CARD_BG)
            row.pack(fill='x', padx=14, pady=4)
            tk.Label(row, text=label, bg=CARD_BG, fg='#555', width=12, anchor='w').pack(side='left')
            entry = tk.Entry(row, relief='flat', bg='#f5f5f8')
            entry.insert(0, value)
            entry.pack(side='left', fill='x', expand=True, padx=(6, 0))

        actions = tk.Frame(card, bg='#f6f6f7')
        actions.pack(fill='x', pady=(8, 0))
        ttk.Button(actions, text='Guardar cambios', command=lambda: messagebox.showinfo('Cuenta', 'Datos actualizados.')).pack(side='left', padx=12, pady=10)
        ttk.Button(actions, text='Eliminar cuenta', command=lambda: messagebox.showwarning('Cuenta', 'Contacta a soporte para eliminar tu cuenta.')).pack(side='right', padx=12)

    def _build_preference_section(self):
        card = tk.Frame(self.content_frame, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=12)

        tk.Label(card, text='Preferencias', font=('Arial', 15, 'bold'), bg=CARD_BG, fg='#1f2d4a').pack(anchor='w', padx=14, pady=(12, 6))

        # Idioma
        lang_row = tk.Frame(card, bg=CARD_BG)
        lang_row.pack(fill='x', padx=14, pady=6)
        tk.Label(lang_row, text='Idioma', bg=CARD_BG, fg='#555', width=12, anchor='w').pack(side='left')
        ttk.Combobox(lang_row, values=['Español', 'English', 'Portugues'], state='readonly').pack(side='left')

        # Notificaciones
        notif_row = tk.Frame(card, bg=CARD_BG)
        notif_row.pack(fill='x', padx=14, pady=6)
        tk.Label(notif_row, text='Notificaciones', bg=CARD_BG, fg='#555', width=12, anchor='w').pack(side='left')
        notif_state = tk.StringVar(value='Activadas')
        ttk.Checkbutton(notif_row, text='Recibir promociones', variable=tk.BooleanVar(value=True)).pack(side='left')
        ttk.Checkbutton(notif_row, text='Recordatorios de reservas', variable=tk.BooleanVar(value=True)).pack(side='left', padx=(12, 0))

        # Tema visual
        theme_row = tk.Frame(card, bg=CARD_BG)
        theme_row.pack(fill='x', padx=14, pady=6)
        tk.Label(theme_row, text='Tema', bg=CARD_BG, fg='#555', width=12, anchor='w').pack(side='left')
        ttk.Radiobutton(theme_row, text='Claro', value='light').pack(side='left')
        ttk.Radiobutton(theme_row, text='Oscuro', value='dark').pack(side='left')

    def _build_security_section(self):
        card = tk.Frame(self.content_frame, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=12)

        tk.Label(card, text='Seguridad', font=('Arial', 15, 'bold'), bg=CARD_BG, fg='#1f2d4a').pack(anchor='w', padx=14, pady=(12, 6))

        opts = [
            ('Cambiar contraseña', lambda: messagebox.showinfo('Seguridad', 'Se enviara un enlace de cambio.')),
            ('Activar verificacion en dos pasos', lambda: messagebox.showinfo('Seguridad', 'Se enviara un codigo via SMS.')),
            ('Dispositivos conectados', lambda: messagebox.showinfo('Seguridad', 'Lista de dispositivos vinculados.')),
        ]
        for text, action in opts:
            ttk.Button(card, text=text, command=action).pack(anchor='w', padx=14, pady=6)

        logs = tk.Frame(card, bg='#f6f6f7')
        logs.pack(fill='x', pady=(10, 0))
        tk.Label(logs, text='Ultimos accesos', bg='#f6f6f7', fg='#555', font=('Arial', 11, 'bold')).pack(anchor='w', padx=14, pady=(6, 0))
        history = tk.Listbox(logs, height=4)
        history.insert('end', '27/10/2025 21:32 - Web (Chrome)')
        history.insert('end', '26/10/2025 18:05 - iOS App')
        history.insert('end', '25/10/2025 09:11 - Android App')
        history.insert('end', '24/10/2025 12:54 - Web (Firefox)')
        history.pack(fill='x', padx=14, pady=(0, 10))

    # ------------------------------------------------------------------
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


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 17 - Ajustes')
    app = Screen17(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
