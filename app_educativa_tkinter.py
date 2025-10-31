import tkinter as tk
from tkinter import messagebox, simpledialog, Toplevel
import math
import ast, operator
import random
import os
import json
from datetime import datetime

# --- CONFIGURACIÓN Y UTILIDADES GLOBALES ---
# Se mantiene la lógica de safe_eval para la calculadora
_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

def safe_eval(expr: str):
    # Lógica de safe_eval... (igual que en tu codigo)
    expr = expr.replace("^", "**")
    node = ast.parse(expr, mode='eval')

    def _eval(n):
        if isinstance(n, ast.Expression):
            return _eval(n.body)
        if isinstance(n, ast.Constant):
            if isinstance(n.value, (int, float)):
                return n.value
            raise ValueError("Invalid constant")
        if isinstance(n, ast.UnaryOp):
            op = type(n.op)
            if op in _ALLOWED_OPERATORS:
                return _ALLOWED_OPERATORS[op](_eval(n.operand))
        if isinstance(n, ast.BinOp):
            left = _eval(n.left)
            right = _eval(n.right)
            op = type(n.op)
            if op in _ALLOWED_OPERATORS:
                if op in (ast.Div, ast.FloorDiv) and right == 0:
                    raise ZeroDivisionError("division by zero")
                return _ALLOWED_OPERATORS[op](left, right)
        if isinstance(n, ast.Call):
            func = getattr(n.func, "id", None)
            allowed_funcs = {
                'sqrt': math.sqrt,
                'sin': lambda x: math.sin(math.radians(x)),
                'cos': lambda x: math.cos(math.radians(x)),
                'tan': lambda x: math.tan(math.radians(x)),
                'log': lambda x: math.log10(x),
                'ln': lambda x: math.log(x),
                'abs': abs,
            }
            if func in allowed_funcs and len(n.args) == 1:
                return allowed_funcs[func](_eval(n.args[0]))
            raise ValueError("Function not allowed")
        if isinstance(n, ast.Name):
            if n.id == "pi":
                return math.pi
            if n.id == "e":
                return math.e
            raise ValueError("Names not allowed")
        raise ValueError("Unsupported expression")

    return _eval(node)

# --- Funciones de Persistencia (Se mantienen) ---
HISTORY_CALC = os.path.join(os.path.expanduser("~"), ".calc_app_history.json")
HISTORY_GAME = os.path.join(os.path.expanduser("~"), ".game_div_history.json")

