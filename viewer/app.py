"""Windows desktop viewer for research metadata only."""
from __future__ import annotations

import json
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from model import NOTICE, open_decoded, open_sysex


class Viewer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('PC1X Program Viewer — read only')
        self.geometry('1180x720')
        self.source = None
        self.kind = None
        self.data = None
        self.confirmed = tk.BooleanVar(value=False)
        bar = ttk.Frame(self, padding=8)
        bar.pack(fill='x')
        ttk.Button(bar, text='Open Program (.syx)', command=lambda: self.choose('sysex')).pack(side='left')
        ttk.Button(bar, text='Open decoded body (synthetic)', command=lambda: self.choose('decoded')).pack(side='left', padx=5)
        ttk.Button(bar, text='Export JSON report', command=self.export).pack(side='left')
        ttk.Checkbutton(bar, text='PC2 Algorithm 2 context independently confirmed',
                        variable=self.confirmed, command=self.reload).pack(side='left', padx=12)
        self.info = tk.StringVar(value='Open one file to inspect it.')
        ttk.Label(self, textvariable=self.info, wraplength=1140, padding=(10, 5)).pack(fill='x')
        ttk.Label(self, text=NOTICE, wraplength=1140, foreground='#793800', padding=(10, 5)).pack(fill='x')
        panel = ttk.Panedwindow(self, orient='horizontal')
        panel.pack(fill='both', expand=True, padx=8, pady=8)
        self.layers = tk.Listbox(panel, width=14, exportselection=False)
        self.layers.bind('<<ListboxSelect>>', self.show_layer)
        panel.add(self.layers, weight=0)
        holder = ttk.Frame(panel)
        panel.add(holder, weight=1)
        columns = ('absolute', 'relative', 'raw', 'description', 'sample', 'tier')
        self.table = ttk.Treeview(holder, columns=columns, show='headings')
        for name, label, width in [('absolute','Body offset',85),('relative','Layer offset',85),
                                   ('raw','Raw hex',85),('description','Field candidate',275),
                                   ('sample','PC2 sample label',180),('tier','Evidence',200)]:
            self.table.heading(name, text=label)
            self.table.column(name, width=width, anchor='w')
        yscroll = ttk.Scrollbar(holder, orient='vertical', command=self.table.yview)
        xscroll = ttk.Scrollbar(holder, orient='horizontal', command=self.table.xview)
        self.table.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.table.grid(row=0, column=0, sticky='nsew')
        yscroll.grid(row=0, column=1, sticky='ns')
        xscroll.grid(row=1, column=0, sticky='ew')
        holder.rowconfigure(0, weight=1)
        holder.columnconfigure(0, weight=1)

    def choose(self, kind):
        path = filedialog.askopenfilename(filetypes=[('SysEx', '*.syx')] if kind == 'sysex' else [('Decoded body', '*.*')])
        if path:
            self.source, self.kind = Path(path), kind
            self.reload()

    def reload(self):
        if not self.source:
            return
        try:
            loader = open_sysex if self.kind == 'sysex' else open_decoded
            data = loader(self.source, pc2_algorithm2_confirmed=self.confirmed.get())
        except (OSError, ValueError, KeyError) as exc:
            self.data = None
            self.layers.delete(0, 'end')
            self.table.delete(*self.table.get_children())
            self.info.set('No valid file loaded.')
            messagebox.showerror('Unable to open', str(exc))
            return
        self.data = data
        self.info.set(f"Name: {data['name'] or 'unknown'} | input: {data['input_type']} | "
                      f"{data['input_bytes']} bytes | body: {data['body_bytes']} bytes | "
                      f"layers: {data['layer_count']} | checksum: {data['checksum']} | {data['validation']}")
        self.layers.delete(0, 'end')
        for layer in data['layers']:
            self.layers.insert('end', f"Layer {layer['layer']}")
        self.layers.selection_set(0)
        self.show_layer()

    def show_layer(self, _event=None):
        self.table.delete(*self.table.get_children())
        if not self.data or not self.layers.curselection():
            return
        layer = self.data['layers'][self.layers.curselection()[0]]
        for f in layer['fields']:
            self.table.insert('', 'end', values=(f['absolute_offset'], f['relative_offset'], f['raw_hex'],
                                                f['description'], f['pc2_sample_label'] or 'unknown',
                                                ', '.join(f['evidence_tiers'])))

    def export(self):
        if not self.data:
            messagebox.showinfo('No report', 'Open a file first.')
            return
        target = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON report', '*.json')])
        if not target:
            return
        try:
            path = Path(target)
            if path.suffix.lower() != '.json' or path.resolve() == self.source.resolve():
                raise ValueError('Choose a different .json file for the descriptive report.')
            path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        except (OSError, ValueError) as exc:
            messagebox.showerror('Export failed', str(exc))


if __name__ == '__main__':
    Viewer().mainloop()
