from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from database import db
from models.user_models import User, Child

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    with app.app_context():
        # Import models here to ensure they are registered with SQLAlchemy
        from models import user_models, analysis_models
        db.create_all()

    @app.route('/')
    def index():
        return render_template('base.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            user = User.query.filter_by(username=username).first()
            if user and user.check_password(password):
                login_user(user)
                return redirect(url_for('dashboard'))
            flash('Invalid username or password', 'danger')
        return render_template('auth/login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            if User.query.filter_by(username=username).first():
                flash('Username already exists', 'warning')
                return redirect(url_for('register'))
            new_user = User(username=username)
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        return render_template('auth/register.html')

    @app.route('/guest_login')
    def guest_login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        user = User.query.filter_by(username='guest').first()
        if not user:
            user = User(username='guest')
            user.set_password('guest') 
            db.session.add(user)
            db.session.commit()
            
        login_user(user)
        return redirect(url_for('dashboard'))

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('index'))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        children = current_user.children.all()
        return render_template('dashboard/index.html', children=children)

    @app.route('/add_child', methods=['GET', 'POST'])
    @login_required
    def add_child():
        if request.method == 'POST':
            name = request.form.get('name')
            age = request.form.get('age')
            gender = request.form.get('gender')
            
            new_child = Child(name=name, age=age, gender=gender, parent_id=current_user.id)
            db.session.add(new_child)
            db.session.commit()
            flash('Child profile added successfully!', 'success')
            return redirect(url_for('dashboard'))
        return render_template('dashboard/add_child.html')


    @app.route('/screening/<int:child_id>', methods=['GET', 'POST'])
    @login_required
    def screening(child_id):
        child = db.session.get(Child, child_id)
        if not child or child.parent_id != current_user.id:
            return redirect(url_for('dashboard'))
            
        result = None
        if request.method == 'POST':
            if 'file' not in request.files:
                flash('No file part', 'danger')
                return redirect(request.url)
            file = request.files['file']
            if file.filename == '':
                flash('No selected file', 'danger')
                return redirect(request.url)
            
            if file:
                import os
                from werkzeug.utils import secure_filename
                from ml_modules.autism_detector import predict_autism_likelihood
                from models.analysis_models import ScreeningResult, EmotionResult
                
                if not os.path.exists(app.config['UPLOAD_FOLDER']):
                    os.makedirs(app.config['UPLOAD_FOLDER'])
                    
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                # Check file extension
                if filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                     from ml_modules.autism_detector import predict_video_autism_likelihood
                     prediction, label = predict_video_autism_likelihood(filepath)
                else:
                     prediction, label = predict_autism_likelihood(filepath)
                
                result_entry = ScreeningResult(
                    child_id=child.id,
                    likelihood_score=prediction,
                    label=label,
                    image_path=filename
                )
                db.session.add(result_entry)
                db.session.commit()
                
                
                # Determine UI class based on prediction
                # Red for High Likelihood, Green for Low
                result_class = 'high' if prediction > 0.5 else 'low'
                width_percent = prediction * 100
                style_str = f"width: {width_percent}%; height: 100%;"
                
                result = {
                    'prediction': prediction, 
                    'label': label,
                    'class': result_class,
                    'style': style_str
                }
                
        return render_template('modules/screening.html', child=child, result=result)

    @app.route('/emotion/<int:child_id>', methods=['GET', 'POST'])
    @login_required
    def emotion(child_id):
        child = db.session.get(Child, child_id)
        if not child or child.parent_id != current_user.id:
            return redirect(url_for('dashboard'))
            
        result = None
        if request.method == 'POST':
             if 'file' not in request.files:
                flash('No file part', 'danger')
                return redirect(request.url)
             file = request.files['file']
             if file.filename == '':
                flash('No selected file', 'danger')
                return redirect(request.url)
                
             if file:
                import os
                from werkzeug.utils import secure_filename
                from ml_modules.emotion_recon import detect_emotion
                from models.analysis_models import EmotionResult
                
                if not os.path.exists(app.config['UPLOAD_FOLDER']):
                    os.makedirs(app.config['UPLOAD_FOLDER'])
                    
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                emotion, confidence = detect_emotion(filepath)
                
                result_entry = EmotionResult(
                    child_id=child.id,
                    emotion_label=emotion,
                    confidence=confidence,
                    image_path=filename
                )
                db.session.add(result_entry)
                db.session.commit()
                
                result = {'emotion': emotion, 'confidence': confidence}

        return render_template('modules/emotion.html', child=child, result=result)

    @app.route('/assist/<int:child_id>')
    @login_required
    def assist(child_id):
        child = db.session.get(Child, child_id)
        if not child or child.parent_id != current_user.id:
            return redirect(url_for('dashboard'))
        return render_template('modules/assist.html', child=child)

    @app.route('/history/<int:child_id>')
    @login_required
    def history(child_id):
        child = db.session.get(Child, child_id)
        if not child or child.parent_id != current_user.id:
            return redirect(url_for('dashboard'))
        
        # Fetch Screenings
        screenings = child.screening_results.order_by(ScreeningResult.date.desc()).all()
        screening_dates = [s.date.strftime('%Y-%m-%d') for s in screenings][::-1] # Reverse for chart
        screening_scores = [s.likelihood_score for s in screenings][::-1]
        
        # Fetch Emotions
        emotions_res = child.emotion_results.all()
        emotion_counts_map = {}
        for e in emotions_res:
            emotion_counts_map[e.emotion_label] = emotion_counts_map.get(e.emotion_label, 0) + 1
            
        emotion_labels = list(emotion_counts_map.keys())
        emotion_counts = list(emotion_counts_map.values())
        
        return render_template('dashboard/history.html', 
                             child=child, 
                             screening_history=screenings,
                             screening_dates=screening_dates,
                             screening_scores=screening_scores,
                             emotion_labels=emotion_labels,
                             emotion_counts=emotion_counts)

    @app.route('/chat')
    @login_required
    def chat():
        return render_template('modules/chat.html')

    @app.route('/new_dashboard')
    def new_dashboard():
        return render_template('react_dashboard.html')

    @app.route('/api/chat', methods=['POST'])
    @login_required
    def api_chat():
        from flask import jsonify
        data = request.get_json()
        message = data.get('message', '')
        
        from ml_modules.chatbot import get_doctor_response
        response = get_doctor_response(message)
        
        return jsonify({'response': response})

    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
