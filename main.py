"""Interface grafica do ValidaShop."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from validador import analisar, exportar, numero, CAMPOS, LIMITES
from pathlib import Path


def main():
    janela = tk.Tk()
    janela.title('ValidaShop - Validador de produtos')
    janela.geometry('1100x620')
    janela.minsize(800, 450)
    painel = ttk.Frame(janela, padding=16)
    painel.pack(fill='both', expand=True)
    ttk.Label(painel, text='ValidaShop', font=('Arial', 24, 'bold')).pack(anchor='w')
    ttk.Label(painel, text='Auditoria de peso e dimensoes de produtos').pack(anchor='w')
    barra = ttk.Frame(painel, padding=(0, 12))
    barra.pack(fill='x')
    entradas = []
    for campo, limite in zip(CAMPOS, LIMITES):
        ttk.Label(barra, text=campo).pack(side='left', padx=(0, 4))
        entrada = ttk.Entry(barra, width=7)
        entrada.insert(0, str(limite))
        entrada.pack(side='left', padx=(0, 12))
        entradas.append(entrada)
    botoes = ttk.Frame(painel)
    botoes.pack(fill='x')
    status = tk.StringVar(value='Importe um CSV para iniciar.')
    filtro = tk.BooleanVar(value=False)
    resultados = []
    arquivo_atual = None
    area = ttk.Frame(painel)
    area.pack(fill='both', expand=True, pady=12)
    colunas = ('Nome', 'SKU', *CAMPOS, 'Inconsistencias')
    tabela = ttk.Treeview(area, columns=colunas, show='headings')
    for campo, largura in zip(colunas, (220, 90, 85, 85, 85, 110, 420)):
        tabela.heading(campo, text=campo)
        tabela.column(campo, width=largura, stretch=False)
    y = ttk.Scrollbar(area, orient='vertical', command=tabela.yview)
    x = ttk.Scrollbar(area, orient='horizontal', command=tabela.xview)
    tabela.configure(yscrollcommand=y.set, xscrollcommand=x.set)
    tabela.grid(row=0, column=0, sticky='nsew'); y.grid(row=0, column=1, sticky='ns'); x.grid(row=1, column=0, sticky='ew')
    area.rowconfigure(0, weight=1); area.columnconfigure(0, weight=1)
    tabela.tag_configure('alerta', foreground='#a33a00')

    def atualizar():
        tabela.delete(*tabela.get_children())
        for r in resultados:
            if not filtro.get() or r[-1]:
                tabela.insert('', 'end', values=(*r[:-1], r[-1] or 'Sem alertas'), tags=('alerta',) if r[-1] else ())
        erros = sum(bool(r[-1]) for r in resultados)
        status.set(f'Total: {len(resultados)} | Sem alertas: {len(resultados)-erros} | Com alertas: {erros}')

    def processar(caminho):
        nonlocal resultados, arquivo_atual
        try:
            novos = analisar(caminho, tuple(numero(e.get()) for e in entradas))
        except (ValueError, OSError, UnicodeError) as erro:
            messagebox.showerror('Erro', str(erro)); return
        resultados = novos; arquivo_atual = caminho
        atualizar()

    def importar():
        caminho = filedialog.askopenfilename(filetypes=[('CSV', '*.csv')])
        if caminho: processar(caminho)

    def salvar():
        if arquivo_atual is None:
            messagebox.showwarning('Aviso', 'Importe um arquivo primeiro.'); return
        caminho = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv')])
        if caminho:
            if Path(caminho).resolve() == Path(arquivo_atual).resolve():
                messagebox.showerror('Erro', 'Escolha um arquivo diferente do original.'); return
            try:
                exportar(caminho, resultados)
                messagebox.showinfo('ValidaShop', 'Relatorio exportado.')
            except OSError as erro:
                messagebox.showerror('Erro', str(erro))

    ttk.Button(botoes, text='Importar CSV', command=importar).pack(side='left')
    ttk.Button(botoes, text='Revalidar', command=lambda: processar(arquivo_atual) if arquivo_atual else None).pack(side='left', padx=8)
    ttk.Button(botoes, text='Exportar alertas', command=salvar).pack(side='left')
    ttk.Checkbutton(botoes, text='Somente alertas', variable=filtro, command=atualizar).pack(side='right')
    ttk.Label(painel, textvariable=status).pack(anchor='w')
    janela.mainloop()


if __name__ == '__main__':
    main()
