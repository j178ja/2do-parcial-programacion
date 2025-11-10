import csv
import os

# --- Configuración y Constantes ---

NOMBRE_ARCHIVO_CSV = "Libros.csv"
ENCABEZADOS = ["TITULO", "CANTIDAD"]

# El catálogo de libros se almacena en esta lista de diccionarios.
CATALOGO = []

# --- Funciones de Utilidad y Normalización ---

def normalizar_titulo(titulo: str) -> str:
    """Normaliza un título a minúsculas y elimina espacios extra para 
    comparación de unicidad."""
    if not titulo:
        return ""
    # Se eliminan espacios en los extremos y se reemplazan múltiples espacios internos por uno solo, luego a minúsculas.
    return " ".join(titulo.split()).lower()

def buscar_libro(titulo: str, catalogo: list) -> dict or None:
    """  Busca un libro en el catálogo por su título normalizado. Retorna el diccionario del libro o None si no se encuentra. """
    titulo_normalizado = normalizar_titulo(titulo)
    for libro in catalogo:
        if normalizar_titulo(libro["TITULO"]) == titulo_normalizado:
            return libro
    return None

def validar_cantidad(cantidad_str: str, min_val: int = 0) -> int or None:
    """ Valida que una cadena sea un entero y que sea mayor o igual al valor mínimo. Retorna el entero o None si es inválido."""
    if not cantidad_str.isdigit():
        print(f" Error: La cantidad debe ser un número entero.")
        return None
    cantidad = int(cantidad_str)
    if cantidad < min_val:
        print(f" Error: La cantidad debe ser mayor o igual a {min_val}.")
        return None
    return cantidad

# --- Funciones de Persistencia (CSV) ---

def cargar_catalogo(nombre_archivo: str, catalogo: list) -> bool:
    """ Carga el catálogo desde un archivo CSV. Retorna True si la carga fue exitosa (o si el archivo no existe), False en caso de error."""
    catalogo.clear()  # Vacía el catálogo actual antes de cargar
    if not os.path.exists(nombre_archivo):
        print(f"Archivo '{nombre_archivo}' no encontrado. Se iniciará un catálogo vacío.")
        return True
    
    try:
        with open(nombre_archivo, mode='r', newline='', encoding='utf-8') as archivo_csv:
            lector = csv.DictReader(archivo_csv, fieldnames=ENCABEZADOS)
            next(lector)  # Salta la fila de encabezados
            for fila in lector:
                try:
                    # Convierte CANTIDAD a entero y verifica que sea >= 0
                    cantidad = int(fila["CANTIDAD"])
                    if cantidad < 0:
                        raise ValueError("Cantidad negativa")
                    
                    # Normaliza y valida el título
                    titulo = " ".join(fila["TITULO"].split()).strip()
                    if not titulo:
                        raise ValueError("Título vacío")

                    # Asegura que no se carguen duplicados
                    if buscar_libro(titulo, catalogo) is None:
                         catalogo.append({"TITULO": titulo, "CANTIDAD": cantidad})
                    else:
                        print(f" Advertencia: Título duplicado '{titulo}' omitido durante la carga.")

                except (ValueError, KeyError) as e:
                    print(f" Error al procesar fila en CSV: {fila} - {e}")
            
        print(f" Catálogo cargado exitosamente desde '{nombre_archivo}'.")
        return True

    except Exception as e:
        print(f" Error crítico al cargar el catálogo desde CSV: {e}")
        return False

def guardar_catalogo(nombre_archivo: str, catalogo: list) -> bool:
    """ Guarda el catálogo actual en un archivo CSV. Retorna True si el guardado fue exitoso, False en caso de error."""
    try:
        with open(nombre_archivo, mode='w', newline='', encoding='utf-8') as archivo_csv:
            escritor = csv.DictWriter(archivo_csv, fieldnames=ENCABEZADOS)
            escritor.writeheader()
            escritor.writerows(catalogo)
        print(f" Catálogo guardado en '{nombre_archivo}'.")
        return True
    except Exception as e:
        print(f" Error al guardar el catálogo en CSV: {e}")
        return False

# --- Funciones del Menú (CRUD y Operaciones) ---