def load_history(file):
    try:
        if os.path.exists(file):
            with open(file, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return []

def save_history(file, hist):
    try:
        with open(file, "w", encoding="utf-8") as f:
            json.dump(hist, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


# -----------------------------------------------
# CLASES DE LA APLICACIÓN (Tkinter)
# -----------------------------------------------

class AppEducativa(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Aplicación Educativa - Tkinter")
        self.geometry("420x680")
        self.resizable(False, False)
        
        # Contenedor principal que se cambia
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.show_menu()

    def show_menu(self):
        # Limpiar el contenedor actual
        for widget in self.container.winfo_children():
            widget.destroy()

        menu_frame = tk.Frame(self.container, padx=20, pady=20)
        menu_frame.pack(expand=True)
        
        tk.Label(menu_frame, text="Aplicación Educativa", font=("Arial", 24, "bold"), fg="#1c2b36").pack(pady=10)
        tk.Label(menu_frame, text="¡Bienvenido! Selecciona una opción:", font=("Arial", 12), fg="#526a7f").pack(pady=5)
        
        tk.Frame(menu_frame, height=20).pack() # Separador
        
        # Botón Calculadora
        tk.Button(menu_frame, text="🧮 Abrir Calculadora", command=self.show_calculadora, 
                  width=30, height=3, bg="#a0c4ff", fg="#1c2b36", font=("Arial", 14, "bold"), relief="raised").pack(pady=15)
        
        # Botón Juego
        tk.Button(menu_frame, text="🎮 Abrir Juego de Divisiones", command=self.show_juego,
                  width=30, height=3, bg="#ffecb3", fg="#b74e00", font=("Arial", 14, "bold"), relief="raised").pack(pady=15)

    def show_calculadora(self):
        Calculadora(self.container, self.show_menu)
        
    def show_juego(self):
        JuegoDivisiones(self.container, self.show_menu)


class Calculadora:
    def __init__(self, master, on_back_callback):
        self.master = master
        self.on_back_callback = on_back_callback
        self.history_list = load_history(HISTORY_CALC)
        
        for widget in self.master.winfo_children():
            widget.destroy()

        calc_frame = tk.Frame(self.master, padx=10, pady=10)
        calc_frame.pack(fill="both", expand=True)

        # Barra de navegación (Botón de regreso)
        nav_bar = tk.Frame(calc_frame)
        nav_bar.pack(fill="x")
        tk.Button(nav_bar, text="← Menú", command=self.on_back_callback, bg="#e0e0e0", fg="black").pack(side="left", padx=5)
        tk.Label(nav_bar, text="Calculadora", font=("Arial", 16, "bold")).pack(side="left", padx=10)
        tk.Frame(nav_bar, height=10).pack()
        
        # Campo de expresión (Entry)
        self.expr_var = tk.StringVar(value="")
        self.expr_field = tk.Entry(calc_frame, textvariable=self.expr_var, justify="right", font=("Arial", 28), bd=0, relief="flat", state="readonly", fg="black")
        self.expr_field.pack(fill="x", pady=(10, 0), padx=5, ipady=10)

        # Campo de resultado (Label)
        self.result_var = tk.StringVar(value="")
        tk.Label(calc_frame, textvariable=self.result_var, anchor="e", font=("Arial", 16), fg="grey").pack(fill="x", pady=(0, 10), padx=5)

        # Frame para botones
        buttons_frame = tk.Frame(calc_frame, padx=5, pady=5)
        buttons_frame.pack()

        # Botones de la calculadora
        buttons = [
            ("C", 1, 0, lambda: self.clear(), "red"), 
            ("⌫", 1, 1, lambda: self.back(), "lightgrey"),
            ("^", 1, 2, lambda: self.btn_insert("^"), "orange"),
            ("/", 1, 3, lambda: self.btn_insert("/"), "orange"),
            
            ("7", 2, 0, lambda: self.btn_insert("7"), "white"), 
            ("8", 2, 1, lambda: self.btn_insert("8"), "white"), 
            ("9", 2, 2, lambda: self.btn_insert("9"), "white"), 
            ("*", 2, 3, lambda: self.btn_insert("*"), "orange"),
            
            ("4", 3, 0, lambda: self.btn_insert("4"), "white"), 
            ("5", 3, 1, lambda: self.btn_insert("5"), "white"), 
            ("6", 3, 2, lambda: self.btn_insert("6"), "white"), 
            ("-", 3, 3, lambda: self.btn_insert("-"), "orange"),
            
            ("1", 4, 0, lambda: self.btn_insert("1"), "white"), 
            ("2", 4, 1, lambda: self.btn_insert("2"), "white"), 
            ("3", 4, 2, lambda: self.btn_insert("3"), "white"), 
            ("+", 4, 3, lambda: self.btn_insert("+"), "orange"),
            
            ("0", 5, 0, lambda: self.btn_insert("0"), "white", 2), # Span 2 columns
            (".", 5, 2, lambda: self.btn_insert("."), "lightgrey"), 
            ("=", 5, 3, lambda: self.calculate(), "lightblue"),
        ]

        for (text, row, col, cmd, bg_color, c_span) in [(t, r, c, cmd, bg, s if len(b) > 5 else 1) for b in buttons for (t, r, c, cmd, bg, *s) in [b]]:
            tk.Button(buttons_frame, text=text, command=cmd, width=5 * c_span, height=2, font=("Arial", 16), 
                      bg=bg_color, fg=("red" if text=="C" else "black")).grid(row=row, column=col, columnspan=c_span, padx=5, pady=5, sticky="nsew")

        # Botones de funciones (Fila extra)
        func_frame = tk.Frame(calc_frame, pady=10)
        func_frame.pack()
        tk.Button(func_frame, text="sqrt(", command=lambda: self.btn_insert("sqrt("), width=10, height=1, bg="#e0e0e0").pack(side="left", padx=5)
        tk.Button(func_frame, text="sin(", command=lambda: self.btn_insert("sin("), width=10, height=1, bg="#e0e0e0").pack(side="left", padx=5)
        tk.Button(func_frame, text="log(", command=lambda: self.btn_insert("log("), width=10, height=1, bg="#e0e0e0").pack(side="left", padx=5)


    def btn_insert(self, txt):
        current_expr = self.expr_var.get()
        if current_expr == "0" and txt.isdigit():
            self.expr_var.set(txt)
        else:
            self.expr_var.set(current_expr + txt)

    def clear(self):
        self.expr_var.set("")
        self.result_var.set("")

    def back(self):
        self.expr_var.set(self.expr_var.get()[:-1])
        
    def calculate(self):
        expr = self.expr_var.get().strip()
        if not expr:
            return

        # Corrección: Cierre automático de paréntesis para funciones como sqrt(), sin(), etc.
        if re.search(r'(sqrt|sin|log|cos|tan|ln|abs)\([^)]*$', expr):
            open_count = expr.count('(')
            close_count = expr.count(')')
            if open_count > close_count:
                expr += ')'
                
        try:
            val = safe_eval(expr)
            if isinstance(val, float) and val.is_integer():
                val = int(val)
            result = str(val)
            self.result_var.set(result)
            
            # Guardar en historial
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            entry = {"ts": ts, "expr": expr, "result": result}
            self.history_list.insert(0, entry)
            if len(self.history_list) > 200:
                self.history_list[:] = self.history_list[:200]
            save_history(HISTORY_CALC, self.history_list)
            
        except ZeroDivisionError:
            self.result_var.set("Error: división por 0")
        except Exception:
            self.result_var.set("Error de expresión")

class JuegoDivisiones:
    def __init__(self, master, on_back_callback):
        self.master = master
        self.on_back_callback = on_back_callback
        self.score = {"correct": 0, "wrong": 0, "total": 0}
        self.current = {"dividend": None, "divisor": None, "answer": None}
        self.game_history = load_history(HISTORY_GAME)

        for widget in self.master.winfo_children():
            widget.destroy()

        game_frame = tk.Frame(self.master, padx=10, pady=10)
        game_frame.pack(fill="both", expand=True)

        # Barra de navegación (Botón de regreso)
        nav_bar = tk.Frame(game_frame)
        nav_bar.pack(fill="x")
        tk.Button(nav_bar, text="← Menú", command=self.on_back_callback, bg="#e0e0e0", fg="black").pack(side="left", padx=5)
        tk.Label(nav_bar, text="Juego de Divisiones", font=("Arial", 16, "bold")).pack(side="left", padx=10)
        tk.Frame(nav_bar, height=10).pack()

        # Etiquetas y campos de juego
        tk.Label(game_frame, text="Problema:", font=("Arial", 14), fg="#526a7f").pack(pady=(10, 0))
        self.question_text = tk.StringVar()
        tk.Label(game_frame, textvariable=self.question_text, font=("Arial", 18, "bold"), fg="#1c2b36").pack(pady=5)

        input_frame = tk.Frame(game_frame)
        input_frame.pack(pady=10)
        
        tk.Label(input_frame, text="Respuesta:").pack(side="left")
        self.input_answer = tk.Entry(input_frame, width=20, font=("Arial", 12))
        self.input_answer.pack(side="left", padx=5)
        
        tk.Button(input_frame, text="Enviar", command=self.submit_answer, 
                  bg="#4fc3f7", fg="white", font=("Arial", 12, "bold"), height=1).pack(side="left", padx=5)

        # Feedback
        self.feedback = tk.StringVar(value="")
        tk.Label(game_frame, textvariable=self.feedback, font=("Arial", 14, "bold")).pack(pady=5)

        # Botones de control
        control_frame = tk.Frame(game_frame, pady=10)
        control_frame.pack()
        tk.Button(control_frame, text="Nuevo Problema", command=self.new_question, 
                  bg="#fff8e1", fg="#b74e00", font=("Arial", 12, "bold")).pack(side="left", padx=10)
        tk.Button(control_frame, text="Mini Calculadora", command=self.open_mini_calc, 
                  bg="#e0e0e0", fg="black", font=("Arial", 12, "bold")).pack(side="left", padx=10)

        # Puntuación
        tk.Frame(game_frame, height=20).pack()
        tk.Label(game_frame, text="Puntuación:", font=("Arial", 12, "bold")).pack()
        self.score_text = tk.StringVar()
        tk.Label(game_frame, textvariable=self.score_text, font=("Arial", 10), fg="#526a7f").pack()

        self.new_question()
        self.update_score_display()

    def update_score_display(self):
        self.score_text.set(f"Aciertos: {self.score['correct']}  Errores: {self.score['wrong']}  Total: {self.score['total']}")

    def new_question(self):
        d = random.randint(2, 12)
        n = random.randint(2, 100)
        self.current["dividend"] = n
        self.current["divisor"] = d
        self.current["answer"] = None
        self.question_text.set(f"¿Cuánto es {n} ÷ {d} ? (Decimales: hasta 6)")
        self.input_answer.delete(0, 'end') # Limpiar entrada
        self.feedback.set("")

    def submit_answer(self):
        try:
            user_val = float(self.input_answer.get().strip())
        except Exception:
            self.feedback.set("Introduce un número válido")
            self.feedback.set("red")
            return
            
        correct = round((self.current["dividend"] / self.current["divisor"]), 6)
        is_correct = abs(user_val - correct) <= 1e-6
        
        if is_correct:
            self.feedback.set("✅ Correcto")
            self.feedback.set("green")
            self.score["correct"] += 1
        else:
            self.feedback.set(f"❌ Incorrecto — respuesta: {correct}")
            self.feedback.set("red")
            self.score["wrong"] += 1
            
        self.score["total"] += 1
        
        # Guardar historial
        entry = {
            "ts": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "question": f"{self.current['dividend']} ÷ {self.current['divisor']}",
            "answer": self.input_answer.get(),
            "correct": is_correct
        }
        self.game_history.insert(0, entry)
        if len(self.game_history) > 300:
            self.game_history[:] = self.game_history[:300]
        save_history(HISTORY_GAME, self.game_history)
        
        self.update_score_display()

    def open_mini_calc(self):
        # Abre una ventana Toplevel (diálogo)
        mini_calc_window = Toplevel(self.master)
        mini_calc_window.title("Mini calculadora (Solo Divisiones)")
        mini_calc_window.geometry("300x200")
        mini_calc_window.transient(self.master) # Hace que aparezca encima
        mini_calc_window.grab_set() # Bloquea la interacción con la ventana principal

        tk.Label(mini_calc_window, text="Calculadora de Divisiones", font=("Arial", 14, "bold")).pack(pady=10)
        
        div_label = tk.Label(mini_calc_window, text="Dividendo:")
        div_label.pack()
        mini_calc_dividend = tk.Entry(mini_calc_window, width=10)
        mini_calc_dividend.pack()

        sor_label = tk.Label(mini_calc_window, text="Divisor:")
        sor_label.pack()
        mini_calc_divisor = tk.Entry(mini_calc_window, width=10)
        mini_calc_divisor.pack()
        
        mini_calc_result_var = tk.StringVar(value="Resultado: ")
        mini_calc_result = tk.Label(mini_calc_window, textvariable=mini_calc_result_var, font=("Arial", 12))
        mini_calc_result.pack(pady=10)

        def do_div():
            try:
                a = float(mini_calc_dividend.get())
                b = float(mini_calc_divisor.get())
                if b == 0:
                    mini_calc_result_var.set("Error: división por 0")
                    mini_calc_result.config(fg="red")
                else:
                    mini_calc_result_var.set(f"Resultado: {a / b}")
                    mini_calc_result.config(fg="black")
            except Exception:
                mini_calc_result_var.set("Entrada inválida")
                mini_calc_result.config(fg="red")

        tk.Button(mini_calc_window, text="Calcular", command=do_div).pack(pady=5)
        tk.Button(mini_calc_window, text="Cerrar", command=mini_calc_window.destroy).pack(pady=5)
        
        mini_calc_window.wait_window() # Espera a que se cierre el diálogo antes de continuar


# -----------------------------------------------
# EJECUCIÓN
# -----------------------------------------------

if __name__ == "__main__":
    import re # Necesario para la clase Calculadora
    app = AppEducativa()
    app.mainloop()