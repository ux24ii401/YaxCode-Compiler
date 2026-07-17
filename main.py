import os
import subprocess
import customtkinter as ctk
from compiler_core import analizar_codigo
from translator import YaxCodeToJSTranslator

# Configuración del estilo de la interfaz
ctk.set_appearance_mode("dark")  # Modos: "System", "Dark", "Light"
ctk.set_default_color_theme("blue")  # Temas: "blue", "green", "dark-blue"

class YaxIDE(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuración de la ventana principal
        self.title("YaxCode IDE - Entorno de Desarrollo y Compilación")
        self.geometry("1100x700")

        # --- DISTRIBUCIÓN DE LA PANTALLA ---
        self.grid_columnconfigure(0, weight=1)  # Editor de código (Izquierda)
        self.grid_columnconfigure(1, weight=1)  # Visualizador del AST y Consola (Derecha)
        self.grid_rowconfigure(1, weight=1)

        # 1. BARRA DE HERRAMIENTAS (Superior)
        self.toolbar = ctk.CTkFrame(self, height=50)
        self.toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=5)
        
        self.titulo_label = ctk.CTkLabel(
            self.toolbar, 
            text="✨ YAXCODE COMPILER IDE ✨", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.titulo_label.pack(side="left", padx=15)

        self.btn_compilar = ctk.CTkButton(
            self.toolbar, 
            text="🔨 Compilar a JavaScript", 
            command=self.compilar_codigo,
            fg_color="#1f538d",
            hover_color="#14375e"
        )
        self.btn_compilar.pack(side="right", padx=10, pady=5)

        self.btn_ejecutar = ctk.CTkButton(
            self.toolbar, 
            text="▶️ Compilar y Ejecutar con Node.js", 
            command=self.ejecutar_codigo,
            fg_color="#2ba14b",
            hover_color="#1e7034"
        )
        self.btn_ejecutar.pack(side="right", padx=10, pady=5)

        # 2. PANEL IZQUIERDO: Editor de Código YaxCode
        self.frame_editor = ctk.CTkFrame(self)
        self.frame_editor.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        self.lbl_editor = ctk.CTkLabel(self.frame_editor, text="📝 Editor de Código (YaxCode)", font=ctk.CTkFont(size=12, weight="bold"))
        self.lbl_editor.pack(anchor="w", padx=10, pady=5)

        # Caja de texto grande para el código
        self.txt_editor = ctk.CTkTextbox(self.frame_editor, font=("Consolas", 14), wrap="none")
        self.txt_editor.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Insertar un código de ejemplo por defecto al abrir
        codigo_ejemplo = (
            "crear limite = 5;\n"
            "crear contador = 1;\n\n"
            "repetir (limite) {\n"
            "    si (contador == 3) {\n"
            "        mostrar(\"¡Llegamos al tres!\");\n"
            "    } sino {\n"
            "        mostrar(contador);\n"
            "    }\n"
            "    contador = contador + 1;\n"
            "}"
        )
        self.txt_editor.insert("0.0", codigo_ejemplo)

        # 3. PANEL DERECHO: AST y Salida del Compilador
        self.frame_derecho = ctk.CTkFrame(self)
        self.frame_derecho.grid(row=1, column=1, sticky="nsew", padx=10, pady=5)
        self.frame_derecho.grid_rowconfigure(1, weight=1)
        self.frame_derecho.grid_rowconfigure(3, weight=1)
        self.frame_derecho.grid_columnconfigure(0, weight=1)

        # 3.1 Visualizador del AST (Arriba a la derecha)
        self.lbl_ast = ctk.CTkLabel(self.frame_derecho, text="🌳 Árbol Sintáctico (AST Tree)", font=ctk.CTkFont(size=12, weight="bold"))
        # Corregido: Se cambió anchor="w" por sticky="w" para evitar el error de Tkinter
        self.lbl_ast.grid(row=0, column=0, sticky="w", padx=10, pady=5)

        self.txt_ast = ctk.CTkTextbox(self.frame_derecho, font=("Consolas", 12), text_color="#a9b1d6")
        self.txt_ast.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        self.txt_ast.configure(state="disabled")

        # 3.2 Consola de Errores / Resultados (Abajo a la derecha)
        self.lbl_consola = ctk.CTkLabel(self.frame_derecho, text="💻 Consola de Salida / Compilador", font=ctk.CTkFont(size=12, weight="bold"))
        # Corregido: Se cambió anchor="w" por sticky="w" para evitar el error de Tkinter
        self.lbl_consola.grid(row=2, column=0, sticky="w", padx=10, pady=5)

        self.txt_consola = ctk.CTkTextbox(self.frame_derecho, font=("Consolas", 12), text_color="#10b981")
        self.txt_consola.grid(row=3, column=0, sticky="nsew", padx=10, pady=5)
        self.txt_consola.configure(state="disabled")

    # --- LÓGICA DE COMPILACIÓN ---
    def compilar_codigo(self):
        codigo = self.txt_editor.get("0.0", "end").strip()
        
        self.actualizar_texto(self.txt_ast, "")
        self.actualizar_texto(self.txt_consola, "")

        if not codigo:
            self.mostrar_en_consola("Error: El editor está vacío.", "red")
            return None

        resultado = analizar_codigo(codigo)

        if not resultado["success"]:
            self.mostrar_en_consola(resultado["error"], "#ef4444")
            self.actualizar_texto(self.txt_ast, "No se pudo generar el AST por errores en el código.")
            return None

        self.actualizar_texto(self.txt_ast, resultado["ast_string"])

        try:
            ast_tree = resultado["ast"]
            traductor = YaxCodeToJSTranslator()
            codigo_js = traductor.transform(ast_tree)

            with open("salida.js", "w", encoding="utf-8") as f:
                f.write(codigo_js)

            self.mostrar_en_consola(
                f"✅ ¡Compilación exitosa!\n\n"
                f"El AST se ha construido correctamente.\n"
                f"Código traducido guardado en: {os.path.abspath('salida.js')}\n\n"
                f"--- CÓDIGO JS RESULTANTE ---\n{codigo_js}",
                "#10b981"
            )
            return True
        except Exception as e:
            self.mostrar_en_consola(f"Error durante la traducción: {str(e)}", "#ef4444")
            return None

    # --- LÓGICA DE EJECUCIÓN CON NODE.JS ---
    def ejecutar_codigo(self):
        exito_compilacion = self.compilar_codigo()
        
        if not exito_compilacion:
            return

        try:
            proceso = subprocess.run(
                ["node", "salida.js"], 
                capture_output=True, 
                text=True, 
                shell=True
            )
            
            salida_consola = ""
            if proceso.stdout:
                salida_consola += f"--- SALIDA DE EJECUCIÓN (Node.js) ---\n{proceso.stdout}\n"
            if proceso.stderr:
                salida_consola += f"--- ERRORES DE EJECUCIÓN ---\n{proceso.stderr}\n"

            if not proceso.stdout and not proceso.stderr:
                salida_consola += "El script se ejecutó correctamente pero no imprimió nada en consola."

            self.mostrar_en_consola(salida_consola, "#38bdf8", append=True)

        except FileNotFoundError:
            self.mostrar_en_consola(
                "\n❌ Error al ejecutar: No se encontró 'node' instalado en el sistema.\n"
                "Para poder ejecutar la traducción, necesitas tener instalado Node.js en tu computadora.",
                "#f59e0b",
                append=True
            )
        except Exception as e:
            self.mostrar_en_consola(f"\n❌ Error de sistema al ejecutar: {str(e)}", "#ef4444", append=True)

    # --- MÉTODOS AUXILIARES DE INTERFAZ ---
    def actualizar_texto(self, widget, texto):
        widget.configure(state="normal")
        widget.delete("0.0", "end")
        widget.insert("0.0", texto)
        widget.configure(state="disabled")

    def mostrar_en_consola(self, texto, color="#10b981", append=False):
        self.txt_consola.configure(state="normal")
        if not append:
            self.txt_consola.delete("0.0", "end")
        
        self.txt_consola.configure(text_color=color)
        self.txt_consola.insert("end", texto + "\n")
        self.txt_consola.configure(state="disabled")

if __name__ == "__main__":
    app = YaxIDE()
    app.mainloop()