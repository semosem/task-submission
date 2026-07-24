from app.main import db

connector = db.Table('user_relations',
                     db.Column('id', db.Integer(), primary_key=True),
                     db.Column('user_id', db.Integer(), db.ForeignKey('user.id')),
                     db.Column('org_id', db.Integer(), db.ForeignKey('organization.id')))
