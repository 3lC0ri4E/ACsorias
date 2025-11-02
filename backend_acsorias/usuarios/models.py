from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

# Decidimos extender el 'User' base de Django para agregar un campo "role".
# Esto es súper útil para saber quién es quién en nuestro sistema.
class User(AbstractUser):
    # Definimos los roles usando constantes
    class Roles(models.TextChoices):
        CLIENTE = 'CLIENTE', 'Cliente'
        PROFESOR = 'PROFESOR', 'Profesor'
        ADMIN = 'ADMIN', 'Admin'
    # El campo 'role' usará las opciones de 'Roles'
    role = models.CharField(max_length=50, choices=Roles.choices, default=Roles.CLIENTE)
    # Campos adicionales que puede tener CUALQUIER usuario
    telefono = models.CharField(max_length=20, blank=True, null=True, help_text='Teléfono de Contacto')
    email = models.EmailField(blank=False, null=False, unique=True, help_text='Correo de contacto')

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    

# Este modelo "extiende" al Usuario.
# Un Usuario con role='PROFESOR' tendrá un PerfilProfesor asociado.
class PerfilProfesor(models.Model):
    # Usamos OneToOneField para una relación 1 a 1. Un usuario es un profesor, un profesor es un usuario.
    # related_name='perfil_profesor' nos permite hacer: user.perfil_profesor
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete= models.CASCADE,
        related_name='perfil_profesor',
        limit_choices_to={'role':User.Roles.PROFESOR}
    )

    bio = models.CharField(max_length=255, blank=True, null=True, help_text='Una breve biografía del profesor')
    especialidad = models.CharField(max_length=100, blank=True, null=True, help_text="Ej. 'Matematicas Avanzadas'")

    def __str__(self):
        return f"Perfil de: {self.user.first_name} {self.user.last_name}"


class Alumno(models.Model):
    # ForeignKey nos permite una relación "muchos a uno".
    # Un Cliente (User) puede tener muchos Alumnos.
    # related_name='alumnos' nos permite hacer: cliente.alumnos.all(
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='alumnos',
        limit_choices_to={'role':User.Roles.CLIENTE}
    )
    # Usamos los modelos de 'academia' que definiremos en un momento
    # Usamos models.SET_NULL para que si se borra un grado (ej. '3ro de Secundaria'), 
    # el alumno no se borre, solo se quede sin grado (null=True).
    grado =models.ForeignKey(
        'academia.Grado',
        on_delete=models.SET_NULL,
        null=True,
        related_name='alumnos'
    )

    nombre_completo = models.CharField(max_length=255)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    
    # Campo para saber si el alumno está activo. Útil para no borrarlo pero sí desactivarlo.
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre_completo} (Cliente: {self.cliente.username})"
