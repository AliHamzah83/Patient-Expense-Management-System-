from flask import Blueprint, request, jsonify
from datetime import datetime
from src.models.user import db
from src.models.patient import Patient

patient_bp = Blueprint('patient', __name__)

@patient_bp.route('/patients', methods=['POST'])
def add_patient():
    """Add a new patient"""
    try:
        data = request.get_json()
        
        if not data or 'name' not in data or 'arrival_date' not in data:
            return jsonify({'error': 'Name and arrival_date are required'}), 400
        
        # Parse arrival_date
        try:
            arrival_date = datetime.strptime(data['arrival_date'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        patient = Patient(
            name=data['name'],
            arrival_date=arrival_date,
            country_of_origin=data.get('country_of_origin'),
            treatment_type=data.get('treatment_type')
        )
        
        db.session.add(patient)
        db.session.commit()
        
        return jsonify({
            'message': 'Patient added successfully',
            'patient': patient.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients', methods=['GET'])
def get_all_patients():
    """Get all patients"""
    try:
        patients = Patient.query.all()
        return jsonify({
            'patients': [patient.to_dict() for patient in patients]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/<int:patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get a specific patient with their expenses"""
    try:
        patient = Patient.query.get_or_404(patient_id)
        
        patient_data = patient.to_dict()
        patient_data['expenses'] = [expense.to_dict() for expense in patient.expenses]
        patient_data['total_expenses'] = patient.get_total_expenses()
        patient_data['expenses_by_type'] = patient.get_expenses_by_type()
        
        return jsonify({'patient': patient_data}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/<int:patient_id>/total', methods=['GET'])
def get_patient_total(patient_id):
    """Get total expenses for a specific patient"""
    try:
        patient = Patient.query.get_or_404(patient_id)
        
        return jsonify({
            'patient_id': patient_id,
            'patient_name': patient.name,
            'total_expenses': patient.get_total_expenses(),
            'expenses_by_type': patient.get_expenses_by_type()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/<int:patient_id>', methods=['PUT'])
def update_patient(patient_id):
    """Update patient information"""
    try:
        patient = Patient.query.get_or_404(patient_id)
        data = request.get_json()
        
        if 'name' in data:
            patient.name = data['name']
        if 'arrival_date' in data:
            try:
                patient.arrival_date = datetime.strptime(data['arrival_date'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        if 'country_of_origin' in data:
            patient.country_of_origin = data['country_of_origin']
        if 'treatment_type' in data:
            patient.treatment_type = data['treatment_type']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Patient updated successfully',
            'patient': patient.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/<int:patient_id>', methods=['DELETE'])
def delete_patient(patient_id):
    """Delete a patient and all their expenses"""
    try:
        patient = Patient.query.get_or_404(patient_id)
        
        db.session.delete(patient)
        db.session.commit()
        
        return jsonify({'message': 'Patient deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

