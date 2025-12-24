from flask import Blueprint, request, jsonify
from datetime import datetime
from src.models.user import db
from src.models.patient import Patient
from src.models.expense import Expense

expense_bp = Blueprint('expense', __name__)

@expense_bp.route('/expenses', methods=['POST'])
def add_expense():
    """Add a new expense for a patient"""
    try:
        data = request.get_json()
        
        required_fields = ['patient_id', 'expense_type', 'amount', 'expense_date']
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'patient_id, expense_type, amount, and expense_date are required'}), 400
        
        # Validate patient exists
        patient = Patient.query.get(data['patient_id'])
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Validate expense type
        valid_types = ['housing', 'personal', 'treatment']
        if data['expense_type'].lower() not in valid_types:
            return jsonify({'error': f'Invalid expense type. Must be one of: {", ".join(valid_types)}'}), 400
        
        # Validate amount
        try:
            amount = float(data['amount'])
            if amount < 0:
                return jsonify({'error': 'Amount must be positive'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid amount format'}), 400
        
        # Parse expense_date
        try:
            expense_date = datetime.strptime(data['expense_date'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        expense = Expense(
            patient_id=data['patient_id'],
            expense_type=data['expense_type'].lower(),
            amount=amount,
            description=data.get('description', ''),
            expense_date=expense_date
        )
        
        db.session.add(expense)
        db.session.commit()
        
        return jsonify({
            'message': 'Expense added successfully',
            'expense': expense.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@expense_bp.route('/expenses', methods=['GET'])
def get_all_expenses():
    """Get all expenses"""
    try:
        expenses = Expense.query.all()
        return jsonify({
            'expenses': [expense.to_dict() for expense in expenses]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@expense_bp.route('/expenses/<int:expense_id>', methods=['GET'])
def get_expense(expense_id):
    """Get a specific expense"""
    try:
        expense = Expense.query.get_or_404(expense_id)
        return jsonify({'expense': expense.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@expense_bp.route('/expenses/<int:expense_id>', methods=['PUT'])
def update_expense(expense_id):
    """Update an expense"""
    try:
        expense = Expense.query.get_or_404(expense_id)
        data = request.get_json()
        
        if 'expense_type' in data:
            valid_types = ['housing', 'personal', 'treatment']
            if data['expense_type'].lower() not in valid_types:
                return jsonify({'error': f'Invalid expense type. Must be one of: {", ".join(valid_types)}'}), 400
            expense.expense_type = data['expense_type'].lower()
        
        if 'amount' in data:
            try:
                amount = float(data['amount'])
                if amount < 0:
                    return jsonify({'error': 'Amount must be positive'}), 400
                expense.amount = amount
            except (ValueError, TypeError):
                return jsonify({'error': 'Invalid amount format'}), 400
        
        if 'description' in data:
            expense.description = data['description']
        
        if 'expense_date' in data:
            try:
                expense.expense_date = datetime.strptime(data['expense_date'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        db.session.commit()
        
        return jsonify({
            'message': 'Expense updated successfully',
            'expense': expense.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@expense_bp.route('/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """Delete an expense"""
    try:
        expense = Expense.query.get_or_404(expense_id)
        
        db.session.delete(expense)
        db.session.commit()
        
        return jsonify({'message': 'Expense deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@expense_bp.route('/patients/<int:patient_id>/expenses', methods=['GET'])
def get_patient_expenses(patient_id):
    """Get all expenses for a specific patient"""
    try:
        patient = Patient.query.get_or_404(patient_id)
        expenses = Expense.query.filter_by(patient_id=patient_id).all()
        
        return jsonify({
            'patient_id': patient_id,
            'patient_name': patient.name,
            'expenses': [expense.to_dict() for expense in expenses],
            'total_expenses': patient.get_total_expenses(),
            'expenses_by_type': patient.get_expenses_by_type()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

