import logging

from flask_restx import Resource, Namespace
from flask import jsonify
from sqlalchemy import text

from app.main import db

api = Namespace('system', description='System health check operations')

log = logging.getLogger(__name__)


@api.route('/ping')
class PingController(Resource):
    @api.doc('Simple ping endpoint')
    def get(self):
        """Simple ping to check if the API is running"""
        return jsonify({'status': 'ok', 'message': 'pong'})


@api.route('/status')
class StatusController(Resource):
    @api.doc('Check if system is operational')
    def get(self):
        """Check if systems are operational"""
        try:
            with db.engine.connect() as connection:
                connection.execute(text('SELECT 1'))
                database_status = True
        except Exception as e:
            log.error("Database connection error: %s" % e)
            database_status = False

        return jsonify({
            'database': database_status,
        })
