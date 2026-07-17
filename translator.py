from lark import Transformer

class YaxCodeToJSTranslator(Transformer):
    def __init__(self):
        super().__init__()
        # Usamos un contador para que si hay bucles "repetir" anidados,
        # cada uno use una variable de control diferente en JavaScript (ej. _i0, _i1, _i2)
        self._loop_counter = 0

    # 1.El punto inicial del programa
    def start(self, children):
        return children[0]

    # 2.Un bloque es una lista de instrucciones traducidas, las unimos con saltos de línea
    def bloque(self, children):
        return "\n".join(children)

    # 3.Declaración de variables: "crear x = 5;" -> "let x = 5;"
    def declaracion(self, children):
        var_name = children[0].value
        expr = children[1]
        return f"let {var_name} = {expr};"

    # 4.Asignación de variables: "x = 10;" -> "x = 10;"
    def asignacion(self, children):
        var_name = children[0].value
        expr = children[1]
        return f"{var_name} = {expr};"

    # 5.Impresión en pantalla: "mostrar(x);" -> "console.log(x);"
    def impresion(self, children):
        expr = children[0]
        return f"console.log({expr});"

    # 6.Condicionales: "si" / "sino" -> "if" / "else"
    def condicional(self, children):
        expr = children[0]
        bloque_si = children[1]
        # Identamos el bloque interno para que el código JS resultante sea legible y estético
        bloque_si_indented = "\n".join("    " + line for line in bloque_si.split("\n"))
        js = f"if ({expr}) {{\n{bloque_si_indented}\n}}"
        
        # Si existe la parte del "sino"
        if len(children) > 2:
            bloque_sino = children[2]
            bloque_sino_indented = "\n".join("    " + line for line in bloque_sino.split("\n"))
            js += f" else {{\n{bloque_sino_indented}\n}}"
        return js

    # 7.Bucles: "repetir (N) { ... }" -> Un bucle "for" de JavaScript
    def bucle(self, children):
        limit = children[0]
        bloque = children[1]
        # Generamos una variable temporal única para el bucle
        loop_var = f"_i{self._loop_counter}"
        self._loop_counter += 1
        
        bloque_indented = "\n".join("    " + line for line in bloque.split("\n"))
        return f"for (let {loop_var} = 0; {loop_var} < {limit}; {loop_var}++) {{\n{bloque_indented}\n}}"

    # 8.Operadores relacionales (Traducimos == a === y != a !== que son estándar y seguros en JS)
    def expresion_relacional(self, children):
        res = []
        for child in children:
            if hasattr(child, 'value'):
                val = child.value
                if val == "==":
                    res.append("===")
                elif val == "!=":
                    res.append("!==")
                else:
                    res.append(val)
            else:
                res.append(str(child))
        return " ".join(res)

    # 9.Operaciones matemáticas (Suma y resta)
    def suma(self, children):
        res = []
        for child in children:
            if hasattr(child, 'value'):
                res.append(child.value)
            else:
                res.append(str(child))
        return " ".join(res)

    # 10.Operaciones matemáticas (Multiplicación y división)
    def producto(self, children):
        res = []
        for child in children:
            if hasattr(child, 'value'):
                res.append(child.value)
            else:
                res.append(str(child))
        return " ".join(res)

    # Métodos para obtener el valor crudo de las hojas del AST
    def token_var(self, children):
        return children[0].value

    def token_num(self, children):
        return children[0].value

    def token_str(self, children):
        return children[0].value