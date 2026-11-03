
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError


transfer_bp = Blueprint("transfers", __name__, url_prefix = '/api/v1/transfers')

@transfer_bp.post('/')
@jwt_required()
def create_transfer():

    pass


