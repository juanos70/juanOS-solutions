"""
Script para generar datos de prueba para el simulador BlipDoc
Crea pacientes y turnos de ejemplo para el día actual
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from server import app, db, Patient, Appointment, Service
from datetime import date, datetime

def create_sample_data():
    """Crea datos de ejemplo para probar el simulador"""
    
    with app.app_context():
        print("🔄 Creando datos de prueba para el simulador BlipDoc...")
        
        # Verificar/crear servicios
        services = {}
        service_names = {
            'Recepción': 'R',
            'Laboratorio': 'L', 
            'Rayos X': 'X',
            'Consulta General': 'C',
            'Cardiología': 'Ca'
        }
        
        for name, prefix in service_names.items():
            svc = Service.query.filter_by(name=name).first()
            if not svc:
                svc = Service(name=name, prefix=prefix, icon='🏥')
                db.session.add(svc)
                print(f"  ✓ Creado servicio: {name}")
            services[name] = svc
        
        db.session.commit()
        
        # Datos de pacientes de ejemplo
        sample_patients = [
            {
                'dni': '12345678',
                'first_name': 'Juan',
                'last_name': 'Pérez',
                'phone': '1234567890',
                'email': 'juan.perez@email.com',
                'appointments': [
                    {'time': '09:00', 'service': 'Recepción', 'specialty': 'Consulta General'}
                ]
            },
            {
                'dni': '87654321',
                'first_name': 'María',
                'last_name': 'García',
                'phone': '0987654321',
                'email': 'maria.garcia@email.com',
                'appointments': [
                    {'time': '09:30', 'service': 'Laboratorio', 'specialty': 'Análisis de Sangre'}
                ]
            },
            {
                'dni': '11223344',
                'first_name': 'Carlos',
                'last_name': 'López',
                'phone': '1122334455',
                'email': 'carlos.lopez@email.com',
                'appointments': [
                    {'time': '10:00', 'service': 'Rayos X', 'specialty': 'Radiografía Torax'}
                ]
            },
            {
                'dni': '55667788',
                'first_name': 'Ana',
                'last_name': 'Martínez',
                'phone': '5566778899',
                'email': 'ana.martinez@email.com',
                'appointments': [
                    {'time': '10:30', 'service': 'Consulta General', 'specialty': 'Control'}
                ]
            },
            {
                'dni': '99887766',
                'first_name': 'Roberto',
                'last_name': 'Fernández',
                'phone': '9988776655',
                'email': 'roberto.fernandez@email.com',
                'appointments': [
                    {'time': '11:00', 'service': 'Cardiología', 'specialty': 'Electrocardiograma'}
                ]
            },
            {
                'dni': '44556677',
                'first_name': 'Laura',
                'last_name': 'Rodríguez',
                'phone': '4455667788',
                'email': 'laura.rodriguez@email.com',
                'appointments': [
                    {'time': '11:30', 'service': 'Laboratorio', 'specialty': 'Análisis Completo'}
                ]
            }
        ]
        
        today = date.today()
        created_count = 0
        updated_count = 0
        
        for patient_data in sample_patients:
            # Crear o actualizar paciente
            patient = Patient.query.filter_by(dni=patient_data['dni']).first()
            
            if not patient:
                patient = Patient(
                    dni=patient_data['dni'],
                    first_name=patient_data['first_name'],
                    last_name=patient_data['last_name'],
                    phone=patient_data.get('phone'),
                    email=patient_data.get('email')
                )
                db.session.add(patient)
                db.session.flush()  # Para obtener el ID
                created_count += 1
                print(f"  ✓ Creado paciente: {patient.first_name} {patient.last_name}")
            else:
                updated_count += 1
                print(f"  ℹ Paciente ya existe: {patient.first_name} {patient.last_name}")
            
            # Crear turnos para hoy si no existen
            for appt_data in patient_data['appointments']:
                existing_appt = Appointment.query.filter_by(
                    patient_id=patient.id,
                    appointment_date=today,
                    appointment_time=appt_data['time']
                ).first()
                
                if not existing_appt:
                    service = services[appt_data['service']]
                    appointment = Appointment(
                        patient_id=patient.id,
                        service_id=service.id,
                        appointment_date=today,
                        appointment_time=appt_data['time'],
                        specialty=appt_data.get('specialty', 'Consulta'),
                        status='scheduled'
                    )
                    db.session.add(appointment)
                    print(f"    → Turno creado: {appt_data['time']} - {appt_data['service']}")
        
        db.session.commit()
        
        print(f"\n✅ Datos de prueba creados exitosamente!")
        print(f"   • Pacientes nuevos: {created_count}")
        print(f"   • Pacientes existentes: {updated_count}")
        print(f"   • Fecha de turnos: {today.strftime('%Y-%m-%d')}")
        print(f"\n🚀 Ahora puedes abrir el simulador en:")
        print(f"   http://localhost:5001/simulador_blipdoc.html")

if __name__ == '__main__':
    create_sample_data()
