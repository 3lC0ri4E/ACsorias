from django.db import models
from django.conf import settings

# --- Modelos de Catálogo ---
# Estos modelos son "catálogos" que usaremos para organizar la información.

class NivelAcademico(models.Model):

    nivel = models.CharField(max_length=10, unique=True)
    orden = models.PositiveIntegerField(default=0, help_text="Para ordenarlos (ej. 1ro Secundaria, 2do Bachillerato)")

    class Meta:
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class Grado(models.Model):
    nivel = models.ForeignKey(
        NivelAcademico, 
        on_delete=models.CASCADE,
        related_name='grados'
        )
    nombre = models.CharField(max_length=100)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['nivel__orden', 'orden']
        unique_together = ('nivel', 'nombre')

    def __str__(self):
        return f"{self.nombre} ({self.nivel.nombre})"

class Materia(models.Model):
    # Ej. "Matemáticas", "Física", "Química"
    nombre = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre
    
    
class Paquete(models.Model):
    # Nuestros productos: "Clase de Diagnóstico", "Impulso Semanal", "Acelerador Académico"
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    # Este campo es clave para la lógica de la "Oferta de Lanzamiento"
    precio_oferta = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Precio especial de lanzamiento (opcional)")
    clases_por_mes = models.PositiveIntegerField(default=4)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} (${self.precio} MXN)"
# --- Modelos Operativos ---
# Estos modelos manejan el día a día de la academia.

class Grupo(models.Model):
    # Esta es el "aula virtual"
    profesor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, # Si se borra el profe, el grupo NO se borra, solo queda sin profe
        null=True,
        related_name='grupos_asignados',
        limit_choices_to={'role': 'PROFESOR'} # Clave: Solo usuarios con rol 'PROFESOR'
    )
    materia = models.ForeignKey(Materia, on_delete=models.PROTECT) # PROTECT evita borrar una materia si tiene grupos
    grado = models.ForeignKey(Grado, on_delete=models.PROTECT)
    
    nombre_grupo = models.CharField(max_length=100, help_text="Ej. 'Mates 3ro Sec - Lunes/Miércoles 5pm'")
    horario = models.TextField(help_text="Describe el horario. Ej. 'Lunes y Miércoles de 5:00 PM a 6:30 PM'")
    max_alumnos = models.PositiveIntegerField(default=4) # Nuestro objetivo de 4 alumnos
    link_meet = models.URLField(max_length=255, blank=True, null=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre_grupo} ({self.materia.nombre} / {self.grado.nombre})"

class Inscripcion(models.Model):
    # Este es el "contrato" que une todo.
    alumno = models.ForeignKey('usuarios.Alumno', on_delete=models.CASCADE, related_name='inscripciones')
    grupo = models.ForeignKey(Grupo, on_delete=models.CASCADE, related_name='inscripciones')
    paquete = models.ForeignKey(Paquete, on_delete=models.PROTECT, related_name='inscripciones')
    
    # La fecha en que el cliente compró la inscripción
    fecha_inscripcion = models.DateField(auto_now_add=True)
    
    # La fecha en que inicia su mes de servicio. La llenaremos al recibir el pago.
    fecha_inicio_servicio = models.DateField(null=True, blank=True)
    
    # La fecha en que expira su mes. Se calcula (inicio + 30 días)
    fecha_fin_servicio = models.DateField(null=True, blank=True)

    # Estado de la inscripción
    class EstadoInscripcion(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente de Pago'
        ACTIVA = 'ACTIVA', 'Activa'
        EXPIRADA = 'EXPIRADA', 'Expirada'
        CANCELADA = 'CANCELADA', 'Cancelada'

    estado = models.CharField(max_length=50, choices=EstadoInscripcion.choices, default=EstadoInscripcion.PENDIENTE)
    
    # Guardamos el precio al que se compró, por si el paquete cambia de precio después.
    # Esto también nos permite manejar la "Oferta de Lanzamiento"
    precio_pagado = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.alumno.nombre_completo} en {self.grupo.nombre_grupo} ({self.get_estado_display()})"

