from extensions import db 

class FAQQuestion(db.Model):
    __tablename__ = 'faq_questions'

    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
