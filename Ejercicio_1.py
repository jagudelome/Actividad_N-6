import os
import tkinter as tk
from tkinter import ttk, messagebox

NOMBRE_ARCHIVO = "friendsContact.txt"
SEPARADOR = "!"

class Contacto:
    def __init__(self, nom, numero):
        self.nom = nom
        self.numero = numero

    def a_linea(self):
        return f"{self.nom}{SEPARADOR}{self.numero}"

    @staticmethod
    def desde_linea(linea):
        nom, numero = linea.rstrip("\n").split(SEPARADOR, 1)
        return Contacto(nom, numero)


class ArchivoContactos:
    def __init__(self, ruta=None):
        carpeta = os.path.dirname(os.path.abspath(__file__))
        self.ruta = ruta or os.path.join(carpeta, NOMBRE_ARCHIVO)

    def cargar(self):
        if not os.path.exists(self.ruta):
            return []
        contactos = []
        with open(self.ruta, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                if SEPARADOR in linea:
                    contactos.append(Contacto.desde_linea(linea))
        return contactos

    def agregar(self, contacto):
        with open(self.ruta, "a", encoding="utf-8") as archivo:
            archivo.write(contacto.a_linea() + "\n")

    def guardar_todos(self, contactos):
        with open(self.ruta, "w", encoding="utf-8") as archivo:
            for contacto in contactos:
                archivo.write(contacto.a_linea() + "\n")

class Agenda:
    def __init__(self, archivo):
        self.archivo = archivo

    def buscar(self, nom):
        for contacto in self.archivo.cargar():
            if contacto.nom.lower() == nom.lower():
                return contacto
        return None

    def crear(self, nom, numero):
        if self.buscar(nom) is not None:
            raise ValueError("Ya existe un contacto con ese nombre")
        self.archivo.agregar(Contacto(nom, numero))

    def leer(self, nom):
        contacto = self.buscar(nom)
        if contacto is None:
            raise ValueError("El contacto no existe")
        return contacto

    def actualizar(self, nom, numero):
        contactos = self.archivo.cargar()
        for contacto in contactos:
            if contacto.nom.lower() == nom.lower():
                contacto.numero = numero
                self.archivo.guardar_todos(contactos)
                return
        raise ValueError("El contacto no existe")

    def eliminar(self, nom):
        contactos = self.archivo.cargar()
        restantes = [contacto for contacto in contactos if contacto.nom.lower() != nom.lower()]
        if len(restantes) == len(contactos):
            raise ValueError("El contacto no existe")
        self.archivo.guardar_todos(restantes)

    def listar(self):
        return self.archivo.cargar()


class VentanaAgenda(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Agenda de contactos")
        self.resizable(False, False)
        self.agenda = Agenda(ArchivoContactos())
        self.var_nom = tk.StringVar()
        self.var_numero = tk.StringVar()
        self.crear_widgets()
        self.refrescar_tabla()

    def crear_widgets(self):
        marco_datos = ttk.LabelFrame(self, text="Datos del contacto", padding=15)
        marco_datos.pack(fill="x", padx=15, pady=(15, 8))
        ttk.Label(marco_datos, text="Nombre").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(marco_datos, textvariable=self.var_nom, width=28).grid(row=0, column=1, padx=(15, 0))
        ttk.Label(marco_datos, text="Número").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(marco_datos, textvariable=self.var_numero, width=28).grid(row=1, column=1, padx=(15, 0))
        marco_botones = ttk.Frame(self)
        marco_botones.pack(pady=8)
        botones = (
            ("Create", self.crear_contacto),
            ("Read", self.leer_contacto),
            ("Update", self.actualizar_contacto),
            ("Delete", self.eliminar_contacto),
        )
        for texto, comando in botones:
            ttk.Button(marco_botones, text=texto, command=comando).pack(side="left", padx=5)
        marco_tabla = ttk.LabelFrame(self, text="Contactos guardados", padding=10)
        marco_tabla.pack(fill="both", padx=15, pady=(8, 15))
        columnas = ("Nombre", "Número")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings", height=8)
        for columna in columnas:
            self.tabla.heading(columna, text=columna)
            self.tabla.column(columna, width=160, anchor="center")
        self.tabla.pack()
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar_fila)

    def leer_campos(self, requiere_numero):
        nom = self.var_nom.get().strip()
        numero = self.var_numero.get().strip()
        if not nom:
            raise ValueError("Ingrese el nombre del contacto")
        if SEPARADOR in nom:
            raise ValueError(f"El nombre no puede contener el símbolo {SEPARADOR}")
        if requiere_numero:
            if not numero:
                raise ValueError("Ingrese el número del contacto")
            if not numero.lstrip("+").isdigit():
                raise ValueError("El número solo puede contener dígitos")
        return nom, numero

    def refrescar_tabla(self):
        self.tabla.delete(*self.tabla.get_children())
        for contacto in self.agenda.listar():
            self.tabla.insert("", tk.END, values=(contacto.nom, contacto.numero))

    def limpiar_campos(self):
        self.var_nom.set("")
        self.var_numero.set("")

    def seleccionar_fila(self, evento):
        seleccion = self.tabla.selection()
        if seleccion:
            nom, numero = self.tabla.item(seleccion[0], "values")
            self.var_nom.set(nom)
            self.var_numero.set(numero)

    def crear_contacto(self):
        try:
            nom, numero = self.leer_campos(True)
            self.agenda.crear(nom, numero)
        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Listo", "Contacto creado")
        self.limpiar_campos()
        self.refrescar_tabla()

    def leer_contacto(self):
        try:
            nom, _ = self.leer_campos(False)
            contacto = self.agenda.leer(nom)
        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))
            return
        self.var_nom.set(contacto.nom)
        self.var_numero.set(contacto.numero)
        messagebox.showinfo("Contacto encontrado", f"{contacto.nom}: {contacto.numero}")

    def actualizar_contacto(self):
        try:
            nom, numero = self.leer_campos(True)
            self.agenda.actualizar(nom, numero)
        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Listo", "Contacto actualizado")
        self.limpiar_campos()
        self.refrescar_tabla()

    def eliminar_contacto(self):
        try:
            nom, _ = self.leer_campos(False)
            self.agenda.leer(nom)
        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))
            return
        if not messagebox.askyesno("Confirmar", f"¿Eliminar el contacto {nom}?"):
            return
        try:
            self.agenda.eliminar(nom)
        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Listo", "Contacto eliminado")
        self.limpiar_campos()
        self.refrescar_tabla()

if __name__ == "__main__":
    VentanaAgenda().mainloop()