def agregar_titulo_individual(catalogo: list, titulo: str, cantidad_inicial: int) -> bool:
    """ Añade un nuevo libro al catálogo si no está duplicado. """
    titulo_validado = " ".join(titulo.split()).strip()

    if not titulo_validado:
        print(" Error: El título no puede estar vacío.")
        return False

    if buscar_libro(titulo_validado, catalogo):
        print(f" Error: El título '{titulo_validado}' ya existe en el catálogo.")
        return False

    if cantidad_inicial < 0:
        print(" Error: La cantidad inicial no puede ser negativa.")
        return False
    
    # Alta
    nuevo_libro = {"TITULO": titulo_validado, "CANTIDAD": cantidad_inicial}
    catalogo.append(nuevo_libro)
    print(f" Libro '{titulo_validado}' agregado con éxito. Stock inicial: {cantidad_inicial}")
    return True

def ingresar_titulos_multiples(catalogo: list):
    """ Permite cargar múltiples libros a la vez."""
    print("\n--- 1. Ingresar Títulos (Múltiples) ---")
    try:
        num_libros = input("¿Cuántos libros desea cargar? (Ingrese un número): ")
        num_libros_int = validar_cantidad(num_libros, min_val=1)
        if num_libros_int is None:
            return

        libros_agregados = 0
        for i in range(num_libros_int):
            print(f"\n--- Libro {i + 1} de {num_libros_int} ---")
            titulo = input("Ingrese el TITULO del libro: ").strip()
            cantidad_str = input("Ingrese la CANTIDAD inicial de ejemplares mayor a 0: ").strip()
            
            cantidad = validar_cantidad(cantidad_str, min_val=0)
            if cantidad is None:
                continue
            
            if agregar_titulo_individual(catalogo, titulo, cantidad):
                libros_agregados += 1

        if libros_agregados > 0:
            guardar_catalogo(NOMBRE_ARCHIVO_CSV, catalogo)
        print(f"\nProceso finalizado. {libros_agregados} libros nuevos fueron agregados.")

    except Exception as e:
        print(f" Error durante el ingreso de títulos: {e}")

def ingresar_ejemplares(catalogo: list):
    """Suma una cantidad a un título existente."""
    print("\n--- 2. Ingresar Ejemplares ---")
    titulo = input("Ingrese el TITULO del libro al que desea agregar ejemplares: ").strip()
    libro = buscar_libro(titulo, catalogo)

    if not libro:
        print(f" Error: El título '{titulo}' no se encontró en el catálogo.")
        return

    cantidad_str = input(f"Ingrese la cantidad de ejemplares a SUMAR a '{libro['TITULO']}': ").strip()
    cantidad_a_sumar = validar_cantidad(cantidad_str, min_val=1)

    if cantidad_a_sumar is None:
        return

    libro["CANTIDAD"] += cantidad_a_sumar
    guardar_catalogo(NOMBRE_ARCHIVO_CSV, catalogo)
    print(f" '{libro['TITULO']}' actualizado. Nuevo stock: {libro['CANTIDAD']}")

def mostrar_catalogo(catalogo: list):
    """ Lista todos los libros con su stock actual. """
    print("\n--- 3. Catálogo Completo ---")
    if not catalogo:
        print(" El catálogo está vacío.")
        return
    
    # Calcula el ancho máximo del título para formato
    max_titulo_len = max(len(libro["TITULO"]) for libro in catalogo) if catalogo else 0
    ancho_titulo = max(max_titulo_len, len("TITULO"))
    ancho_cant = len("CANTIDAD")
    
    separador = "-" * (ancho_titulo + ancho_cant + 7)
    
    print(separador)
    print(f"| {'TITULO'.ljust(ancho_titulo)} | {'STOCK'.ljust(ancho_cant)} |")
    print(separador)
    
    for libro in sorted(catalogo, key=lambda x: x['TITULO']):
        stock_disp = str(libro["CANTIDAD"]).center(ancho_cant)
        print(f"| {libro['TITULO'].ljust(ancho_titulo)} | {stock_disp} |")

    print(separador)
    print(f"Total de títulos: {len(catalogo)}")

def consultar_disponibilidad(catalogo: list):
    """ Busca un TITULO y muestra cuántos ejemplares hay disponibles. """
    print("\n--- 4. Consultar Disponibilidad ---")
    titulo = input("Ingrese el TITULO del libro a consultar: ").strip()
    libro = buscar_libro(titulo, catalogo)

    if not libro:
        print(f" Error: El título '{titulo}' no se encontró en el catálogo.")
        return
    
    print(f"\n Disponibilidad de '{libro['TITULO']}':")
    print(f"   Stock actual: **{libro['CANTIDAD']}** ejemplares disponibles.")

