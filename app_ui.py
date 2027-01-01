import tkinter as tk
from caixa_service import calcular_troco_venda, separar_troco

def formatar_brl(valor):
    return f"R$ {valor:,.2f}".translate(str.maketrans(",.",".,"))


class CalculadoraTrocoApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Calculadora de troco")
        self.geometry("400x650")
        self._construir_ui()
        self._bind_eventos()
        self.campo_preco.focus_set()   

    def _construir_ui(self) -> None:
        self.label_preco = tk.Label(self, text="Preço do produto:")
        self.label_preco.pack(pady=(20, 2))

        self.var_preco = tk.StringVar()
        self.var_preco.trace_add("write", self._apagar_resultado)
        self.campo_preco = tk.Entry(self, textvariable=self.var_preco)
        self.campo_preco.pack(pady=(0, 15))

        self.label_valor = tk.Label(self, text="Valor recebido:")
        self.label_valor.pack(pady=(10, 2))

        self.var_valor = tk.StringVar()
        self.var_valor.trace_add("write", self._apagar_resultado)
        self.campo_valor = tk.Entry(self, textvariable=self.var_valor)
        self.campo_valor.pack(pady=(0, 20))

        self.botao_calcular = tk.Button(
            self, text="Calcular troco", command=self._ao_calcular
        )
        self.botao_calcular.pack(pady=20)

        self.total= tk.Label(self, text= "", font=("Segoe UI", 22, "bold"))
        self.total.pack(pady=(10, 5))

        self.resultado = tk.Label(self, text="", font=("Segoe UI", 12))
        self.resultado.pack(pady=5)


    def _bind_eventos(self) -> None:
        for tecla in ("<Return>", "<KP_Enter>"):
            self.campo_preco.bind(tecla, self._ir_para_valor)
            self.campo_valor.bind(tecla, self._ao_calcular)
        self.bind("<Escape>", self._limpar)

    def _ir_para_valor(self, _event=None) -> None:
        self.campo_valor.focus_set()

    def _limpar(self, _event=None) -> None:
        self.campo_preco.delete(0, tk.END)
        self.campo_valor.delete(0, tk.END)
        self._apagar_resultado()
        self.campo_preco.focus_set()

    def _apagar_resultado(self, *_args) -> None:
        self.total.configure(text="")
        self.resultado.configure(text="")

    def _ao_calcular(self, _event=None) -> None:
         res = calcular_troco_venda(self.campo_preco.get(), self.campo_valor.get())
         cor = "#C62828"
         detalhes = ""
         if res.status == "insuficiente":
             total = f"Faltam {formatar_brl(res.faltante)}"
         
         elif res.status == "erro":
             total = "Valor inválido"
             detalhes = res.mensagem
         else:
             total = f"Troco: {formatar_brl(res.troco)}"
             cor = "#0B6E23"
             detalhes = "\n".join(
             f"{quantidade}x {formatar_brl(valor)}"
             for quantidade, valor in separar_troco(res.troco))

         self.total.configure(text= total, fg=cor)
         self.resultado.configure(text=detalhes, fg=cor)


if __name__ == "__main__":
    CalculadoraTrocoApp().mainloop()