import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw
import os


HEADER_COLOR = '#5b78a8'
PRIMARY_COLOR = '#3f60a8'
PRIMARY_DARK = '#2f4b86'
MUTED_GRAY = '#b8bcc6'


class Screen11(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller

        # Paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))
        assets_dir = os.path.join(root_dir, 'Archivos pantalla 10')
        # Buscar la imagen de fondo en varias ubicaciones conocidas
        candidates = [
            os.path.join(assets_dir, 'Imagen de fondo.jpg'),
            os.path.join(root_dir, 'Imagen de fondo.jpg'),
        ]
        bg_path = next((p for p in candidates if os.path.exists(p)), candidates[0])

        # (El fondo se dibuja dentro del canvas principal más abajo)

        # Header
        header = tk.Frame(self, bg=HEADER_COLOR, height=56)
        header.pack(fill='x')
        header.pack_propagate(False)

        left = tk.Frame(header, bg=HEADER_COLOR)
        left.pack(side='left', padx=8)
        back = tk.Label(left, text='←', bg=HEADER_COLOR, fg='black', font=('Arial', 16), cursor='hand2')
        back.pack(side='left', padx=(6, 6))
        back.bind('<Button-1>', lambda e: print('Accion: Back'))

        title = tk.Label(header, text='PERFIL DE USUARIO', bg=HEADER_COLOR, fg='white', font=('Arial', 16, 'bold'))
        title.place(relx=0.5, rely=0.5, anchor='center')

        # engranaje removido para centrar el título

        # Scrollable content over bg (dibujamos el fondo en el canvas)
        canvas = tk.Canvas(self, bg='white', highlightthickness=0)
        vscroll = ttk.Scrollbar(self, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vscroll.set)
        canvas.pack(side='left', fill='both', expand=True)
        vscroll.pack(side='right', fill='y')

        # Imagen de fondo dentro del canvas
        self._bg_img_ref = None
        self._bg_img_item = None

        content = tk.Frame(canvas, bg='white', padx=12, pady=8)
        win = canvas.create_window((0, 0), window=content, anchor='nw')

        def on_frame_cfg(_=None):
            canvas.configure(scrollregion=canvas.bbox('all'))
        def _render_canvas_bg(width=None, height=None):
            try:
                if not os.path.exists(bg_path):
                    return
                w = width or max(1, canvas.winfo_width())
                h = height or max(1, canvas.winfo_height())
                if w <= 1 or h <= 1:
                    return
                img = Image.open(bg_path).convert('RGB')
                iw, ih = img.size
                # Background cover (sin deformar): escalar y recortar al centro
                scale = max(w / iw, h / ih)
                nw, nh = int(iw * scale), int(ih * scale)
                img = img.resize((nw, nh), Image.Resampling.LANCZOS)
                # Recorte centrado
                left = max(0, (nw - w) // 2)
                top = max(0, (nh - h) // 2)
                img = img.crop((left, top, left + w, top + h))
                self._bg_img_ref = ImageTk.PhotoImage(img)
                if self._bg_img_item is None:
                    self._bg_img_item = canvas.create_image(0, 0, image=self._bg_img_ref, anchor='nw')
                else:
                    canvas.itemconfigure(self._bg_img_item, image=self._bg_img_ref)
                canvas.tag_lower(self._bg_img_item)
            except Exception:
                pass

        def on_canvas_cfg(event):
            try:
                # Limitar ancho del contenido para que se vea el fondo alrededor
                content_w = min(max(300, event.width - 40), 360)
                canvas.itemconfigure(win, width=content_w)
                # Centrar el contenido horizontalmente
                cx = max(0, (event.width - content_w) // 2)
                canvas.coords(win, cx, 0)
                # Render del fondo con algoritmo cover
                _render_canvas_bg(event.width, event.height)
            except Exception:
                pass
        content.bind('<Configure>', on_frame_cfg)
        canvas.bind('<Configure>', on_canvas_cfg)
        # Primer render tras construir y también al redimensionar el contenedor
        self.after(80, _render_canvas_bg)
        self.bind('<Configure>', lambda e: _render_canvas_bg())

        # Foto title + avatar placeholder
        tk.Label(content, text='Foto', bg='white', fg='black', font=('Arial', 16, 'bold')).pack(pady=(10, 6))
        avatar = tk.Canvas(content, width=120, height=120, bg='white', highlightthickness=0)
        avatar.pack()
        avatar.create_oval(2, 2, 118, 118, fill='#d3d5db', outline='#7a7d86')

        # Card for inputs (rounded via Canvas background)
        card_w = 360
        card_h = 260
        card_container = tk.Frame(content, bg='white', pady=8)
        card_container.pack(pady=(10, 12))

        card_bg = tk.Canvas(card_container, width=card_w, height=card_h, bg='white', highlightthickness=0)
        card_bg.pack()

        def round_rect(cnv, x1, y1, x2, y2, r=18, **kw):
            points = [
                x1+r, y1,
                x2-r, y1,
                x2, y1,
                x2, y1+r,
                x2, y2-r,
                x2, y2,
                x2-r, y2,
                x1+r, y2,
                x1, y2,
                x1, y2-r,
                x1, y1+r,
                x1, y1,
            ]
            return cnv.create_polygon(points, smooth=True, **kw)

        round_rect(card_bg, 2, 2, card_w-2, card_h-2, r=24, fill='white', outline='white')

        # Inputs stacked on the card using an overlay frame
        inputs_frame = tk.Frame(card_container, bg='white')
        inputs_frame.place(relx=0.5, rely=0.5, anchor='center', width=card_w-40, height=card_h-40)

        placeholders = [
            'Nombre completo',
            'Correo',
            'Telefono',
            'Fecha de Nacimiento',
            'Domicilio',
            'Pais',
        ]

        self.entries = []

        def make_row(parent, text):
            row = tk.Frame(parent, bg='white')
            row.pack(fill='x', pady=6)
            e = tk.Entry(row, relief='flat', bg='white', fg='#333', insertbackground='#333', font=('Arial', 12))
            e.pack(fill='x', padx=4)
            e.insert(0, text)
            e.config(fg='#888')

            def on_focus_in(ev):
                if e.get() == text:
                    e.delete(0, 'end')
                    e.config(fg='#222')
                underline.config(bg='#7a7d86')
            def on_focus_out(ev):
                if not e.get():
                    e.insert(0, text)
                    e.config(fg='#888')
                underline.config(bg='#d0d2d8')
            e.bind('<FocusIn>', on_focus_in)
            e.bind('<FocusOut>', on_focus_out)

            underline = tk.Frame(row, height=2, bg='#d0d2d8')
            underline.pack(fill='x', padx=4, pady=(2, 0))
            return e

        for ph in placeholders:
            self.entries.append(make_row(inputs_frame, ph))

        # Buttons
        def make_btn(parent, text, bg, fg='white'):
            btn = tk.Label(parent, text=text, bg=bg, fg=fg, font=('Arial', 13, 'bold'), padx=18, pady=10, cursor='hand2')
            btn.pack(fill='x', pady=6)
            def enter(_): btn.config(bg=PRIMARY_DARK if bg == PRIMARY_COLOR else '#9aa3ba')
            def leave(_): btn.config(bg=bg)
            btn.bind('<Enter>', enter)
            btn.bind('<Leave>', leave)
            return btn

        buttons_box = tk.Frame(content, bg='white')
        buttons_box.pack(fill='x', padx=22, pady=(6, 10))

        edit_btn = make_btn(buttons_box, 'Editar Informacion', PRIMARY_COLOR)
        edit_btn.bind('<Button-1>', lambda e: print('Accion: Editar informacion'))

        save_btn = make_btn(buttons_box, 'Guardar Cambios', PRIMARY_COLOR)
        save_btn.bind('<Button-1>', lambda e: print('Accion: Guardar cambios'))

        bottom_row = tk.Frame(content, bg='white')
        bottom_row.pack(fill='x', padx=22, pady=(2, 16))

        logout = tk.Label(bottom_row, text='Cerrar Sesion', bg=PRIMARY_COLOR, fg='white', font=('Arial', 13, 'bold'), padx=18, pady=10, cursor='hand2')
        logout.pack(side='left', fill='x', expand=True, padx=(0, 8))
        logout.bind('<Enter>', lambda e: logout.config(bg=PRIMARY_DARK))
        logout.bind('<Leave>', lambda e: logout.config(bg=PRIMARY_COLOR))
        logout.bind('<Button-1>', lambda e: print('Accion: Cerrar sesion'))

        delete = tk.Label(bottom_row, text='Eliminar Cuenta', bg=MUTED_GRAY, fg='white', font=('Arial', 13, 'bold'), padx=18, pady=10, cursor='hand2')
        delete.pack(side='left', fill='x', expand=True, padx=(8, 0))
        delete.bind('<Enter>', lambda e: delete.config(bg='#a5aaba'))
        delete.bind('<Leave>', lambda e: delete.config(bg=MUTED_GRAY))
        delete.bind('<Button-1>', lambda e: print('Accion: Eliminar cuenta'))


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 11 - Perfil de Usuarios')
    app = Screen11(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x932')
    try:
        root.minsize(430, 800)
        root.maxsize(430, 800)
        root.resizable(True, True)
    except Exception:
        pass
    root.mainloop()
