Sistema de Autenticación — Python + MySQL + MongoDB Atlas

Este proyecto implementa un sistema de autenticación con:

Registro de usuarios

Login

Recuperación de contraseña

Roles (admin / usuario)

Hash de contraseñas con bcrypt

Registro de logs en MongoDB

Uso combinado de bases relacionales y no relacionales
Tecnologías utilizadas
Backend

Python 3.10+

Pymongo

mysql-connector-python

bcrypt

python-dotenv

Bases de datos

MySQL (Clever Cloud o local)

MongoDB Atlas (para perfiles y logs)

Instalación
1. Clonar el repositorio
git clone https://github.com/USERNAME/examen_autenticacion.git
cd examen_autenticacion

2. Crear entorno virtual
python -m venv venv

Activar:

Windows
venv\Scripts\activate

3. Instalar dependencias
pip install -r requirements.txt

Configurar variables de entorno

Crea un archivo .env (NO subir a GitHub):

MYSQL_HOST=xxxxxxxx
MYSQL_PORT=3306
MYSQL_USER=xxxxxxx
MYSQL_PASSWORD=xxxxxxx
MYSQL_DB=xxxxxxx

MONGO_URI=mongodb+srv://cris_user:CrisMongo2025%2A@cluster0.69c7qgd.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
MONGO_DB=authdb

Configuración de MySQL

Crear base de datos:

CREATE DATABASE authdb;


Crear tabla de usuarios:

CREATE TABLE usuarios(
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(200),
    rol VARCHAR(20)
);

Configuración de MongoDB Atlas
1. Crear usuario

Username: cris_user

Contraseña: CrisMongo2025*

Rol: readWriteAnyDatabase

2. Whitelist de IP

Agregar:

0.0.0.0/0

3. Usar la URI entregada por Atlas:
mongodb+srv://cris_user:CrisMongo2025%2A@cluster0.69c7qgd.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0

4. Base utilizada:
authdb

▶️ Ejecución del proyecto
Probar MySQL:
python test_mysql.py

Probar MongoDB:
python test_mongo.py

Ejecutar el sistema completo:
python app.py

🧪 Funcionalidades
✔ Registrar un usuario
✔ Login seguro
✔ Contraseñas hasheadas con bcrypt
✔ Logs registrados en MongoDB
✔ Roles admin/usuario
✔ Recuperación de contraseña

(almacenada como hash irreversible)

Estructura del Proyecto

examen_autenticacion/
│── app.py
│── auth.py
│── db_mysql.py
│── db_mongo.py
│── test_mysql.py
│── test_mongo.py
│── requirements.txt
│── README.md
└── .env   (no se sube)

Seguridad

Este proyecto utiliza:

Hash de contraseñas con bcrypt

Variables de entorno con .env

Permisos de usuario MongoDB restringidos

Backend sin exponer contraseñas en el código