def listar_agotados(catalogo: list):
    """ Muestra solo los títulos con CANTIDAD == 0. """
    print("\n--- 5. Títulos Agotados ---")
    agotados = [libro for libro in catalogo if libro["CANTIDAD"] == 0]

    if not agotados:
        print(" No hay títulos agotados en el catálogo.")
        return
    
    print(f"Total de títulos agotados: {len(agotados)}")
    for libro in sorted(agotados, key=lambda x: x['TITULO']):
        print(f"- {libro['TITULO']}")

def agregar_titulo_menu(catalogo: list):
    """ Alta de un libro individual. Wrapper para la opción 6 del menú. """
    print("\n--- 6. Agregar Título (Individual) ---")
    titulo = input("Ingrese el TITULO del nuevo libro: ").strip()
    cantidad_str = input("Ingrese la CANTIDAD inicial de ejemplares mayor a 0: ").strip()
    
    cantidad = validar_cantidad(cantidad_str, min_val=0)
    if cantidad is None:
        return

    if agregar_titulo_individual(catalogo, titulo, cantidad):
        guardar_catalogo(NOMBRE_ARCHIVO_CSV, catalogo)

def actualizar_ejemplares(catalogo: list):
    """ Gestión de Préstamo (restar 1) o Devolución (sumar 1). """
    print("\n--- 7. Actualizar Ejemplares (Préstamo/Devolución) ---")
    
    op_act = input("¿Es (P)réstamo o (D)evolución? (P/D): ").strip().upper()
    if op_act not in ('P', 'D'):
        print(" Error: Opción no válida. Debe ser 'P' o 'D'.")
        return

    titulo = input("Ingrese el TITULO del libro: ").strip()
    libro = buscar_libro(titulo, catalogo)

    if not libro:
        print(f" Error: El título '{titulo}' no se encontró en el catálogo.")
        return
    
    titulo_limpio = libro['TITULO']

    if op_act == 'P':
        # Préstamo
        if libro["CANTIDAD"] > 0:
            libro["CANTIDAD"] -= 1
            guardar_catalogo(NOMBRE_ARCHIVO_CSV, catalogo)
            print(f" Préstamo de '{titulo_limpio}' registrado. Stock actual: {libro['CANTIDAD']}")
        else:
            print(f" Error: No se puede prestar '{titulo_limpio}'. Stock agotado (0 ejemplares).")
            
    elif op_act == 'D':
        # Devolución
        libro["CANTIDAD"] += 1
        guardar_catalogo(NOMBRE_ARCHIVO_CSV, catalogo)
        print(f" Devolución de '{titulo_limpio}' registrada. Stock actual: {libro['CANTIDAD']}")

# --- Función Principal y Menú ---

def mostrar_menu():
    """Muestra el menú de opciones."""
    print("\n" + "="*40)
    print(" GESTIÓN DE CATÁLOGO DE BIBLIOTECA")
    print("="*40)
    print("1. Ingresar títulos (múltiples)")
    print("2. Ingresar ejemplares (sumar stock a un título)")
    print("3. Mostrar catálogo completo")
    print("4. Consultar disponibilidad por título")
    print("5. Listar títulos agotados (Stock = 0)")
    print("6. Agregar título (individual)")
    print("7. Actualizar ejemplares (Préstamo/Devolución)")
    print("8. Salir")
    print("-" * 40)

def main():
    """Función principal de la aplicación."""
    # 1. Cargar el catálogo al iniciar
    if not cargar_catalogo(NOMBRE_ARCHIVO_CSV, CATALOGO):
        print("La aplicación no puede continuar sin cargar o inicializar el catálogo. ")
        return

    # 2. Bucle principal del menú
    while True:
        mostrar_menu()
        opcion = input("Ingrese su opción (1-8): ").strip()

        # Uso de match/case 
        match opcion:
            case '1':
                ingresar_titulos_multiples(CATALOGO)
            case '2':
                ingresar_ejemplares(CATALOGO)
            case '3':
                mostrar_catalogo(CATALOGO)
            case '4':
                consultar_disponibilidad(CATALOGO)
            case '5':
                listar_agotados(CATALOGO)
            case '6':
                agregar_titulo_menu(CATALOGO)
            case '7':
                actualizar_ejemplares(CATALOGO)
            case '8':
                print("\n¡Gracias por usar el sistema de gestión de biblioteca! Guardando cambios finales y saliendo...")
                guardar_catalogo(NOMBRE_ARCHIVO_CSV, CATALOGO)
                break
            case _:
                print(" Opción inválida. Por favor, ingrese un número del 1 al 8.")

# --- Ejecución ---

if __name__ == "__main__":
    main()
