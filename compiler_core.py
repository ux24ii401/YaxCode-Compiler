from lark import Lark, Transformer, v_args
from lark.exceptions import UnexpectedInput, LexError


# 1.DEFINICIÓN DE LA GRAMÁTICA (Lark EBNF)
# Aquí definimos las reglas sintácticas y léxicas de "YaxCode"
grammar = """
    ?start: bloque
    
    bloque: instruccion*
    
    ?instruccion: declaracion
               | asignacion
               | condicional
               | bucle
               | impresion
    
    declaracion: "crear" IDENTIFICADOR "=" expresion ";"
    asignacion: IDENTIFICADOR "=" expresion ";"
    impresion: "mostrar" "(" expresion ")" ";"
    
    condicional: "si" "(" expresion ")" "{" bloque "}" ["sino" "{" bloque "}"]
    bucle: "repetir" "(" expresion ")" "{" bloque "}"
    
    ?expresion: expresion_relacional
    
    ?expresion_relacional: suma ( OPERADOR_RELACIONAL suma )*
    ?suma: producto ( ("+" | "-") producto )*
    ?producto: atomo ( ("*" | "/") atomo )*
    
    ?atomo: VARIABLE -> token_var
          | NUMBER   -> token_num
          | STRING   -> token_str
          | "(" expresion ")"
    
    # Reglas Léxicas (Tokens)
    IDENTIFICADOR: /[a-zA-Z_][a-zA-Z0-9_]*/
    VARIABLE: IDENTIFICADOR
    OPERADOR_RELACIONAL: "==" | "!=" | "<" | ">" | "<=" | ">="
    
    # Importaciones de terminales comunes de Lark
    %import common.NUMBER
    %import common.ESCAPED_STRING -> STRING
    %import common.WS
    %ignore WS
"""


# 2.LISTA DE PALABRAS OCULTAS / PROHIBIDAS

PALABRAS_PROHIBIDAS = {"sistema", "root", "hack", "undefined", "prohibido"}


# 3.VALIDADOR LÉXICO PERSONALIZADO

def validar_lexico_y_palabras_ocultas(codigo):
    """
    Instancia un lexer temporal para revisar tokens y bloquear 
    el uso de palabras prohibidas como identificadores.
    """
    parser_lex = Lark(grammar, parser='lalr')
    try:
        tokens = list(parser_lex.lex(codigo))
        for token in tokens:
            if token.type == 'IDENTIFICADOR' and token.value in PALABRAS_PROHIBIDAS:
                raise ValueError(
                    f"Error Léxico: El uso de la palabra reservada/oculta '{token.value}' "
                    f"está estrictamente prohibido (Línea {token.line}, Columna {token.column})."
                )
        return True, "Análisis Léxico Exitoso."
    except LexError as le:
        return False, f"Error Léxico: Carácter no reconocido en el código.\n{le}"
    except ValueError as ve:
        return False, str(ve)


# 4.PARSER Y GENERADOR DE AST

# Inicializamos el parser oficial con el algoritmo LALR(1)
parser = Lark(grammar, parser='lalr', debug=True)

def analizar_codigo(codigo):
    # Paso 1: Validar Léxico y Palabras Prohibidas
    lex_valido, msg_lex = validar_lexico_y_palabras_ocultas(codigo)
    if not lex_valido:
        return {"success": False, "stage": "Lexer", "error": msg_lex, "ast": None}
    
    # Paso 2: Validar Sintaxis y construir el AST
    try:
        ast_tree = parser.parse(codigo)
        # Retornamos el árbol estructurado
        return {
            "success": True, 
            "stage": "Parser", 
            "error": None, 
            "ast": ast_tree,
            "ast_string": ast_tree.pretty() # Representación en texto indentado del árbol
        }
    except UnexpectedInput as ui:
        # Lark nos da la línea, columna y el contexto exacto del error sintáctico
        error_msg = (
            f"Error Sintáctico: Entrada inesperada en la línea {ui.line}, columna {ui.column}.\n"
            f"Contexto cercano:\n{ui.get_context(codigo)}"
        )
        return {"success": False, "stage": "Parser", "error": error_msg, "ast": None}


# 5.PRUEBAS DE EJECUCIÓN

if __name__ == "__main__":
    # Caso 1: Código Válido
    codigo_correcto = """
    crear limite = 10;
    crear contador = 1;
    
    repetir (limite) {
        si (contador == 5) {
            mostrar("Mitad alcanzada");
        }
        contador = contador + 1;
    }
    """
    
    # Caso 2: Código con palabra oculta/prohibida
    codigo_palabra_prohibida = """
    crear root = 99;
    """
    
    # Caso 3: Código con error de sintaxis (falta un punto y coma)
    codigo_error_sintaxis = """
    crear x = 5
    mostrar(x);
    """

    print("--- Probando Código Correcto ---")
    resultado = analizar_codigo(codigo_correcto)
    if resultado["success"]:
        print("¡Código perfectamente estructurado!")
        print("\n--- Árbol de Sintaxis Abstracta (AST) generado ---")
        print(resultado["ast_string"])
    
    print("\n--- Probando Palabra Oculta Prohibida ---")
    res_prohibido = analizar_codigo(codigo_palabra_prohibida)
    print(res_prohibido["error"])

    print("\n--- Probando Error de Sintaxis ---")
    res_sintaxis = analizar_codigo(codigo_error_sintaxis)
    print(res_sintaxis["error"])