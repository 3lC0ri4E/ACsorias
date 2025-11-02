from django.db import models

class Pago(models.Model):
    # Este es el registro manual del pago que haces en el Admin
    
    # Una inscripción puede tener varios pagos (si es una renovación mensual)
    inscripcion = models.ForeignKey(
        'academia.Inscripcion',
        on_delete=models.CASCADE,
        related_name='pagos'
    )

    monto = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_pago = models.DateField(auto_now_add=True) # Se registra la fecha y hora en que das de alta el pago

    class MetodoPago(models.TextChoices):
        TRANSFERENCIA = 'TRANSFERENCIA', 'Transferencia'
        DEPOSITO = 'DEPOSITO', 'Deposito'
        OTRO = 'OTRO', 'Otro'

    metodo_pago = models.CharField(max_length=50, choices=MetodoPago.choices, default=MetodoPago.TRANSFERENCIA)
    comprobante = models.CharField(max_length=50, blank=True, null=True, help_text="Referencia, folio de transferencia, etc.")

    verificado = models.BooleanField(default=False)

    def __str__(self):
        return f"Pago de ${self.monto} para {self.inscripcion.alumno.nombre_completo}"

    # --- Lógica de Negocio Importante ---
    # Usaremos una "señal" de Django (lo veremos después)
    # para que cuando se cree un Pago NUEVO, automáticamente
    # se actualice el estado de la 'inscripcion' a 'ACTIVA'
    # y se calculen sus fechas 'fecha_inicio_servicio' y 'fecha_fin_servicio'.
    # Esto cumple con nuestro MVP de "registro de pago manual".
