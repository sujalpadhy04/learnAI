from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Add sample data if tables are empty
        add_sample_data()

def add_sample_data():
    # Import inside function to avoid circular imports
    from models import Subject, Question
    
    try:
        # Check if subjects already exist
        if Subject.query.count() == 0:
            print("Adding sample subjects...")
            subjects = [
                # 10th Grade Subjects
                Subject(name='Mathematics', category='10th', 
                       description='Algebra, Geometry, Trigonometry, Statistics, and Probability for CBSE Class 10.',
                       modules=15, hours=60, icon='fas fa-calculator'),
                Subject(name='Science', category='10th',
                       description='Physics, Chemistry, and Biology concepts with practical applications and experiments.',
                       modules=18, hours=70, icon='fas fa-flask'),
                Subject(name='English', category='10th',
                       description='Grammar, Literature, Writing Skills, and Communication for CBSE Class 10 curriculum.',
                       modules=12, hours=45, icon='fas fa-language'),
                
                # 12th Grade Subjects
                Subject(name='Mathematics', category='12th',
                       description='Calculus, Algebra, Vectors, Probability, and Linear Programming for CBSE Class 12.',
                       modules=16, hours=75, icon='fas fa-calculator'),
                Subject(name='Physics', category='12th',
                       description='Electrostatics, Current Electricity, Optics, Modern Physics, and Semiconductor Devices.',
                       modules=14, hours=65, icon='fas fa-atom'),
                Subject(name='Biology', category='12th',
                       description='Genetics, Evolution, Human Physiology, Biotechnology, and Ecology for CBSE Class 12.',
                       modules=13, hours=60, icon='fas fa-dna'),
                
                # B.Tech Subjects
                Subject(name='Python Programming', category='btech',
                       description='Fundamentals of programming with Python, data types, and algorithms.',
                       modules=12, hours=45, icon='fab fa-python'),
                Subject(name='Data Structures', category='btech',
                       description='Arrays, Linked Lists, Stacks, Queues, Trees, and Graph algorithms.',
                       modules=10, hours=40, icon='fas fa-sitemap'),
                Subject(name='Database Management', category='btech',
                       description='SQL, Normalization, ER Diagrams, and Database design principles.',
                       modules=8, hours=35, icon='fas fa-database'),
            ]
            
            db.session.bulk_save_objects(subjects)
            db.session.commit()
            print("Sample subjects added successfully!")
        
        # Check if questions already exist
        if Question.query.count() == 0:
            print("Adding sample questions...")
            questions = [
                # Mathematics Questions
                Question(subject='Mathematics', 
                        question_text='What is the value of π (pi) approximately?',
                        options=['3.14', '2.71', '1.61', '4.20'],
                        correct_answer='3.14', 
                        explanation='π is approximately 3.14, which is the ratio of a circle\'s circumference to its diameter.',
                        difficulty='easy'),
                
                Question(subject='Mathematics',
                        question_text='What is the formula for the area of a circle?',
                        options=['πr²', '2πr', 'πd', '4πr²'],
                        correct_answer='πr²', 
                        explanation='The area of a circle is calculated using the formula π multiplied by radius squared.',
                        difficulty='easy'),
                
                Question(subject='Mathematics',
                        question_text='Solve for x: 2x + 5 = 15',
                        options=['x = 5', 'x = 10', 'x = 7.5', 'x = 2.5'],
                        correct_answer='x = 5', 
                        explanation='Subtract 5 from both sides: 2x = 10, then divide by 2: x = 5',
                        difficulty='easy'),
                
                # Science Questions
                Question(subject='Science',
                        question_text='What is the chemical symbol for gold?',
                        options=['Au', 'Ag', 'Fe', 'Cu'],
                        correct_answer='Au', 
                        explanation='Au is the chemical symbol for gold, derived from its Latin name "Aurum".',
                        difficulty='easy'),
                
                Question(subject='Science',
                        question_text='What planet is known as the Red Planet?',
                        options=['Mars', 'Venus', 'Jupiter', 'Saturn'],
                        correct_answer='Mars', 
                        explanation='Mars appears red due to iron oxide (rust) on its surface.',
                        difficulty='easy'),
            ]
            
            db.session.bulk_save_objects(questions)
            db.session.commit()
            print("Sample questions added successfully!")
            
    except Exception as e:
        print(f"Error adding sample data: {e}")
        db.session.rollback()