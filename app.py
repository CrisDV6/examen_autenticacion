import mysql.connector
from mysql.connector import Error
from pymongo import MongoClient
import bcrypt
import getpass
import os
from dotenv import load_dotenv
from datetime import datetime


class SistemaAutenticacion:
    def __init__(self):
        load_dotenv()

        # ---------------------- CONEXIÓN MYSQL ----------------------
        try:
            self.mysql = mysql.connector.connect(
                host=os.getenv("MYSQL_HOST"),
                port=int(os.getenv("MYSQL_PORT", 3306)),
                user=os.getenv("MYSQL_USER"),
                password=os.getenv("MYSQL_PASSWORD"),
                database=os.getenv("MYSQL_DB"),
            )
            self.cursor = self.mysql.cursor(dictionary=True)
            print("✅ Conectado a MySQL")
        except Error as e:
            print("❌ Error conectando a MySQL:", e)
            self.mysql = None
            self.cursor = None

        # ---------------------- CONEXIÓN MONGODB ----------------------
        try:
            self.mongo_client = MongoClient(os.getenv("MONGO_URI"))
            self.mongo_db = self.mongo_client[os.getenv("MONGO_DB")]
            self.col_usuarios = self.mongo_db["usuarios"]
            self.col_logs = self.mongo_db["logs"]
            print("✅ Conectado a MongoDB")
        except Exception as e:
            print("❌ Error conectando a MongoDB:", e)
            self.mongo_client = None
            self.mongo_db = None
            self.col_usuarios = None
            self.col_logs = None

        # Usuario en sesión
        self.usuario_actual = None

    # ---------------------- HASH Y VALIDACIÓN ----------------------
    def hash_password(self, password: str) -> str:
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        return hashed.decode("utf-8")

    def verificar_password(self, password: str, password_hash: str) -> bool:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))

    # ---------------------- LOGS ----------------------
    def registrar_log(self, username: str, accion: str, ip: str = "0.0.0.0"):
        if self.col_logs is None:
            return

        doc = {
            "username": username,
            "accion": accion,
            "fecha": datetime.utcnow(),
            "ip": ip,
        }
        self.col_logs.insert_one(doc)

    # ---------------------- REGISTRO ----------------------
    def registrar_usuario(self):
        if not self.cursor:
            print("No hay conexión a MySQL.")
            return

        print("\n--- Registro de nuevo usuario ---")
        username = input("Username: ").strip()
        email = input("Email: ").strip()
        password = getpass.getpass("Contraseña: ")
        password2 = getpass.getpass("Confirmar contraseña: ")

        if password != password2:
            print("❌ Las contraseñas no coinciden.")
            return

        tipo_usuario = input("Tipo de usuario (admin/usuario) [usuario]: ").strip().lower() or "usuario"
        if tipo_usuario not in ("admin", "usuario"):
            tipo_usuario = "usuario"

        password_hash = self.hash_password(password)

        try:
            sql = """
                INSERT INTO usuarios (username, email, password_hash, tipo_usuario)
                VALUES (%s, %s, %s, %s)
            """
            self.cursor.execute(sql, (username, email, password_hash, tipo_usuario))
            self.mysql.commit()
            print("✅ Usuario registrado en MySQL.")

            # Registrar en MongoDB
            if self.col_usuarios is not None:
                doc = {
                    "username": username,
                    "email": email,
                    "password_hash": password_hash,
                    "activo": True,
                    "tipo_usuario": tipo_usuario,
                    "fecha_registro": datetime.utcnow(),
                }
                self.col_usuarios.insert_one(doc)
                print("✅ Usuario registrado en MongoDB.")

        except Error as e:
            print("❌ Error al registrar usuario:", e)

    # ---------------------- LOGIN ----------------------
    def login(self):
        if not self.cursor:
            print("No hay conexión a MySQL.")
            return

        print("\n--- Login ---")
        username_o_email = input("Username o email: ").strip()
        password = getpass.getpass("Contraseña: ")

        try:
            sql = """
                SELECT * FROM usuarios
                WHERE (username = %s OR email = %s) AND activo = TRUE
            """
            self.cursor.execute(sql, (username_o_email, username_o_email))
            user = self.cursor.fetchone()

            if not user:
                print("❌ Usuario no encontrado o inactivo.")
                self.registrar_log(username_o_email, "login_fallido")
                return

            if self.verificar_password(password, user["password_hash"]):
                self.usuario_actual = user
                print(f"✅ Login exitoso. Bienvenido, {user['username']} ({user['tipo_usuario']}).")
                self.registrar_log(user["username"], "login_exitoso")
                self.menu_usuario()
            else:
                print("❌ Contraseña incorrecta.")
                self.registrar_log(username_o_email, "login_fallido")

        except Error as e:
            print("❌ Error en login:", e)

    # ---------------------- MENÚ USUARIO ----------------------
    def menu_usuario(self):
        while self.usuario_actual:
            print("\n--- Menú principal ---")
            print("1. Ver información de mi usuario")
            print("2. Editar perfil")
            print("3. Recuperar contraseña (simulado)")
            print("4. Cerrar sesión")

            opcion = input("Opción: ").strip()

            if opcion == "1":
                self.ver_info_usuario()
            elif opcion == "2":
                self.editar_perfil()
            elif opcion == "3":
                self.recuperar_contrasena()
            elif opcion == "4":
                self.logout()
            else:
                print("Opción no válida.")

    # ---------------------- VER PERFIL ----------------------
    def ver_info_usuario(self):
        print("\n--- Información del usuario ---")
        for k in ("id", "username", "email", "fecha_registro", "activo", "tipo_usuario"):
            print(f"{k}: {self.usuario_actual.get(k)}")

    # ---------------------- EDITAR PERFIL ----------------------
    def editar_perfil(self):
        if not self.cursor:
            return

        print("\n--- Editar perfil ---")
        nuevo_email = input(f"Nuevo email [{self.usuario_actual['email']}]: ").strip() or self.usuario_actual['email']
        nuevo_tipo = input(f"Tipo de usuario (admin/usuario) [{self.usuario_actual['tipo_usuario']}]: ").strip().lower() or self.usuario_actual['tipo_usuario']

        if nuevo_tipo not in ("admin", "usuario"):
            nuevo_tipo = self.usuario_actual['tipo_usuario']

        try:
            sql = "UPDATE usuarios SET email = %s, tipo_usuario = %s WHERE id = %s"
            self.cursor.execute(sql, (nuevo_email, nuevo_tipo, self.usuario_actual["id"]))
            self.mysql.commit()
            print("✅ Perfil actualizado en MySQL.")

            # Actualizar en sesión
            self.usuario_actual["email"] = nuevo_email
            self.usuario_actual["tipo_usuario"] = nuevo_tipo

            self.registrar_log(self.usuario_actual["username"], "perfil_editado")

        except Error as e:
            print("❌ Error al actualizar perfil:", e)

    # ---------------------- RECUPERAR CONTRASEÑA ----------------------
    def recuperar_contrasena(self):
        print("\n--- Recuperación de contraseña ---")
        print("Se enviaría un correo con instrucciones de recuperación.")
        if self.usuario_actual:
            self.registrar_log(self.usuario_actual["username"], "recuperar_contrasena")

    # ---------------------- LOGOUT ----------------------
    def logout(self):
        if self.usuario_actual:
            self.registrar_log(self.usuario_actual["username"], "logout")
        print("Sesión cerrada.")
        self.usuario_actual = None

    # ---------------------- MENÚ PRINCIPAL ----------------------
    def main(self):
        while True:
            print("\n=== Sistema de Autenticación (MySQL + MongoDB en la nube) ===")
            print("1. Registrar nuevo usuario")
            print("2. Login")
            print("3. Salir")

            opcion = input("Opción: ").strip()

            if opcion == "1":
                self.registrar_usuario()
            elif opcion == "2":
                self.login()
            elif opcion == "3":
                print("Saliendo del sistema...")
                break
            else:
                print("Opción no válida.")


# ---------------------- EJECUCIÓN ----------------------
if __name__ == "__main__":
    sistema = SistemaAutenticacion()
    sistema.main()
