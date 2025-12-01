class Conductor {
  final int id;
  final String nombre;
  final String usuario;
  final String vehiculo;
  final String placa;
  final String? telefono;
  final double calificacion;
  final int totalEntregas;
  final bool disponible;

  Conductor({
    required this.id,
    required this.nombre,
    required this.usuario,
    required this.vehiculo,
    required this.placa,
    this.telefono,
    required this.calificacion,
    required this.totalEntregas,
    required this.disponible,
  });

  factory Conductor.fromJson(Map<String, dynamic> json) {
    return Conductor(
      id: json['id'],
      nombre: json['nombre'],
      usuario: json['usuario'] ?? 'Sin usuario',
      vehiculo: json['vehiculo'],
      placa: json['placa'],
      telefono: json['telefono'],
      calificacion: (json['calificacion'] as num).toDouble(),
      totalEntregas: json['total_entregas'],
      disponible: json['disponible'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'nombre': nombre,
      'usuario': usuario,
      'vehiculo': vehiculo,
      'placa': placa,
      'telefono': telefono,
      'calificacion': calificacion,
      'total_entregas': totalEntregas,
      'disponible': disponible,
    };
  }
}
