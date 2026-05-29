class ExceptionPersonalizada(Exception):
    def __init__(self, mensaje):
        self.mensaje = mensaje
        super().__init__(self.mensaje)

    def __str__(self):
        return f"[ERROR PERSONALIZADO] {self.mensaje}"
